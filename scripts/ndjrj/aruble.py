#!/usr/bin/env python3
"""
ARUBLE.NET - WORKING BOT (FULLY FIXED)
"""

import requests
import json
import re
import time
import random
import hashlib
import sys
from typing import Dict, Optional, Tuple

# ============================================================
# CONFIGURATION
# ============================================================

CONFIG = {
    "base_url": "https://aruble.net",
    "user_agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    "email": "bruteexe2007@gmail.com",
    "password": "brute@2007",
}

def sha256(data: str) -> str:
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def generate_device_fingerprint() -> str:
    canvas_fp = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAMgAAAAyCAYAAAA..."
    gl_fp = "Google Inc.~ANGLE (Google, Vulkan 1.1.0, ...)"
    data = "|".join([
        CONFIG["user_agent"],
        "en-US",
        "800x600",
        "24",
        "Asia/Kolkata",
        "4",
        "8",
        "Linux armv8l",
        "5",
        canvas_fp,
        gl_fp
    ])
    return sha256(data)

DEVICE_FP = generate_device_fingerprint()

# ============================================================
# COLORS - ALL COLORS ADDED
# ============================================================

class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_color(text: str, color: str = Colors.RESET):
    print(f"{color}{text}{Colors.RESET}")

def clear_line():
    sys.stdout.write('\r' + ' ' * 100 + '\r')
    sys.stdout.flush()

# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def extract_csrf(html: str) -> Optional[str]:
    patterns = [
        r'<meta name="csrf-token" content="([^"]+)"',
        r'<meta name="csrf-token" value="([^"]+)"',
        r'"csrf_token"\s*:\s*"([^"]+)"',
        r'csrf_token\s*=\s*"([^"]+)"',
        r'name="csrf-token" content="([^"]+)"',
    ]
    for pattern in patterns:
        match = re.search(pattern, html, re.IGNORECASE)
        if match:
            return match.group(1)
    return None

def extract_math_question(html: str) -> Tuple[Optional[str], Optional[str], Optional[int]]:
    field_match = re.search(r'<input[^>]*name="([^"]+)"[^>]*id="mathAnswer"', html)
    if not field_match:
        return None, None, None
    field_name = field_match.group(1)
    question_match = re.search(r'<div[^>]*class="[^"]*botcheck-question[^"]*"[^>]*>([^<]+)</div>', html)
    if question_match:
        question_text = question_match.group(1).strip()
    else:
        question_text = "8 * 3 = ?"
    match = re.search(r'(\d+)\s*([\+\-\*\/])\s*(\d+)', question_text)
    if match:
        num1 = int(match.group(1))
        op = match.group(2)
        num2 = int(match.group(3))
        if op == '+': answer = num1 + num2
        elif op == '-': answer = num1 - num2
        elif op == '*': answer = num1 * num2
        elif op == '/': answer = num1 // num2
        else: answer = 0
    else:
        answer = 0
    return field_name, question_text, answer

def extract_token(html: str) -> Optional[str]:
    match = re.search(r'<input[^>]*name="token"[^>]*value="([^"]+)"', html)
    if match:
        return match.group(1)
    return None

def extract_time_field(html: str) -> Optional[str]:
    match = re.search(r'fieldTime:\s*[\'"]?([^\'"]+)[\'"]?', html)
    if match:
        return match.group(1)
    match = re.search(r'name="([^"]+)"[^>]*id="[^"]*time', html, re.IGNORECASE)
    if match:
        return match.group(1)
    return None

# ============================================================
# CAPTCHA SOLVER
# ============================================================

