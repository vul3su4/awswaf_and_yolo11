#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AWS WAF Scrypt挑战解决器
使用获取到的inputs解决HashcashScrypt挑战
"""

import json
import base64
import time
from awswaf.verify import compute_scrypt_nonce

def load_inputs():
    """Load saved inputs"""
    try:
        with open('aws_waf_inputs.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ aws_waf_inputs.json file not found")
        print("Please run simple_get_inputs.py first to get inputs")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing failed: {e}")
        return None

def decode_challenge_input(input_b64):
    """解码base64编码的challenge input"""
    try:
        decoded = base64.b64decode(input_b64).decode('utf-8')
        return json.loads(decoded)
    except Exception as e:
        print(f"❌ Failed to decode challenge input: {e}")
        return None

def solve_challenge():
    """Solve AWS WAF challenge"""
    print("🚀 Starting to solve AWS WAF Scrypt challenge...")
    
    # Load inputs
    inputs_data = load_inputs()
    if not inputs_data:
        return None
    
    print("📖 Inputs data loaded")
    
    # Extract challenge information
    challenge = inputs_data.get('challenge', {})
    challenge_type = inputs_data.get('challenge_type')
    difficulty = inputs_data.get('difficulty', 4)
    
    print(f"🔍 Challenge type: {challenge_type}")
    print(f"🔍 Difficulty: {difficulty}")
    print(f"🔍 Region: {challenge.get('region', 'unknown')}")
    
    # Decode challenge input
    input_data = decode_challenge_input(challenge['input'])
    if not input_data:
        return None
    
    print("📋 Challenge details:")
    print(f"   - Version: {input_data.get('version', 'unknown')}")
    print(f"   - UBI ID: {input_data.get('ubid', 'unknown')}")
    print(f"   - Attempt ID: {input_data.get('attempt_id', 'unknown')}")
    print(f"   - Create time: {input_data.get('create_time', 'unknown')}")
    print(f"   - Challenge type: {input_data.get('challenge_type', 'unknown')}")
    
    # Start solving challenge
    print(f"\n⏳ Starting to solve Scrypt challenge (difficulty: {difficulty})...")
    print("This may take some time, please be patient...")
    
    start_time = time.time()
    
    try:
        # 调用scrypt解决函数
        solution = compute_scrypt_nonce(
            challenge['input'],
            challenge['hmac'],
            difficulty
        )
        
        if solution:
            elapsed_time = time.time() - start_time
            print(f"\n🎉 Challenge solved successfully!")
            print(f"⏱️ Time taken: {elapsed_time:.2f} seconds")
            print(f"🔑 Solution: {solution}")
            
            # Save solution
            result = {
                'challenge_type': challenge_type,
                'difficulty': difficulty,
                'solution': solution,
                'elapsed_time': elapsed_time,
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            }
            
            with open('aws_waf_solution.json', 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            
            print("💾 Solution saved to aws_waf_solution.json")
            return solution
        else:
            print("❌ Challenge solving failed")
            return None
            
    except Exception as e:
        print(f"❌ Error occurred while solving challenge: {e}")
        return None

def main():
    """Main function"""
    print("=" * 60)
    print("🔐 AWS WAF Scrypt Challenge Solver")
    print("=" * 60)
    
    solution = solve_challenge()
    
    if solution:
        print("\n✅ Challenge solving completed!")
        print("Next step: Use solution to build payload and submit")
    else:
        print("\n❌ Challenge solving failed")
        print("Please check error messages and retry")

if __name__ == "__main__":
    main()
