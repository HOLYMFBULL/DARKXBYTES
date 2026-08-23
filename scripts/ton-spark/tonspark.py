import sys
import requests
import asyncio
import urllib.parse
import json
import os
import time
from datetime import datetime, timedelta
from typing import Optional, Dict
from telethon import TelegramClient, functions, types

# ---------------------------------------------------------
# LICENSE CONFIGURATION
# ---------------------------------------------------------
API_BASE_URL = "https://darkxbytes.pages.dev"  # Your license server URL
SCRIPT_ID = "d490deff-2fb9-405a-8e0f-5140cddd2aea"  # Your script UUID
# ---------------------------------------------------------

# --- COLORS ---
R = '\033[91m'
G = '\033[92m'
Y = '\033[93m'
B = '\033[94m'
P = '\033[95m'
C = '\033[96m'
W = '\033[97m'
GR = '\033[90m'
BOLD = '\033[1m'
END = '\033[0m'

# --- TELEGRAM CONFIG ---
API_HASH = 'fb06985ea797ac51aaa1e6d1168ceaaa'
API_ID = '35898257'
BOT_USERNAME = 'TonSparks_bot'

def verify_license():
    """Verify license key before running the bot"""
    print(f"\n{BOLD}{C}═══ 🔒 LICENSE VERIFICATION ═══{END}\n")
    
    license_key = input(f"{Y}🔑 Enter License Key: {END}").strip()
    
    if not license_key:
        print(f"{R}❌ License key cannot be empty.{END}")
        sys.exit(1)
    
    print(f"{B}⏳ Verifying...{END}")
    
    url = f"{API_BASE_URL}/api/license/verify"
    payload = {
        "license": license_key,
        "script_id": SCRIPT_ID
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200 and response.json().get("valid"):
            print(f"\n{G}✅ Access Granted! License is valid.{END}")
            return True
        elif response.status_code == 401:
            print(f"\n{R}❌ Invalid or expired license.{END}")
            sys.exit(1)
        else:
            print(f"\n{R}❌ Verification failed (Code: {response.status_code}){END}")
            sys.exit(1)
            
    except requests.exceptions.RequestException:
        print(f"\n{R}⚠️ Connection Error: Cannot reach server.{END}")
        sys.exit(1)

class TonSparkBot:
    def __init__(self, telegram_id: str, init_data: str):
        self.base_url = "https://ton-spark-qu47.vercel.app/api"
        self.telegram_id = telegram_id
        self.init_data = init_data
        self.stats = {
            'gold_earned': 0,
            'ads_watched': 0,
            'games_played': 0,
            'lightning_claimed': 0,
            'daily_claimed': False
        }
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Linux; Android 16; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.7922.169 Safari/537.36 Telegram-Android/12.6.4',
            'Accept': '*/*',
            'Content-Type': 'application/json',
            'x-requested-with': 'org.telegram.messenger.web',
            'sec-ch-ua': '"Not=A?Brand";v="99", "Android WebView";v="151", "Chromium";v="151"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Android"',
            'Origin': 'https://ton-spark-qu47.vercel.app',
            'Referer': 'https://ton-spark-qu47.vercel.app/?tgWebAppStartParam=TEP01059B51',
            'Accept-Encoding': 'gzip, deflate, br, zstd',
            'Accept-Language': 'en-IN,en-US;q=0.9,en;q=0.8',
            'sec-fetch-site': 'same-origin',
            'sec-fetch-mode': 'cors',
            'sec-fetch-dest': 'empty',
            'priority': 'u=1, i'
        }
        
    def _make_request(self, method: str, endpoint: str, params: Dict = None, data: Dict = None) -> Dict:
        try:
            url = f"{self.base_url}/{endpoint}"
            
            if method == 'GET':
                if params is None: params = {}
                params.update({'telegramId': self.telegram_id, 'initData': self.init_data})
                response = requests.get(url, params=params, headers=self.headers, timeout=30)
            else:
                if data is None: data = {}
                data.update({'telegramId': self.telegram_id, 'initData': self.init_data})
                response = requests.post(url, json=data, headers=self.headers, timeout=30)
            
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def claim_daily(self) -> bool:
        print(f"{B}📅 Claiming daily...{END}")
        try:
            result = self._make_request('POST', 'daily', data={'action': 'daily'})
            if result.get('success'):
                reward = result.get('reward', 0)
                self.stats['gold_earned'] += reward
                self.stats['daily_claimed'] = True
                print(f"{G}✅ +{reward} Gold{END}")
                return True
            print(f"{Y}⏰ Already claimed{END}")
            return False
        except Exception as e:
            print(f"{R}❌ Error: {e}{END}")
            return False
    
    def watch_ad(self, network: str) -> bool:
        print(f"{C}📺 {network} ad...{END}")
        try:
            status = self._make_request('GET', 'adwatch', {'network': network})
            if not status.get('success'):
                print(f"{R}❌ Failed{END}")
                return False
            if status.get('count', 0) >= status.get('max', 20):
                print(f"{Y}⚠️ Limit reached ({status['count']}/20){END}")
                return False
            
            result = self._make_request('POST', 'adwatch', data={'network': network})
            if result.get('success'):
                reward = result.get('reward', 500)
                self.stats['gold_earned'] += reward
                self.stats['ads_watched'] += 1
                print(f"{G}✅ +{reward} Gold {GR}({status['count']+1}/20){END}")
                return True
            print(f"{R}❌ Failed{END}")
            return False
        except Exception as e:
            print(f"{R}❌ Error{END}")
            return False
    
    def play_game(self, game: str) -> bool:
        emoji = '🎡' if game == 'spin' else '🎁'
        print(f"{P}{emoji} {game}...{END}")
        try:
            status = self._make_request('GET', 'miniapp', {'game': game})
            if not status.get('success'):
                print(f"{R}❌ Failed{END}")
                return False
            if not status.get('canPlay', False):
                next_ms = status.get('nextPlayMs', 0)
                if next_ms > 0:
                    mins = int(next_ms / 60000)
                    print(f"{Y}⏰ Wait {mins}m{END}")
                return False
            
            result = self._make_request('POST', 'miniapp', data={'action': 'play', 'game': game})
            if result.get('success'):
                reward = result.get('reward', 0)
                tier = result.get('tier', '')
                self.stats['gold_earned'] += reward
                self.stats['games_played'] += 1
                print(f"{G}✅ +{reward} Gold {GR}({tier}){END}")
                return True
            print(f"{R}❌ Failed{END}")
            return False
        except Exception as e:
            print(f"{R}❌ Error{END}")
            return False
    
    def farm_lightning(self) -> bool:
        print(f"{Y}⚡ Lightning...{END}")
        try:
            status = self._make_request('GET', 'lightning')
            if not status.get('success'):
                print(f"{R}❌ Failed{END}")
                return False
            if not status.get('canBlast', False):
                next_ms = status.get('nextMs', 0)
                if next_ms > 0:
                    mins = int(next_ms / 60000)
                    print(f"{Y}⏰ Charging {mins}m{END}")
                return False
            
            result = self._make_request('POST', 'lightning', data={'action': 'blast'})
            if result.get('success'):
                reward = result.get('reward', 0)
                self.stats['gold_earned'] += reward
                self.stats['lightning_claimed'] += 1
                print(f"{G}✅ +{reward} Gold{END}")
                return True
            print(f"{R}❌ Failed{END}")
            return False
        except Exception as e:
            print(f"{R}❌ Error{END}")
            return False
    
    def get_user_stats(self):
        try:
            result = self._make_request('GET', 'user')
            if result.get('success') and result.get('user'):
                user = result['user']
                print(f"\n{C}📊 Stats{END}")
                print(f"  {G}Gold:{END} {user.get('goldBalance', 0):,}")
                print(f"  {C}SP:{END} {user.get('spBalance', 0):.2f}")
                print(f"  {P}Level:{END} {user.get('level', 0)}")
                return user
        except:
            pass
        return None
    
    def run_full_cycle(self):
        print(f"\n{BOLD}{C}═══ ⚡ TON SPARK FARM ⚡ ═══{END}\n")
        
        # Daily
        print(f"{BOLD}📅 Daily{END}")
        self.claim_daily()
        time.sleep(1)
        
        # Ads
        print(f"\n{BOLD}📺 Ads{END}")
        for network in ['giga', 'monetag']:
            for i in range(20):
                if not self.watch_ad(network):
                    break
                time.sleep(2)
            time.sleep(1)
        
        # Games
        print(f"\n{BOLD}🎮 Games{END}")
        for game in ['spin', 'chest']:
            self.play_game(game)
            time.sleep(1)
        
        # Lightning
        print(f"\n{BOLD}⚡ Lightning{END}")
        self.farm_lightning()
        
        # Stats
        self.get_user_stats()
        
        print(f"\n{BOLD}{G}═══ ✅ COMPLETE ✅ ═══{END}")
        print(f"{G}💰 Earned:{END} {self.stats['gold_earned']:,} Gold")
        print(f"{C}📺 Ads:{END} {self.stats['ads_watched']}")
        print(f"{P}🎮 Games:{END} {self.stats['games_played']}")
        print(f"{Y}⚡ Lightning:{END} {self.stats['lightning_claimed']}")