def solve_captcha(session, csrf_token, referer="/"):
    # Check gate
    gate_response = session.get(
        f"{CONFIG['base_url']}/captcha/challenge",
        headers={
            "User-Agent": CONFIG["user_agent"],
            "X-Requested-With": "XMLHttpRequest",
            "Referer": f"{CONFIG['base_url']}{referer}",
            "X-CSRF-Token": csrf_token,
            "X-CSRF-TOKEN": csrf_token,
        }
    )
    
    if gate_response.status_code != 200:
        return None
    
    gate_data = gate_response.json()
    
    if gate_data.get("gate_required"):
        start = session.post(
            f"{CONFIG['base_url']}/captcha/gate/start",
            data={"_csrf_token": csrf_token},
            headers={
                "User-Agent": CONFIG["user_agent"],
                "X-Requested-With": "XMLHttpRequest",
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "Referer": f"{CONFIG['base_url']}{referer}",
                "X-CSRF-Token": csrf_token,
            }
        )
        start_data = start.json()
        if start_data.get("success"):
            gate_key = start_data.get("gate_key")
            moves = random.randint(30, 45)
            time.sleep(1.2)
            complete = session.post(
                f"{CONFIG['base_url']}/captcha/gate/complete",
                data={"gate_key": gate_key, "moves": moves, "_csrf_token": csrf_token},
                headers={
                    "User-Agent": CONFIG["user_agent"],
                    "X-Requested-With": "XMLHttpRequest",
                    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                    "Referer": f"{CONFIG['base_url']}{referer}",
                    "X-CSRF-Token": csrf_token,
                }
            )
    
    # Get challenge
    challenge_response = session.get(
        f"{CONFIG['base_url']}/captcha/challenge",
        headers={
            "User-Agent": CONFIG["user_agent"],
            "X-Requested-With": "XMLHttpRequest",
            "Referer": f"{CONFIG['base_url']}{referer}",
            "X-CSRF-Token": csrf_token,
        }
    )
    
    if challenge_response.status_code != 200:
        return None
    
    challenge = challenge_response.json()
    
    if challenge.get("gate_required"):
        return solve_captcha(session, csrf_token, referer)
    
    captcha_type = challenge.get("type")
    print_color(f"   → CAPTCHA Type: {captcha_type}", Colors.BLUE)
    
    # Calculate answer
    if captcha_type == "slide":
        answer = str(round(challenge.get("target_pct", 0)))
        
    elif captcha_type == "drag_dot":
        answer = json.dumps({
            "x": round(challenge.get("target_x", 0)),
            "y": round(challenge.get("target_y", 0))
        })
        
    elif captcha_type == "least_repeat":
        grid = challenge.get("grid", [])
        counts = {}
        for item in grid:
            icon = item.get("icon")
            counts[icon] = counts.get(icon, 0) + 1
        least = min(counts, key=counts.get)
        for item in grid:
            if item.get("icon") == least:
                answer = str(item.get("id", ""))
                break
                
    elif captcha_type == "icon_order":
        display = challenge.get("display", [])
        answer = json.dumps([item.get("id") for item in display])
        
    else:
        return None
    
    print_color(f"   → Answer: {answer[:50]}...", Colors.CYAN)
    
    # Verify
    verify_response = session.post(
        f"{CONFIG['base_url']}/captcha/verify",
        data={
            "key": challenge.get("key"),
            "answer": answer,
            "_csrf_token": csrf_token
        },
        headers={
            "User-Agent": CONFIG["user_agent"],
            "X-Requested-With": "XMLHttpRequest",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Referer": f"{CONFIG['base_url']}{referer}",
            "X-CSRF-Token": csrf_token,
        }
    )
    
    if verify_response.status_code != 200:
        return None
    
    result = verify_response.json()
    if result.get("success"):
        return result.get("token")
    
    print_color(f"   ❌ Verify failed: {result}", Colors.RED)
    return None

# ============================================================
# COMPLETE BOT
# ============================================================

