#!/usr/bin/env python3
"""
RollerCoin Bot - WITH AUTO REFRESH
Gets fresh tokens automatically using refresh token
"""

import json
import time
import random
import base64
import requests
import websocket
import threading
from datetime import datetime, timedelta

# ==================== TOKENS (may be expired, will auto-refresh) ====================

ACCESS_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiNjljOWQ1MDM5Yzk5MWM1Zjk2MGZiYjNhIiwic2Vzc2lvbl9pZCI6IjZhODQ1OGZjZmYyOTMwOTQ1OTMyNWU0YSIsImlzX2Jhbm5lZCI6ZmFsc2UsImJhbl9kYXRlX3RvIjpudWxsLCJ2ZXJpZmllZCI6dHJ1ZSwiY29tcGxldGVkIjp0cnVlLCJpYXQiOjE3ODcwNTg0MjgsImV4cCI6MTc4NzA1OTAyOH0.SG_df5e4pFWIJU1ZPSKNFgIvSfnKNtovELk2nJ5b67M"

REFRESH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzZXNzaW9uX2lkIjoiNmE4NDU4ZmNmZjI5MzA5NDU5MzI1ZTRhIiwidG9rZW4iOiI0NmVhZTJhMC1hMmMzLTRlODgtYjcxNC00NDBhYTEzN2JiNWMiLCJpYXQiOjE3ODcwNTg0MjgsImV4cCI6MTgxODYxNjAyOH0.sH3f8h1U_UAUZEEcoft3ItNbJ0S9QKN1CLuTEYrRMiE"

CSRF_TOKEN = "ee6ae560-8ef5-444b-811e-84e896a5"

# ==================== COOKIE ====================

COOKIE_STRING = """cf_clearance=511S5oi9k2pGcBUSEVrHYDIed6ZniUqDT1wWDlADnQs-1786966576-1.2.1.1-_QPCwqFCxME3DyT6ReEC3GpNV7VhU8XjfmXwByATyHJ62Q_1f7yjfHU121U3nas7g_W7819zERcv.Wxl6ZHTc_zZbU3dSpqju3ehs4K3nr6nQ0.6JLmYBkf79scZYpWlL81UA76U38w1I1nLVtbugq0qlGSFYVxe6II3Otz.vO1W9eSWoMVGpSSh6dXrAu6hM2hooKibR2yb79Twe.EI1HJFexlqdMxIkhJl0Q5rJjT.66Er5EoJSY550yE.FMzCFY0PU34CMq8khMD3rd5KUSk5_6FTLJPaUFF7q8Y8YIuHEW6NG7Hlu75njGJej2WviUjr6igu88lVqwGVjqWnz02YVJCFL_YOa4v9gOvAlvCp.vUJzurvAGc6P85zRxh_cIn3fvb31XDUuT8H4S3F5d8kGBYajV51q65_nOjIQAGqmHbyAyl_iItaLB3mEEpx7_gV0aM_xMyYrURQ0xwxblOWKRwIVOli3ZcUfNWrvisw_AwCGHcUnaXD0Xrm6yJCo26QIv9OvUSiXob2z49.eg; __utmzz=utmccn=(not set); _twpid=tw.1786966576925.457375426384139958; _fbp=fb.1.1786966581116.207462195242933415; _hjSessionUser_5023153=eyJpZCI6ImZhYzNmODgwLWU2NDUtNTNhZS05YmI1LTU3YjcyOGQ4ZGNiMiIsImNyZWF0ZWQiOjE3ODY5NjY1Nzg3MDUsImV4aXN0aW5nIjp0cnVlfQ==; _ga=GA1.1.430292490.1786966588; _tt_enable_cookie=1; _ttp=01M0ABSG8YKRB0FYXS5F797KG9_.tt.1; __utmzzses=1; _hjSession_5023153=eyJpZCI6IjRhMzc2NzBkLWY2MWMtNDBiOC04NTI2LTdhYmZlOTgzYzdhNiIsImMiOjE3ODcwNTgzNDM2NTAsInMiOjAsInIiOjAsInNiIjowLCJzciI6MCwic2UiOjAsImZzIjowLCJzcCI6MH0=; _gcl_au=1.1.1574603056.1786966595.73101878.1787058355.1787058399.962289417.1787054328.1787058399; _ga_E1EC8YJJJ3=GS2.1.s1787058337$o4$g1$t1787058443$j16$l0$h0$dgDtGpIwXqnxi4m_64VzNF2IOeRu5OGjxpw; ttcsid=1787058343622::GYIRGqfTBufctm3V3vj4.2.1787058446763.0::1.86427.102869::79731.18.356.453::0.0.0; ttcsid_D9K8MUBC77UBLLNU9BQ0=1787058343620::6gbTARdTrtin5qil5ans.2.1787058446763.1; x-csrf=%7B%22expiration%22:%222026-08-18T14:07:32.718887924Z%22%2C%22token%22:%22ee6ae560-8ef5-444b-811e-84e896a5%22%7D; ph_phc_q2wMwVbDcsNuUUxCMB8XacLdxeBRSLHDxr37VNFrT43t_posthog=%7B%22%24device_id%22%3A%2201a00f82-1acb-70f2-8c85-4f5f7cb690dc%22%2C%22distinct_id%22%3A%2269c9d5039c991c5f960fbb3a%22%2C%22%24sesid%22%3A%5B1787058458964%2C%2201a014fa-356b-7b4f-9a0b-a626db892bcc%22%2C1787058337110%5D%2C%22%24epp%22%3Atrue%2C%22%24initial_person_info%22%3A%7B%22r%22%3A%22https%3A%2F%2Frollercoin.com%2Fgame%2Fplay_game%3F__cf_chl_tk%3DXCEdh4uaFG0zxGZMMGzdaN3DfghZhxjKr.l4Uf1BsMU-1786966567-1.0.1.1-gTL2nkhXSdrj3SvTF4PkipT_gBhem7dz5AyiPL5OsUo%22%2C%22u%22%3A%22https%3A%2F%2Frollercoin.com%2Fgame%2Fplay_game%22%7D%2C%22%24user_state%22%3A%22identified%22%7D; registered=1"""

