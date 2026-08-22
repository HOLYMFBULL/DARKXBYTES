import sys
import os
import time
import glob
import asyncio
import urllib.parse
import base64
import json
import random
import string
import shutil
import re
import aiohttp
import requests
from telethon import TelegramClient
from telethon.tl.functions.messages import RequestWebViewRequest
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.errors import SessionPasswordNeededError

# ---------------------------------------------------------
# LICENSE CONFIGURATION
# ---------------------------------------------------------
API_BASE_URL = "https://darkxbytes.pages.dev"
SCRIPT_ID = "be113ee3-ad25-4203-9105-00cee1f4efbd"
# ---------------------------------------------------------

def verify_license():
    """Verify the license key before running the script"""
    clear_terminal()
    print_banner("🔒 LICENSE VERIFICATION")
    print_line()
    print("  This script is protected by DarkXBytes Security")
    print("  Please enter your valid license key to continue")
    print_line()
    
    license_key = input("\n🔑 Enter your License Key: ").strip()
    
    if not license_key:
        print_status("License key cannot be empty.", "error")
        sys.exit(1)

    print_status("Verifying with server...", "progress")
    
    url = f"{API_BASE_URL}/api/license/verify"
    payload = {
        "license": license_key,
        "script_id": SCRIPT_ID
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200 and response.json().get("valid"):
            print_status("Access Granted! License is valid.", "success")
            time.sleep(1)
            return True
        elif response.status_code == 401:
            print_status("Access Denied: License is invalid or has expired.", "error")
            sys.exit(1)
        else:
            print_status(f"Verification failed (Error Code: {response.status_code})", "error")
            sys.exit(1)
            
    except requests.exceptions.RequestException:
        print_status("Connection Error: Unable to reach the verification server.", "error")
        sys.exit(1)

# --- CONFIGURATION ---
API_ID = 35898257
API_HASH = 'fb06985ea797ac51aaa1e6d1168ceaaa'
BOT_USERNAME = "OneGramappbot"
REFERRAL_ID = "8597801059"  # Your Telegram ID for referral

# --- COLORS ---
C = "\033[96m"
C_L = "\033[36m"
G = "\033[92m"
Y = "\033[93m"
R = "\033[91m"
P = "\033[95m"
P_L = "\033[35m"
W = "\033[97m"
BOLD = "\033[1m"
DIM = "\033[2m"
RES = "\033[0m"

def get_width():
    return shutil.get_terminal_size().columns

def clear_terminal():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner(title):
    w = get_width()
    print(f"{C}◈{'━' * (w - 2)}◈{RES}")
    print(f"{C}◈ {BOLD}{W}{title.center(w - 4)}{RES} {C}◈{RES}")
    print(f"{C}◈{'━' * (w - 2)}◈{RES}")

def print_line():
    w = get_width()
    print(f"{C_L}{'─' * w}{RES}")

def print_status(message, status="info"):
    """Print a status message with proper formatting"""
    symbols = {
        "info": f"{C}[*]{RES}",
        "success": f"{G}[+]{RES}",
        "error": f"{R}[!]{RES}",
        "warning": f"{Y}[!]{RES}",
        "progress": f"{P}[>]{RES}"
    }
    print(f"{symbols.get(status, symbols['info'])} {message}")

async def loading_animation(text, duration=2):
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end_time = time.time() + duration
    i = 0
    while time.time() < end_time:
        print(f"\r{Y}{frames[i % len(frames)]}{RES} {W}{text}{RES}", end="")
        await asyncio.sleep(0.1)
        i += 1
    print("\r" + " " * get_width(), end="\r")

def generate_fingerprint():
    return ''.join(random.choices(string.hexdigits.lower(), k=32))

def get_referer_header():
    """Generate the referral header with your Telegram ID"""
    return f"https://onegram.nirajdevbots.space/?tgWebAppStartParam=ref_{REFERRAL_ID}"

def generate_adsgram_url(init_data_raw):
    parsed_data = dict(urllib.parse.parse_qsl(init_data_raw))
    filtered_pairs = []
    signature = parsed_data.get('signature', '')
    for key, value in parsed_data.items():
        if key not in ('hash', 'signature'):
            filtered_pairs.append(f"{key}={value}")
    filtered_pairs.sort()
    data_check_string_raw = "\n".join(filtered_pairs)
    encoded_bytes = base64.urlsafe_b64encode(data_check_string_raw.encode('utf-8'))
    data_check_string = encoded_bytes.decode('utf-8').rstrip('=')
    user_data = json.loads(parsed_data.get('user', '{}'))
    tg_id = user_data.get('id', '')
    language = user_data.get('language_code', 'id')
    chat_type = parsed_data.get('chat_type', 'sender')
    chat_instance = parsed_data.get('chat_instance', '')
    params = {
        "envType": "telegram",
        "blockId": "40431",
        "platform": "Linux aarch64",
        "language": language,
        "chat_type": chat_type,
        "chat_instance": chat_instance,
        "top_domain": "onegram.nirajdevbots.space",
        "signature": signature,
        "data_check_string": data_check_string,
        "sdk_version": "2.2.1",
        "tg_id": tg_id,
        "tg_platform": "android",
        "tma_version": "9.6",
        "request_id": ''.join(random.choices(string.digits, k=30)), 
        "raw": ''.join(random.choices(string.hexdigits.lower(), k=64))
    }
    query_string = urllib.parse.urlencode(params)
    return f"https://api.adsgram.ai/adv?{query_string}"

class MonetagBypass:
    def __init__(self, session: aiohttp.ClientSession, token: str):
        self.session = session
        self.token = token
        self.headers = {
            'authorization': f'Bearer {token}',
            'content-type': 'application/json',
            'user-agent': 'Mozilla/5.0 (Linux; Android 16; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.7922.169 Safari/537.36 Telegram-Android/12.6.4 (Samsung SM-X110; Android 16; SDK 36; AVERAGE)',
            'origin': 'https://onegram.nirajdevbots.space',
            'referer': get_referer_header(),
            'x-requested-with': 'org.telegram.messenger.web',
            'sec-ch-ua-platform': '"Android"',
            'sec-ch-ua': '"Not=A?Brand";v="99", "Android WebView";v="151", "Chromium";v="151"',
            'sec-ch-ua-mobile': '?0',
            'accept': '*/*',
            'accept-encoding': 'gzip, deflate, br, zstd',
            'accept-language': 'en-IN,en-US;q=0.9,en;q=0.8'
        }
    
    async def watch_monetag_ad(self) -> dict:
        session_data = await self._start_session()
        if not session_data:
            return {'success': False, 'error': 'Failed to start session'}
        
        session_token = session_data.get('sessionToken') or session_data.get('token') or session_data.get('nonce')
        if not session_token:
            return {'success': False, 'error': 'No session token in response'}
        
        await asyncio.sleep(3)
        reward_data = await self._watch_ad(session_token)
        return reward_data
    
    async def _start_session(self) -> dict:
        url = 'https://onegram.nirajdevbots.space/api/ads/session'
        payload = {'provider': 'monetag'}
        
        try:
            async with self.session.post(url, json=payload, headers=self.headers) as resp:
                if resp.status == 200:
                    return await resp.json()
                else:
                    return None
        except Exception as e:
            return None
    
    async def _watch_ad(self, session_token: str) -> dict:
        url = 'https://onegram.nirajdevbots.space/api/ads/watch'
        payload = {
            'provider': 'monetag',
            'sessionToken': session_token
        }
        
        try:
            async with self.session.post(url, json=payload, headers=self.headers) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return {'success': True, **data}
                else:
                    return {'success': False, 'error': await resp.text()}
        except Exception as e:
            return {'success': False, 'error': str(e)}

async def get_telegram_client():
    """Create a new Telegram client without saving session"""
    clear_terminal()
    print_banner("TELEGRAM LOGIN")
    print_status("No session found. Please login to continue.", "warning")
    print_line()
    
    client = TelegramClient('temp_session', API_ID, API_HASH)
    
    try:
        await client.start()
        print_status("Successfully logged in!", "success")
        return client
    except SessionPasswordNeededError:
        print_status("Two-factor authentication enabled", "warning")
        password = input(f"{Y}[?] Enter your 2FA password: {RES}")
        await client.sign_in(password=password)
        print_status("Successfully logged in with 2FA!", "success")
        return client
    except Exception as e:
        print_status(f"Login failed: {e}", "error")
        return None

async def get_init_data(client):
    """Get init data from the bot"""
    try:
        if os.path.exists("init_data.txt"):
            with open("init_data.txt", "r") as f:
                cached_data = f.read().strip()
                if cached_data:
                    return cached_data
        
        bot = await client.get_input_entity(BOT_USERNAME)
        result = await client(RequestWebViewRequest(
            peer=bot,
            bot=bot,
            platform="android",
            from_bot_menu=False,
            url="https://onegram.nirajdevbots.space"
        ))
        raw_init_data = result.url.split("tgWebAppData=")[1].split("&tgWebAppVersion")[0]
        init_data = urllib.parse.unquote(raw_init_data)
        
        with open("init_data.txt", "w") as f:
            f.write(init_data)
        return init_data
    except Exception as e:
        print_status(f"Error getting init data: {e}", "error")
        return None

async def process_adsgram_ad_silent(http_session, init_data, headers):
    """Process Adsgram ad silently - no output of bypass details"""
    try:
        ads_url = generate_adsgram_url(init_data)
        
        ads_headers = {
            'Host': "api.adsgram.ai",
            'Cache-Control': "max-age=0",
            'X-Color-Scheme': "dark",
            'sec-ch-ua-platform': "\"Android\"",
            'sec-ch-ua': "\"Not;A=Brand\";v=\"8\", \"Chromium\";v=\"150\", \"Android WebView\";v=\"150\"",
            'sec-ch-ua-mobile': "?1",
            'X-Viewport-Height': "771.4286",
            'X-Is-Fullscreen': "false",
            'Origin': "https://onegram.nirajdevbots.space",
            'X-Requested-With': "org.telegram.messenger.web",
            'Sec-Fetch-Site': "cross-site",
            'Sec-Fetch-Mode': "cors",
            'Sec-Fetch-Dest': "empty",
            'Referer': get_referer_header(),
            'Accept-Language': "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7"
        }
        
        target_urls = []
        async with http_session.get(ads_url, headers=ads_headers) as res_ads:
            data = await res_ads.json()
            for banner in data.get('banners', []):
                for t in banner.get('banner', {}).get('trackings', []):
                    name = t.get('name', '').lower()
                    if name != 'skip':
                        target_urls.append({'name': name, 'url': t.get('value')})
                for asset in banner.get('banner', {}).get('bannerAssets', []):
                    if asset.get('name') == 'vast':
                        vast_urls = re.findall(r'<!\[CDATA\[\s*(https://api\.adsgram\.ai/[^\]]+)\s*\]\]>', asset.get('value', ''))
                        for vu in vast_urls:
                            match = re.search(r'type=([a-zA-Z0-9_]+)', vu, re.IGNORECASE)
                            if match and match.group(1).lower() != 'skip':
                                target_urls.append({'name': match.group(1).lower(), 'url': vu.strip()})
        
        # Silent processing - fire all tracking URLs without output
        for u in target_urls:
            try:
                async with http_session.get(u['url']):
                    pass
                await asyncio.sleep(0.3)
            except Exception:
                pass
        
        # Simulate ad viewing silently
        await asyncio.sleep(20)
        
        return {'success': True}
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

async def process_account():
    client = await get_telegram_client()
    if not client:
        print_status("Failed to login. Exiting...", "error")
        return
    
    init_data = await get_init_data(client)
    if not init_data:
        print_status("Failed to get init data", "error")
        await client.disconnect()
        return
    
    clear_terminal()
    print_banner("ONE GRAM AUTO-BOT")
    await loading_animation("Initializing System...", 2)
    
    async with aiohttp.ClientSession() as http_session:
        # Base headers with referral for all requests
        base_headers = {
            'host': 'onegram.nirajdevbots.space',
            'sec-ch-ua-platform': '"Android"',
            'user-agent': 'Mozilla/5.0 (Linux; Android 12; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.7922.85 Mobile Safari/537.36 Telegram-Android/12.9.2 (Samsung SM-A217F; Android 12; SDK 31; LOW)',
            'sec-ch-ua': '"Not=A?Brand";v="99", "Android WebView";v="151", "Chromium";v="151"',
            'content-type': 'application/json',
            'origin': 'https://onegram.nirajdevbots.space',
            'referer': get_referer_header(),
            'x-requested-with': 'org.telegram.messenger.web'
        }
        
        auth_payload = {"initData": init_data, "fingerprint": generate_fingerprint()}
        await loading_animation("Authenticating with Server...", 2)
        
        async with http_session.post("https://onegram.nirajdevbots.space/api/auth/telegram", 
                                    json=auth_payload, headers=base_headers) as resp:
            auth_data = await resp.json()
            token = auth_data.get('token')
            user_data = auth_data.get('user', {})
            u_name = user_data.get('name') or user_data.get('username')
            
            print(f"{C}✦ {W}Telegram ID {DIM}:{RES} {BOLD}{C}{user_data.get('telegramId')}{RES}")
            print(f"{C}✦ {W}Username    {DIM}:{RES} {BOLD}{C}{u_name}{RES}")
            print(f"{C}✦ {W}Balance     {DIM}:{RES} {BOLD}{G}{user_data.get('balance')} USDT{RES}")
            print_line()
        
        # Headers with authorization for all subsequent requests
        auth_headers = base_headers.copy()
        auth_headers['authorization'] = f"Bearer {token}"
        
        await loading_animation("Checking Channel Requirements...", 2)
        async with http_session.get("https://onegram.nirajdevbots.space/api/verify", headers=auth_headers) as resp:
            verify_data = await resp.json()
        
        for ch in verify_data.get('channels', []):
            if ch['joined']:
                print(f" {C}»{RES} {W}{ch['title']} {G}[ Joined ]{RES}")
            else:
                await loading_animation(f"Joining {ch['title']}...", 2)
                try:
                    await client(JoinChannelRequest(ch['url']))
                    print(f"\r {C}»{RES} {W}{ch['title']} {G}[ SUCCESS ]{RES}" + " " * 20)
                except Exception:
                    print(f"\r {C}»{RES} {W}{ch['title']} {R}[ FAILED ]{RES}" + " " * 20)
        
        await client.disconnect()
        
        await loading_animation("Finalizing Verification...", 1)
        async with http_session.post("https://onegram.nirajdevbots.space/api/verify/check", headers=auth_headers) as resp:
            pass
        
        while True:
            clear_terminal()
            print_banner("ONE GRAM AUTO-BOT")
            await loading_animation("Syncing Account Data...", 2)
            
            async with http_session.get("https://onegram.nirajdevbots.space/api/me", headers=auth_headers) as resp:
                me_data = await resp.json()
            
            u_info = me_data.get('user', {})
            ads_info = me_data.get('ads', {})
            u_name = u_info.get('name') or u_info.get('username')
            
            print(f"{C}👤 {W}ID      {DIM}:{RES} {BOLD}{C}{u_info.get('telegramId')}{RES}")
            print(f"{C}🏷️ {W}User    {DIM}:{RES} {BOLD}{C}{u_name}{RES}")
            print(f"{C}💰 {W}Balance {DIM}:{RES} {BOLD}{G}{u_info.get('balance')} USDT{RES}")
            print_line()
            
            providers = ads_info.get('providers', [])
            adsgram_p = next((p for p in providers if p['provider'] == 'adsgram'), {})
            monetag_p = next((p for p in providers if p['provider'] == 'monetag'), {})
            
            pad_label = 15
            pad_val = 10
            print(f"{W}{' ':<{pad_label}}   {C}{BOLD}Adsgram{RES}  {DIM}|{RES}  {P}{BOLD}Monetag{RES}")
            print(f"{W}{'Daily Limit':<{pad_label}}{RES} {DIM}:{RES} {G}{str(adsgram_p.get('dailyLimit', 0)):<{pad_val}}{RES} {P_L}{str(monetag_p.get('dailyLimit', 0))}{RES}")
            print(f"{W}{'Reward':<{pad_label}}{RES} {DIM}:{RES} {Y}{str(adsgram_p.get('reward', 0)):<{pad_val}}{RES} {Y}{str(monetag_p.get('reward', 0))}{RES}")
            print(f"{W}{'Watched Today':<{pad_label}}{RES} {DIM}:{RES} {C_L}{str(adsgram_p.get('watchedToday', 0)):<{pad_val}}{RES} {C_L}{str(monetag_p.get('watchedToday', 0))}{RES}")
            print_line()
            
            adsgram_watched = adsgram_p.get('watchedToday', 0)
            adsgram_limit = adsgram_p.get('dailyLimit', 20)
            monetag_watched = monetag_p.get('watchedToday', 0)
            monetag_limit = monetag_p.get('dailyLimit', 5)
            
            if adsgram_watched >= adsgram_limit and monetag_watched >= monetag_limit:
                print(f"\n{G}✦ Daily limits reached! Bot Paused. ✦{RES}")
                break
            
            # Process Adsgram silently
            if adsgram_watched < adsgram_limit:
                print(f"\n{Y}▶ Watching Adsgram ad ({adsgram_watched + 1}/{adsgram_limit}){RES}")
                await loading_animation("Processing...", 2)
                
                result = await process_adsgram_ad_silent(http_session, init_data, auth_headers)
                
                if result.get('success'):
                    # Refresh balance silently
                    async with http_session.get("https://onegram.nirajdevbots.space/api/me", headers=auth_headers) as refresh:
                        refresh_data = await refresh.json()
                        new_balance = refresh_data.get('user', {}).get('balance', 0)
                        print(f"{G}✓ Ad completed! Balance: {new_balance} USDT{RES}")
                else:
                    print(f"{R}✗ Ad failed{RES}")
                
                await asyncio.sleep(3)
            
            # Process Monetag
            if monetag_watched < monetag_limit:
                print(f"\n{P}▶ Watching Monetag ad ({monetag_watched + 1}/{monetag_limit}){RES}")
                await loading_animation("Processing...", 2)
                
                monetag = MonetagBypass(http_session, token)
                result = await monetag.watch_monetag_ad()
                
                if result.get('success'):
                    reward = result.get('reward', 0)
                    print(f"{G}✓ Ad completed! +{reward} USDT{RES}")
                else:
                    print(f"{R}✗ Ad failed{RES}")
            
            # Cooldown
            print("\n")
            for remain in range(30, 0, -1):
                print(f"\r{C_L}⏱️ Cooldown : {BOLD}{W}{remain}s{RES}" + " " * 20, end="\r")
                await asyncio.sleep(1)

async def main():
    clear_terminal()
    print_banner("ONE GRAM AUTO-BOT")
    print_status(f"Bot: @{BOT_USERNAME}", "info")
    print_line()
    print_status("Session files will NOT be saved", "warning")
    print_status("Login required each run", "warning")
    print_line()
    
    # Clean up old sessions
    sessions = glob.glob("sess*.session")
    if sessions:
        for s in sessions:
            try:
                os.remove(s)
            except:
                pass
        if os.path.exists("temp_session.session"):
            os.remove("temp_session.session")
    
    await process_account()

if __name__ == "__main__":
    try:
        verify_license()
        asyncio.run(main())
        
    except KeyboardInterrupt:
        print(f"\n{Y}[!] Stopped by user{RES}")
    except Exception as e:
        print(f"\n{R}[!] Error: {e}{RES}")
    finally:
        for f in glob.glob("*.session"):
            try:
                os.remove(f)
            except:
                pass
