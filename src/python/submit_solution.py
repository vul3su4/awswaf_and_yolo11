#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AWS WAF Solution Submitter
Build payload and submit solution to get token
"""

import json
import requests
from urllib3.exceptions import InsecureRequestWarning
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(InsecureRequestWarning)

def load_solution():
    """Load saved solution"""
    try:
        with open('aws_waf_solution.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ aws_waf_solution.json file not found")
        print("Please run solve_challenge.py first to solve the challenge")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing failed: {e}")
        return None

def load_inputs():
    """Load saved inputs"""
    try:
        with open('aws_waf_inputs.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ aws_waf_inputs.json file not found")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing failed: {e}")
        return None

def build_payload(challenge_input, hmac, solution):
    """Build submission payload"""
    payload = {
        "input": challenge_input,
        "hmac": hmac,
        "nonce": solution
    }
    return payload

def submit_solution():
    """Submit solution to AWS WAF"""
    print("🚀 Starting to submit AWS WAF solution...")
    
    # Load solution
    solution_data = load_solution()
    if not solution_data:
        return None
    
    # Load inputs
    inputs_data = load_inputs()
    if not inputs_data:
        return None
    
    print("📖 Solution and inputs data loaded")
    
    # Extract data
    challenge = inputs_data['challenge']
    solution = solution_data['solution']
    challenge_type = inputs_data['challenge_type']
    
    print(f"🔍 Challenge type: {challenge_type}")
    print(f"🔑 Solution: {solution}")
    print(f"🔍 Difficulty: {inputs_data['difficulty']}")
    
    # Build payload
    payload = build_payload(
        challenge['input'],
        challenge['hmac'],
        solution
    )
    
    print(f"\n📦 Built payload:")
    print(json.dumps(payload, indent=2))
    
    # Build submit URL (based on previous successful experience)
    # From simple_get_inputs.py output we know domain is 9175c2fd4189.edge.captcha-sdk.awswaf.com
    # So waf_id is 9175c2fd4189
    waf_id = "9175c2fd4189"  # Hardcoded, based on our previous successful experience
    
    # Use correct token domain format
    token_domain = f"{waf_id}.b1b7ecc3.us-west-2.token.awswaf.com"
    
    print(f"🔍 Using WAF ID: {waf_id}")
    print(f"🔍 Token domain: {token_domain}")
    
    # Try different submit endpoints
    submit_urls = [
        f"https://{token_domain}/{waf_id}/verify",
        f"https://{token_domain}/verify",
        f"https://{token_domain}/{waf_id}/submit",
        f"https://{token_domain}/submit",
        f"https://{token_domain}/{waf_id}/challenge",
        f"https://{token_domain}/challenge"
    ]
    
    # Set request headers (based on your packet capture information)
    headers = {
        'sec-ch-ua-platform': '"Windows"',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
        'sec-ch-ua': '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
        'sec-ch-ua-mobile': '?0',
        'accept': 'application/json, text/plain, */*',
        'sec-fetch-site': 'cross-site',
        'sec-fetch-mode': 'cors',
        'sec-fetch-dest': 'empty',
        'referer': 'https://www.cityline.com/',
        'accept-language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7',
        'content-type': 'application/json',
    }
    
    # Try each submit endpoint
    for i, submit_url in enumerate(submit_urls, 1):
        print(f"\n🔍 Trying submit endpoint #{i}: {submit_url}")
        
        try:
            response = requests.post(
                submit_url,
                json=payload,
                headers=headers,
                verify=False,
                timeout=30
            )
            
            print(f"📊 Response status code: {response.status_code}")
            print(f"📄 Response headers: {dict(response.headers)}")
            print(f"📄 Response content: {response.text[:500]}...")
            
            if response.status_code == 200:
                print(f"✅ Submission successful! Endpoint: {submit_url}")
                
                # Try to parse response
                try:
                    result = response.json()
                    print(f"🎉 Successfully obtained result:")
                    print(json.dumps(result, indent=2, ensure_ascii=False))
                    
                    # Save result
                    with open('aws_waf_result.json', 'w', encoding='utf-8') as f:
                        json.dump(result, f, indent=2, ensure_ascii=False)
                    
                    print("💾 Result saved to aws_waf_result.json")
                    return result
                    
                except json.JSONDecodeError:
                    print("⚠️ Response is not JSON format, but status code is 200")
                    print("May have successfully obtained token")
                    
                    # Save raw response
                    with open('aws_waf_raw_response.txt', 'w', encoding='utf-8') as f:
                        f.write(response.text)
                    
                    print("💾 Raw response saved to aws_waf_raw_response.txt")
                    return response.text
                    
            elif response.status_code == 404:
                print(f"❌ Endpoint does not exist: {submit_url}")
                continue
            elif response.status_code == 400:
                print(f"⚠️ Request format error: {submit_url}")
                print("Payload format may be incorrect")
                continue
            else:
                print(f"⚠️ Endpoint returned status code: {response.status_code}")
                continue
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            continue
    
    print("\n❌ All submit endpoints failed")
    return None

def main():
    """Main function"""
    print("=" * 60)
    print("📤 AWS WAF Solution Submitter")
    print("=" * 60)
    
    result = submit_solution()
    
    if result:
        print("\n✅ Solution submission completed!")
        print("Next step: Use the obtained token to bypass AWS WAF")
    else:
        print("\n❌ Solution submission failed")
        print("Please check error messages and retry")

if __name__ == "__main__":
    main()