# ==================== GAME CONFIG ====================

GAMES = {
    "coinclick": {"id": "67a4dfd5ba6d579d5731179c", "name": "CoinClick"},
    "hamster_climber": {"id": "67a4dfd5ba6d579d5731171a", "name": "Hamster Climber"},
    "2048_coins": {"id": "67a4dfd5ba6d579d57311751", "name": "2048 Coins"},
    "crypto_hex": {"id": "672cd38108bbf05447f8266", "name": "Crypto Hex"},
    "coin_flip": {"id": "67a4dfd5ba6d579d57311746", "name": "Coin Flip"},
    "coin_match": {"id": "67a4dfd5ba6d579d57311770", "name": "Coin Match"}
}

MODES = ["normal", "hard", "easy", "win", "expert"]

# ==================== TOKEN MANAGER ====================

class TokenManager:
    def __init__(self, access_token, refresh_token, cookie_string):
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.cookie_string = cookie_string
        self._token_data = None
        self.lock = threading.Lock()
        self._parse_token(access_token)
    
    def _parse_token(self, token):
        try:
            payload = token.split('.')[1]
            payload += '=' * (4 - len(payload) % 4)
            decoded = base64.b64decode(payload)
            self._token_data = json.loads(decoded)
            return self._token_data
        except:
            return None
    
    def is_expired(self):
        if not self._token_data:
            return True
        exp = datetime.fromtimestamp(self._token_data['exp'])
        return datetime.now() >= exp
    
    def refresh(self):
        with self.lock:
            try:
                print("🔄 Refreshing token...")
                
                headers = {
                    "Host": "rollercoin.com",
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                    "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
                    "Origin": "https://rollercoin.com",
                    "Referer": "https://rollercoin.com/game/choose_game",
                    "Cookie": self.cookie_string
                }
                
                body = {"refresh_token": self.refresh_token}
                
                response = requests.post(
                    "https://rollercoin.com/api/auth/refresh",
                    headers=headers,
                    json=body,
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('success'):
                        self.access_token = data['data']['access_token']
                        self.refresh_token = data['data']['refresh_token']
                        self._parse_token(self.access_token)
                        exp = datetime.fromtimestamp(self._token_data['exp'])
                        print(f"✅ Token refreshed! Expires: {exp}")
                        return True
                
                print(f"❌ Refresh failed: {response.text[:200]}")
                return False
                
            except Exception as e:
                print(f"❌ Error refreshing: {e}")
                return False
    
    def get_token(self):
        if self.is_expired():
            print("⚠️ Token expired, refreshing...")
            if not self.refresh():
                return None
        return self.access_token

# ==================== BOT ====================

class RollerCoinBot:
    def __init__(self, token_manager):
        self.token_manager = token_manager
        self.ws = None
        self.connected = False
        self.games_played = 0
        self.rewards = 0
        self.ws_url = None
    
    def get_cookie_string(self):
        return self.token_manager.cookie_string
    
    def on_message(self, ws, message):
        try:
            data = json.loads(message)
            cmd = data.get('cmd')
            
            if cmd == 'auth_success':
                print("✅ Authentication successful!")
                self.connected = True
                
            elif cmd == 'auth_failed' or cmd == 'system_error':
                print(f"❌ Auth failed: {data.get('cmdval', 'Unknown')}")
                self.connected = False
                
            elif cmd == 'reward':
                value = data.get('cmdval', 'Unknown')
                self.rewards += 1
                print(f"💰 REWARD CLAIMED! {value}")
                
            elif cmd == 'game_finished':
                self.games_played += 1
                print(f"🎮 Game FINISHED! (Total: {self.games_played})")
                
            elif cmd == 'game_started':
                print("🎮 Game STARTED!")
                
            elif cmd == 'no_games':
                print("📭 No games available, waiting...")
                
            elif cmd == 'pong':
                pass
                
            elif cmd in ['balance', 'profile', 'rank', 'power', 'pool_power_response']:
                pass
                
            elif cmd:
                print(f"📨 {cmd}: {str(data)[:100]}...")
                
        except json.JSONDecodeError:
            print(f"📨 Raw: {message[:100]}...")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def on_error(self, ws, error):
        print(f"❌ WebSocket error: {error}")
        self.connected = False
    
    def on_close(self, ws, close_status_code, close_msg):
        print(f"🔌 Disconnected")
        self.connected = False
    
    def on_open(self, ws):
        token = self.token_manager.get_token()
        if not token:
            print("❌ No valid token!")
            self.connected = False
            return
        
        print("🔗 Connected!")
        self.connected = True
        
        # Send authentication
        ws.send(json.dumps({"type": "auth", "token": token}))
        print("📤 Auth sent")
        
        # Send ping
        ws.send(json.dumps({"type": "ping"}))
    
    def connect(self):
        token = self.token_manager.get_token()
        if not token:
            print("❌ Cannot connect - no valid token")
            return False
        
        url = f"wss://ws.rollercoin.com/cmd?token={token}"
        self.ws_url = url
        
        print(f"🔗 Connecting to WebSocket...")
        
        headers = {
            "Host": "ws.rollercoin.com",
            "Origin": "https://rollercoin.com",
            "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
            "Cookie": self.get_cookie_string()
        }
        
        self.ws = websocket.WebSocketApp(
            url,
            header=headers,
            on_open=self.on_open,
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close
        )
        
        wst = threading.Thread(target=self.ws.run_forever)
        wst.daemon = True
        wst.start()
        
        time.sleep(3)
        return self.connected
    
    def reconnect(self):
        print("🔄 Reconnecting...")
        if self.ws:
            try:
                self.ws.close()
            except:
                pass
            self.ws = None
        
        self.connected = False
        time.sleep(2)
        return self.connect()
    
    def start_game(self, game_id, mode="normal"):
        if not self.connected:
            return False
        self.ws.send(json.dumps({"type": "start_game", "game_id": game_id, "mode": mode}))
        return True
    
    def send_click(self):
        if not self.connected:
            return False
        self.ws.send(json.dumps({
            "type": "game_event",
            "event": "click",
            "x": random.randint(0, 500),
            "y": random.randint(0, 500)
        }))
        return True
    
    def finish_game(self, score=0):
        if not self.connected:
            return False
        self.ws.send(json.dumps({"type": "finish_game", "score": score}))
        return True
    
    def run(self):
        print("=" * 70)
        print("  🚀 ROLLER COIN BOT - AUTO REFRESH")
        print("=" * 70)
        print()
        
        # Show token status
        print("🔑 Token status:")
        if self.token_manager._token_data:
            exp = datetime.fromtimestamp(self.token_manager._token_data['exp'])
            print(f"   Expires: {exp}")
            print(f"   Current: {datetime.now()}")
            if self.token_manager.is_expired():
                print("   ⚠️ TOKEN EXPIRED - will refresh on connect")
            else:
                remaining = exp - datetime.now()
                print(f"   Remaining: {remaining}")
        print()
        
        print("🔗 Connecting...")
        if not self.connect():
            print("❌ Failed to connect! Will retry...")
            time.sleep(5)
            if not self.connect():
                print("❌ Still failed. Please get a fresh token.")
                return
        
        print("✅ Connected! Starting game loop...")
        print()
        
        try:
            while True:
                if not self.connected:
                    print("⚠️ Disconnected! Reconnecting...")
                    self.reconnect()
                    time.sleep(5)
                    continue
                
                # Check token
                if self.token_manager.is_expired():
                    print("⚠️ Token expired, refreshing...")
                    self.token_manager.refresh()
                    self.reconnect()
                    continue
                
                # Pick random game
                game_name = random.choice(list(GAMES.keys()))
                game = GAMES[game_name]
                mode = random.choice(MODES)
                
                print(f"\n🎮 Game: {game['name']} ({mode})")
                
                # Start
                if not self.start_game(game['id'], mode):
                    print("❌ Failed to start game!")
                    time.sleep(5)
                    continue
                
                time.sleep(1)
                
                # Play
                duration = random.randint(3, 8)
                for i in range(duration):
                    self.send_click()
                    time.sleep(random.uniform(0.5, 1.2))
                    if (i + 1) % 2 == 0 or i == duration - 1:
                        print(f"   Playing... {i+1}/{duration}s", end="\r")
                print()
                
                # Finish
                score = random.randint(50, 500)
                self.finish_game(score)
                
                print(f"📤 Finished with score: {score}")
                print(f"📊 Games: {self.games_played}, Rewards: {self.rewards}")
                
                # Wait
                wait_time = random.randint(20, 40)
                print(f"⏳ Waiting {wait_time}s...")
                time.sleep(wait_time)
                
        except KeyboardInterrupt:
            print("\n🛑 Bot stopped")
            print(f"📊 Games: {self.games_played}, Rewards: {self.rewards}")

# ==================== MAIN ====================

if __name__ == "__main__":
    print("💡 Getting fresh token...")
    
    # Try to get a fresh token using refresh
    token_manager = TokenManager(ACCESS_TOKEN, REFRESH_TOKEN, COOKIE_STRING)
    
    # Force refresh to get a new token
    if token_manager.is_expired():
        print("⚠️ Current token expired, attempting refresh...")
        if not token_manager.refresh():
            print("❌ Auto-refresh failed!")
            print()
            print("📋 MANUAL FIX:")
            print("1. Open Chrome and go to https://rollercoin.com")
            print("2. Login and refresh the page")
            print("3. Open Console (F12) and run:")
            print("   localStorage.getItem('token')")
            print("4. Copy the value and update ACCESS_TOKEN in the script")
            exit(1)
    
    bot = RollerCoinBot(token_manager)
    bot.run()
