#!/usr/bin/env python3
"""
Gram Drop Bot - Working Version
Priority: Pending → Daily Bonus → Ads
"""

import requests
import json
import time
import random
import sys
from datetime import datetime
import hashlib
import uuid

class GramDropBot:
    def __init__(self, init_data: str):
        self.base_url = "https://modapkam.shop"
        self.api_url = f"{self.base_url}/api"
        self.session = requests.Session()
        
        self.session.headers.update({
            'host': 'modapkam.shop',
            'sec-ch-ua-platform': '"Android"',
            'user-agent': 'Mozilla/5.0 (Linux; Android 16; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.7922.169 Safari/537.36 Telegram-Android/12.6.4',
            'content-type': 'application/json',
            'x-telegram-initdata': init_data,
            'x-device-id': self._gen_device_id(),
            'accept': '*/*',
            'x-requested-with': 'org.telegram.messenger.web',
            'referer': 'https://modapkam.shop/',
            'accept-encoding': 'gzip, deflate',
            'accept-language': 'en-IN,en-US;q=0.9,en;q=0.8',
        })
        
        self.user_data = None
        self.balance = 0
        self.pending_claim = None
        self.daily_bonus_claimed = False
        self.stats = {'total_earned': 0, 'start_balance': 0}
    
    def _gen_device_id(self) -> str:
        fp = "1920x1080|24|8|5|Linux|Asia/Kolkata|en-US"
        return hashlib.sha256(f"{fp}|{uuid.uuid4()}".encode()).hexdigest()[:40]
    
    def _request(self, method: str, endpoint: str, data: Dict = None) -> Dict:
        url = f"{self.api_url}{endpoint}"
        try:
            if method == 'POST':
                r = self.session.post(url, json=data or {})
            else:
                r = self.session.get(url)
            
            if not r.content:
                return {"error": "empty_response"}
            return r.json()
        except:
            return {"error": "request_failed"}
    
    def get_user(self):
        resp = self._request('GET', '/me')
        if 'error' in resp:
            return None
        self.user_data = resp.get('user', {})
        self.balance = self.user_data.get('balance', 0)
        self.pending_claim = self.user_data.get('pendingClaim')
        self.daily_bonus_claimed = self.user_data.get('dailyBonusClaimed', False)
        if self.stats['start_balance'] == 0:
            self.stats['start_balance'] = self.balance
        return resp
    
    def _watch_ad(self, purpose: str) -> tuple:
        """Watch ad and return (success, nonce)"""
        resp = self._request('POST', '/ads/start', {'purpose': purpose})
        if 'error' in resp:
            return False, None
        
        nonce = resp.get('nonce')
        if not nonce:
            return False, None
        
        min_watch = resp.get('minWatch', 30)
        watch_time = min_watch + random.randint(1, 3)
        
        for i in range(watch_time, 0, -1):
            print(f"\r   ⏱️ {i:2d}s  ", end='', flush=True)
            time.sleep(1)
        print()
        
        time.sleep(random.uniform(0.5, 1.5))
        
        comp = self._request('POST', '/ads/complete', {'nonce': nonce})
        if 'error' in comp:
            return False, None
        
        return True, nonce
    
    def claim_pending(self) -> int:
        if not self.pending_claim:
            return 0
        
        sid = self.pending_claim.get('sessionId')
        reward = self.pending_claim.get('reward', 0)
        game = self.pending_claim.get('game', 'unknown')
        
        print(f"📌 Claiming {reward} GD from {game}...")
        
        success, nonce = self._watch_ad('game')
        if not success:
            return 0
        
        resp = self._request('POST', '/games/claim', {'sessionId': sid, 'adNonce': nonce})
        if 'error' in resp:
            return 0
        
        self.pending_claim = None
        self.balance = resp.get('balance', self.balance)
        self.stats['total_earned'] += resp.get('reward', 0)
        
        return resp.get('reward', 0)
    
    def claim_daily_bonus(self) -> int:
        if self.daily_bonus_claimed:
            return 0
        
        print("📌 Daily bonus...")
        success, nonce = self._watch_ad('bonus')
        if not success:
            return 0
        
        resp = self._request('POST', '/bonus/claim', {'adNonce': nonce})
        if 'error' in resp:
            return 0
        
        self.daily_bonus_claimed = True
        self.balance = resp.get('balance', self.balance)
        self.stats['total_earned'] += resp.get('reward', 0)
        
        return resp.get('reward', 0)
    
    def get_ads_info(self):
        if not self.user_data:
            self.get_user()
        counters = self.user_data.get('adCounters', {})
        adsgram = counters.get('adsgram', {'used': 0, 'cap': 8})
        monetag = counters.get('monetag', {'used': 0, 'cap': 6})
        return {
            'adsgram': {
                'used': adsgram.get('used', 0),
                'cap': adsgram.get('cap', 8),
                'remaining': max(0, adsgram.get('cap', 8) - adsgram.get('used', 0))
            },
            'monetag': {
                'used': monetag.get('used', 0),
                'cap': monetag.get('cap', 6),
                'remaining': max(0, monetag.get('cap', 6) - monetag.get('used', 0))
            }
        }
    
    def run(self):
        print("\n" + "="*50)
        print("🤖 GRAM DROP BOT")
        print("="*50)
        
        self.get_user()
        print(f"Balance: {self.balance} GD")
        print(f"Daily Bonus: {'✅ Claimed' if self.daily_bonus_claimed else '❌ Available'}")
        if self.pending_claim:
            print(f"⚠️ Pending: {self.pending_claim.get('reward', 0)} GD")
        
        # STEP 1: PENDING CLAIMS
        if self.pending_claim:
            print("\n📌 STEP 1: PENDING CLAIMS")
            reward = self.claim_pending()
            if reward:
                print(f"✅ Claimed: +{reward} GD")
            self.get_user()
            time.sleep(2)
        
        # STEP 2: DAILY BONUS
        print("\n📌 STEP 2: DAILY BONUS")
        if not self.daily_bonus_claimed:
            reward = self.claim_daily_bonus()
            if reward:
                print(f"✅ Bonus: +{reward} GD")
        else:
            print("ℹ️  Already claimed today")
        time.sleep(2)
        
        # STEP 3: ADS (Round Robin)
        print("\n📌 STEP 3: ADS (Round Robin)")
        print("   Pattern: Adsgram → Monetag → Adsgram → Monetag → ...")
        print("   Stops when BOTH limits are reached")
        
        round_num = 0
        total_ads = 0
        while True:
            round_num += 1
            info = self.get_ads_info()
            
            # Check if both limits reached
            if info['adsgram']['remaining'] <= 0 and info['monetag']['remaining'] <= 0:
                print("   ✅ ALL ADS LIMITS REACHED!")
                break
            
            # Round-robin: Adsgram on odd, Monetag on even
            if round_num % 2 == 1 and info['adsgram']['remaining'] > 0:
                print(f"\n   📺 Adsgram ad... ({info['adsgram']['remaining']} left)")
                success, _ = self._watch_ad('earn')
                if success:
                    self.get_user()
                    total_ads += 1
                    print(f"   ✅ Adsgram: +1000 GD")
                    time.sleep(10)
                else:
                    print("   ❌ Adsgram failed")
                    time.sleep(5)
                    
            elif info['monetag']['remaining'] > 0:
                print(f"\n   📺 Monetag ad... ({info['monetag']['remaining']} left)")
                success, _ = self._watch_ad('monetag')
                if success:
                    self.get_user()
                    total_ads += 1
                    print(f"   ✅ Monetag: +200 GD")
                    time.sleep(10)
                else:
                    print("   ❌ Monetag failed")
                    time.sleep(5)
            
            if round_num % 5 == 0:
                self.get_user()
        
        # FINAL SUMMARY
        self.get_user()
        print("\n" + "="*50)
        print("📊 FINAL SUMMARY")
        print("="*50)
        print(f"Start balance:  {self.stats['start_balance']} GD")
        print(f"Current balance: {self.balance} GD")
        print(f"Total earned:   +{self.stats['total_earned']} GD")
        print(f"Ads watched:    {total_ads}")
        if self.pending_claim:
            print(f"⚠️ Pending: {self.pending_claim.get('reward', 0)} GD")
        print("="*50)


def main():
    print("="*50)
    print("🤖 GRAM DROP BOT")
    print("="*50)
    print("Priority:")
    print("  1️⃣ Pending claims")
    print("  2️⃣ Daily bonus")
    print("  3️⃣ ADS (round-robin)")
    print("="*50 + "\n")
    
    init = input("Paste init_data: ").strip()
    if not init:
        return
    
    bot = GramDropBot(init)
    if not bot.get_user():
        print("❌ Auth failed - check init_data")
        return
    bot.run()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Exited")
    except Exception as e:
        print(f"Error: {e}")
