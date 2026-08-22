#!/usr/bin/env python3
"""
Proper Decoder for Roller_bot_enc.py
This will actually decode ALL hex strings
"""

import re
import os
import sys
import json

def decode_hex_string(hex_str):
    """Decode a hex string to UTF-8 text"""
    try:
        hex_str = re.sub(r'[\s\n\r\t]', '', hex_str)
        if not hex_str:
            return None
        return bytes.fromhex(hex_str).decode('utf-8')
    except Exception as e:
        return None

def decode_all_hex_in_file(filename):
    """Decode all hex strings in the file"""
    
    print("=" * 70)
    print("PROPER HEX DECODER FOR ROLLER_BOT_ENC.PY")
    print("=" * 70)
    print()
    
    # Read the file
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print(f"[+] Read {len(content)} characters from {filename}")
    print()
    
    # Step 1: Decode the initial exec() content (the banner)
    print("1. DECODING BANNER (exec() content)")
    print("-" * 50)
    
    exec_pattern = r"exec\('bytes\.fromhex\('([^']+)'\)\.decode\('utf-8'\)'\)"
    match = re.search(exec_pattern, content)
    
    if match:
        hex_string = match.group(1)
        print(f"[+] Found banner hex of length {len(hex_string)}")
        try:
            banner = bytes.fromhex(hex_string).decode('utf-8')
            print("[+] Banner decoded successfully!")
            print("\n" + banner)
            print()
        except Exception as e:
            print(f"[-] Error: {e}")
    else:
        print("[-] No exec() banner found (may already be decoded)")
    print()
    
    # Step 2: Find ALL hex strings in the script
    print("2. FINDING ALL HEX STRINGS")
    print("-" * 50)
    
    # Pattern for bytes.fromhex('...').decode('utf-8')
    pattern = r"bytes\.fromhex\('([^']+)'\)\.decode\('utf-8'\)"
    hex_matches = re.findall(pattern, content)
    
    print(f"[+] Found {len(hex_matches)} hex-encoded strings")
    print()
    
    if len(hex_matches) == 0:
        print("[-] No hex strings found! The file might already be fully decoded.")
        print("    Creating a readable version anyway...")
        print()
        
        # Try to decode the exec banner separately
        exec_pattern2 = r"exec\('([^']+)'\)"
        match2 = re.search(exec_pattern2, content)
        if match2:
            exec_content = match2.group(1)
            if 'bytes.fromhex' in exec_content:
                hex_in_exec = re.search(r"bytes\.fromhex\('([^']+)'\)", exec_content)
                if hex_in_exec:
                    try:
                        decoded = bytes.fromhex(hex_in_exec.group(1)).decode('utf-8')
                        print("Found banner in exec:")
                        print(decoded)
                    except:
                        pass
        return
    
    # Step 3: Decode all hex strings
    print("3. DECODING HEX STRINGS")
    print("-" * 50)
    
    decoded_values = []
    for i, hex_str in enumerate(hex_matches):
        decoded = decode_hex_string(hex_str)
        if decoded:
            decoded_values.append({
                'index': i + 1,
                'hex': hex_str[:30] + '...' if len(hex_str) > 30 else hex_str,
                'decoded': decoded[:100] + '...' if len(decoded) > 100 else decoded,
                'full_decoded': decoded,
                'length': len(hex_str)
            })
    
    print(f"[+] Successfully decoded {len(decoded_values)} strings")
    print()
    
    # Step 4: Show important decoded values
    print("4. IMPORTANT DECODED VALUES")
    print("-" * 50)
    
    # Decode variables
    var_pattern = r"([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*bytes\.fromhex\('([^']+)'\)\.decode\('utf-8'\)"
    var_matches = re.findall(var_pattern, content)
    
    important_vars = {}
    for var_name, hex_str in var_matches:
        decoded = decode_hex_string(hex_str)
        if decoded:
            important_vars[var_name] = decoded
            print(f"[{var_name}] = {decoded}")
    
    print()
    
    # Step 5: Decode X4 dictionary
    print("5. GAME IDs (X4 Dictionary)")
    print("-" * 50)
    
    x4_pattern = r"X4\s*=\s*\{([^}]+)\}"
    x4_match = re.search(x4_pattern, content, re.DOTALL)
    
    if x4_match:
        x4_content = x4_match.group(1)
        pair_pattern = r"bytes\.fromhex\('([^']+)'\)\.decode\('utf-8'\):\s*bytes\.fromhex\('([^']+)'\)\.decode\('utf-8'\)"
        pairs = re.findall(pair_pattern, x4_content)
        
        for key_hex, value_hex in pairs:
            key = decode_hex_string(key_hex)
            value = decode_hex_string(value_hex)
            if key and value:
                print(f"  {key}: {value}")
    
    print()
    
    # Step 6: Generate fully decoded script
    print("6. GENERATING FULLY DECODED SCRIPT")
    print("-" * 50)
    
    fully_decoded = content
    
    # Replace all hex strings with their decoded values
    # Process in reverse order to avoid issues
    for hex_str in sorted(set(hex_matches), key=len, reverse=True):
        decoded = decode_hex_string(hex_str)
        if decoded:
            # Escape special characters for Python string
            decoded_escaped = decoded.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n")
            # Replace the full expression
            full_expr = f"bytes.fromhex('{hex_str}').decode('utf-8')"
            fully_decoded = fully_decoded.replace(full_expr, f"'{decoded_escaped}'")
    
    # Save fully decoded script
    with open('FULLY_DECODED_SCRIPT.py', 'w', encoding='utf-8') as f:
        f.write(fully_decoded)
    print("[+] Saved fully decoded script to 'FULLY_DECODED_SCRIPT.py'")
    print()
    
    # Step 7: Create a clean readable version
    print("7. CREATING CLEAN READABLE VERSION")
    print("-" * 50)
    
    clean_content = fully_decoded
    
    # Replace variable names with readable ones (carefully)
    replacements = {
        "B11770084481041": "CONFIG_FILE",
        "bbbbbbbbbbb": "WS_URL_CMD",
        "twXyyhgTcWwqscVvtagZJPMQwIZdQeJBdTOzXphrhOTTKosEQIVvnyCdChVakjkbIRajbcDXQpqNeLT12": "WS_URL_NWS",
        "P24040429871696": "MIN_SCORE",
        "p64153755936915": "MAX_SCORE",
        "llI": "DEFAULT_GAME"
    }
    
    # Only replace if the variable is defined and not part of a larger string
    for old_name, new_name in replacements.items():
        clean_content = clean_content.replace(f" = {old_name}", f" = {new_name}")
        clean_content = clean_content.replace(f"({old_name}", f"({new_name}")
        clean_content = clean_content.replace(f" {old_name}", f" {new_name}")
    
    # Also replace the banner exec with the decoded banner
    if match:
        clean_content = clean_content.replace(
            f"exec('bytes.fromhex('{match.group(1)}').decode('utf-8)')",
            f"# Banner from exec()\nprint('''{banner}''')"
        )
    
    with open('ROLLER_BOT_READABLE.py', 'w', encoding='utf-8') as f:
        f.write(clean_content)
    print("[+] Saved readable version to 'ROLLER_BOT_READABLE.py'")
    print()
    
    # Step 8: Extract and show all decoded strings
    print("8. ALL DECODED STRINGS")
    print("-" * 50)
    
    with open('decoded_strings.txt', 'w', encoding='utf-8') as f:
        f.write("DECODED STRINGS FROM ROLLER_BOT_ENC.PY\n")
        f.write("=" * 70 + "\n\n")
        
        for item in decoded_values:
            f.write(f"[{item['index']}] Hex length: {item['length']}\n")
            f.write(f"    Decoded: {item['full_decoded']}\n")
            f.write("-" * 50 + "\n")
    
    print("[+] Saved all decoded strings to 'decoded_strings.txt'")
    print()
    
    # Step 9: Summary
    print("=" * 70)
    print("DECODING COMPLETE!")
    print("=" * 70)
    print()
    print("Files Created:")
    print("  1. FULLY_DECODED_SCRIPT.py   - All hex strings decoded")
    print("  2. ROLLER_BOT_READABLE.py    - Clean version with readable names")
    print("  3. decoded_strings.txt       - List of all decoded strings")
    print()
    print("Key Information:")
    print("-" * 50)
    if important_vars:
        for var, value in important_vars.items():
            print(f"{var}: {value}")
    
    # Try to extract game IDs from X4
    if x4_match:
        print("\nGames available:")
        for key_hex, value_hex in pairs:
            key = decode_hex_string(key_hex)
            value = decode_hex_string(value_hex)
            if key and value:
                print(f"  - {key}: {value}")
    
    print()
    print(f"Total hex strings decoded: {len(decoded_values)}")
    print()

if __name__ == "__main__":
    filename = "Roller_bot_enc.py"
    if len(sys.argv) > 1:
        filename = sys.argv[1]
    
    if not os.path.exists(filename):
        print(f"[-] Error: {filename} not found!")
        print(f"    Current directory: {os.getcwd()}")
        print(f"    Files: {os.listdir('.')}")
        sys.exit(1)
    
    decode_all_hex_in_file(filename)