async def extract_and_run():
    print(f"\n{BOLD}{C}═══ 🤖 TON SPARK AUTO 🤖 ═══{END}\n")
    print(f"{G}📱 Bot: @{BOT_USERNAME}{END}")
    
    client = TelegramClient('session_auth', API_ID, API_HASH)
    await client.start()
    print(f"{G}✅ Logged in{END}")
    
    try:
        print(f"{B}📡 Fetching...{END}")
        bot = await client.get_input_entity(BOT_USERNAME)
        
        full = await client(functions.users.GetFullUserRequest(id=bot))
        bot_info = full.full_user.bot_info
        
        target_url = None
        if bot_info and bot_info.menu_button and hasattr(bot_info.menu_button, 'url'):
            target_url = bot_info.menu_button.url
        
        if not target_url:
            target_url = 'https://ton-spark-qu47.vercel.app/'
        
        result = await client(functions.messages.RequestWebViewRequest(
            peer=bot, bot=bot, platform='android',
            from_bot_menu=True, url=target_url
        ))
        
        parsed = urllib.parse.urlparse(result.url)
        fragment = parsed.fragment
        query = urllib.parse.parse_qs(fragment)
        init_data = query.get('tgWebAppData', [None])[0]
        
        if not init_data:
            print(f"{R}❌ No data found{END}")
            return
        
        # Parse user
        parsed_data = urllib.parse.parse_qs(init_data)
        user_data = parsed_data.get('user', [None])[0]
        
        telegram_id = None
        if user_data:
            try:
                info = json.loads(user_data)
                telegram_id = info.get('id')
                name = info.get('first_name', '')
                username = info.get('username', '')
                print(f"{G}👤 ID: {telegram_id}{END}")
                if name: print(f"{C}📛 {name}{END}")
                if username: print(f"{P}🔗 @{username}{END}")
            except:
                pass
        
        print(f"\n{G}🚀 Starting...{END}\n")
        
        bot = TonSparkBot(str(telegram_id), init_data)
        bot.run_full_cycle()
        
        # Save
        with open("auth_data.json", "w") as f:
            json.dump({
                "telegram_id": telegram_id,
                "init_data": init_data
            }, f, indent=2)
        print(f"\n{G}💾 Saved auth_data.json{END}")
        
    except Exception as e:
        print(f"{R}❌ Error: {e}{END}")
    finally:
        await client.disconnect()

def main():
    # 1. License verification first
    verify_license()
    
    # 2. Run the bot
    try:
        asyncio.run(extract_and_run())
    except KeyboardInterrupt:
        print(f"\n{Y}⏹️ Stopped by user{END}")
    except Exception as e:
        print(f"{R}❌ Fatal Error: {e}{END}")
        sys.exit(1)

if __name__ == "__main__":
    main()