class ArubleBot:
    def __init__(self):
        self.session = requests.Session()
        self.csrf_token = None
        self.device_fp = DEVICE_FP
        self.claim_count = 0
        self.total_earned = 0.0
        self.start_time = time.time()
        self.balance = 0.0
        
        self.session.headers.update({
            "User-Agent": CONFIG["user_agent"],
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        })
        self.session.cookies.set("device_fp", self.device_fp)
    
    def get_headers(self, referer: str = "/", extra_headers: dict = None) -> dict:
        headers = {"Referer": f"{CONFIG['base_url']}{referer}"}
        if self.csrf_token:
            headers["X-CSRF-Token"] = self.csrf_token
            headers["X-CSRF-TOKEN"] = self.csrf_token
        if extra_headers:
            headers.update(extra_headers)
        return headers
    
    def login(self) -> bool:
        print_color("\n[*] Logging in...", Colors.YELLOW)
        
        response = self.session.get(f"{CONFIG['base_url']}/", headers=self.get_headers("/"))
        csrf = extract_csrf(response.text)
        
        if not csrf:
            print_color("[✗] No CSRF", Colors.RED)
            return False
        
        self.csrf_token = csrf
        print(f"[✓] CSRF: {csrf[:20]}...")
        
        captcha_token = solve_captcha(self.session, self.csrf_token, "/")
        if not captcha_token:
            print_color("[✗] CAPTCHA failed!", Colors.RED)
            return False
        
        login_data = {
            "_csrf_token": self.csrf_token,
            "email": CONFIG["email"],
            "password": CONFIG["password"],
            "captcha_token": captcha_token,
            "remember_me": "1",
            "device_fingerprint": self.device_fp
        }
        
        response = self.session.post(
            f"{CONFIG['base_url']}/api/auth/login",
            data=login_data,
            headers=self.get_headers("/", {
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "Accept": "application/json, text/javascript, */*; q=0.01",
                "X-Requested-With": "XMLHttpRequest",
            })
        )
        
        if response.status_code != 200:
            print_color(f"[✗] Login failed: {response.status_code}", Colors.RED)
            return False
        
        try:
            result = response.json()
            if result.get("success"):
                print_color(f"[✓] Login successful!", Colors.GREEN)
                return True
            else:
                print_color(f"[✗] Login failed: {result}", Colors.RED)
                return False
        except:
            print_color("[✗] Invalid response", Colors.RED)
            return False
    
    def solve_bot_check(self, html: str) -> bool:
        print_color("\n[*] Solving bot-check...", Colors.YELLOW)
        
        csrf = extract_csrf(html)
        if csrf:
            self.csrf_token = csrf
            print(f"[✓] CSRF: {csrf[:20]}...")
        
        token = extract_token(html)
        if not token:
            print_color("[✗] No token", Colors.RED)
            return False
        print(f"[✓] Token: {token[:20]}...")
        
        math_field, math_question, math_answer = extract_math_question(html)
        if not math_field:
            print_color("[✗] No math field!", Colors.RED)
            return False
        print(f"[*] Math: {math_question} → {math_field} = {math_answer}")
        
        time_field = extract_time_field(html)
        if not time_field:
            time_field = "t_9efcea4b"
        
        captcha_token = solve_captcha(self.session, self.csrf_token, "/bot-check")
        if not captcha_token:
            print_color("[✗] Bot-check CAPTCHA failed!", Colors.RED)
            return False
        
        data = {
            "token": token,
            "captcha_token": captcha_token,
            math_field: str(math_answer),
            "_csrf_token": self.csrf_token,
            "mouse_moves": str(random.randint(20, 50)),
            "mouse_linear": str(random.randint(0, 5)),
            "integrity_signals": "",
            time_field: str(random.randint(3000, 8000)),
        }
        
        response = self.session.post(
            f"{CONFIG['base_url']}/bot-check/verify",
            data=data,
            headers=self.get_headers("/bot-check", {
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "X-Requested-With": "XMLHttpRequest",
            })
        )
        
        if response.status_code != 200:
            print_color(f"[✗] Bot-check failed: {response.status_code}", Colors.RED)
            return False
        
        try:
            result = response.json()
            if result.get("success"):
                print_color("[✓] Bot-check passed!", Colors.GREEN)
                return True
            else:
                print_color(f"[✗] Bot-check failed: {result}", Colors.RED)
                return False
        except:
            print_color("[✗] Invalid response", Colors.RED)
            return False
    
    def get_fresh_csrf(self) -> bool:
        print("[*] Getting fresh CSRF...")
        
        self.session.cookies.set("_data_cpc", "1174-1-" + str(int(time.time())))
        
        response = self.session.get(
            f"{CONFIG['base_url']}/faucet",
            headers=self.get_headers("/dashboard", {
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            })
        )
        
        if "/bot-check" in response.url:
            print_color("[!] Bot-check detected!", Colors.YELLOW)
            if self.solve_bot_check(response.text):
                response = self.session.get(
                    f"{CONFIG['base_url']}/faucet",
                    headers=self.get_headers("/bot-check")
                )
            else:
                return False
        
        csrf = extract_csrf(response.text)
        if csrf:
            self.csrf_token = csrf
            self.session.headers.update({
                "X-CSRF-Token": csrf,
                "X-CSRF-TOKEN": csrf
            })
            print(f"[✓] CSRF: {csrf[:20]}...")
            return True
        
        print_color("[✗] No CSRF found!", Colors.RED)
        return False
    
    def claim(self) -> Dict:
        print("\n" + "="*50)
        print(f"[*] Claim #{self.claim_count + 1} at {time.strftime('%H:%M:%S')}")
        
        self.session.cookies.set("_data_cpc", "1174-1-" + str(int(time.time())))
        
        if not self.get_fresh_csrf():
            return {"success": False, "error": "No CSRF"}
        
        captcha_token = solve_captcha(self.session, self.csrf_token, "/faucet")
        if not captcha_token:
            return {"success": False, "error": "CAPTCHA failed"}
        
        claim_data = {
            "dest": "account",
            "wc_id": "0",
            "captcha_token": captcha_token,
            "fp": self.device_fp,
            "_csrf_token": self.csrf_token
        }
        
        response = self.session.post(
            f"{CONFIG['base_url']}/faucet/claim",
            data=claim_data,
            headers=self.get_headers("/faucet", {
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "Accept": "application/json, text/javascript, */*; q=0.01",
                "X-Requested-With": "XMLHttpRequest",
            })
        )
        
        if response.status_code == 403:
            print("[!] 403 - Retrying...")
            self.get_fresh_csrf()
            return self.claim()
        
        if response.status_code != 200:
            return {"success": False, "error": f"HTTP {response.status_code}"}
        
        try:
            result = response.json()
        except:
            return {"success": False, "error": f"Invalid JSON"}
        
        if result.get("success"):
            amount = float(result.get("amount", 0))
            balance = float(result.get("balance_after", 0))
            
            self.claim_count += 1
            self.total_earned += amount
            self.balance = balance
            
            elapsed = time.time() - self.start_time
            hours = elapsed // 3600
            mins = (elapsed % 3600) // 60
            
            print_color(f"\n✅ CLAIM #{self.claim_count}: +{amount} {result.get('symbol', 'COINS')}", Colors.GREEN)
            print_color(f"   Balance: {balance} | Total Earned: {self.total_earned:.2f} COINS", Colors.CYAN)
            print_color(f"   Runtime: {int(hours)}h {int(mins)}m", Colors.CYAN)
            
            return result
        else:
            return {"success": False, "error": result.get('message', 'Unknown error')}
    
    def wait_with_timer(self, seconds: int):
        while seconds > 0:
            mins = seconds // 60
            secs = seconds % 60
            timer_str = f"⏳ Next claim in: {mins:02d}:{secs:02d} | Claims: {self.claim_count} | Earned: {self.total_earned:.2f} COINS"
            print(f"\r{Colors.YELLOW}{timer_str}{Colors.RESET}", end="")
            sys.stdout.flush()
            time.sleep(1)
            seconds -= 1
        
        clear_line()
        print(f"{Colors.GREEN}✅ Ready for next claim!{Colors.RESET}")
    
    def run_forever(self):
        print_color("\n" + "="*50, Colors.BOLD)
        print_color("🔄 INFINITE CLAIMING - PRESS CTRL+C TO STOP", Colors.MAGENTA)
        print_color("="*50, Colors.BOLD)
        print_color(f"   Email: {CONFIG['email']}", Colors.CYAN)
        print_color(f"   Device FP: {self.device_fp[:20]}...", Colors.CYAN)
        print_color("="*50, Colors.BOLD)
        
        while True:
            try:
                result = self.claim()
                
                if result.get("success"):
                    cooldown = result.get("next_claim_in", 300)
                    if cooldown > 0:
                        self.wait_with_timer(cooldown)
                else:
                    error = result.get('error', 'Unknown error')
                    print_color(f"\n❌ Claim failed: {error}", Colors.RED)
                    print_color("[*] Waiting 30 seconds before retry...", Colors.YELLOW)
                    time.sleep(30)
                    
            except KeyboardInterrupt:
                print_color("\n\n🛑 Stopped by user", Colors.RED)
                print_color(f"\n📊 FINAL STATS:", Colors.CYAN)
                print_color(f"   Total Claims: {self.claim_count}", Colors.CYAN)
                print_color(f"   Total Earned: {self.total_earned:.2f} COINS", Colors.CYAN)
                print_color(f"   Final Balance: {self.balance:.2f} COINS", Colors.CYAN)
                break
            except Exception as e:
                print_color(f"\n❌ Error: {str(e)}", Colors.RED)
                time.sleep(30)

# ============================================================
# MAIN
# ============================================================

def main():
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║     🪙  ARUBLE.NET - WORKING BOT  🪙                   ║
    ║     ICON ORDER FIXED - ALL CAPTCHA TYPES              ║
    ║     ⏱️  LIVE TIMER - UPDATES EVERY SECOND              ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    bot = ArubleBot()
    
    if not bot.login():
        print_color("[✗] Login failed. Exiting.", Colors.RED)
        return
    
    bot.run_forever()

if __name__ == "__main__":
    main()
