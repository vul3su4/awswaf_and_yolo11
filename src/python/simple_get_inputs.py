#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple test for get_inputs functionality
Directly call AWS WAF inputs API using requests
"""

import json
import requests
from urllib3.exceptions import InsecureRequestWarning
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(InsecureRequestWarning)

def simple_get_inputs():
    """Directly call AWS WAF inputs API"""
    try:
        # Read previously saved endpoint information
        with open('aws_waf_endpoint.json', 'r', encoding='utf-8') as f:
            endpoint_info = json.load(f)
        
        print("📖 Endpoint information read:")
        print(f"   Domain: {endpoint_info['domain']}")
        print(f"   Real endpoint: {endpoint_info['real_endpoint']}")
        
        # Extract base URL from endpoint (remove /jsapi.js part)
        real_endpoint = endpoint_info['real_endpoint']
        if real_endpoint.endswith('/jsapi.js'):
            base_endpoint = real_endpoint.replace('/jsapi.js', '')
        else:
            base_endpoint = real_endpoint
        
        print(f"   Base endpoint: {base_endpoint}")
        
        # Use correct endpoint based on your packet capture information
        # Real domain format: 9175c2fd4189.b1b7ecc3.us-west-2.token.awswaf.com
        # We need to construct correct token domain from existing information
        
        # Extract ID part (9175c2fd4189)
        domain_parts = endpoint_info['domain'].split('.')
        if len(domain_parts) >= 1:
            waf_id = domain_parts[0]  # 9175c2fd4189
            
            # Construct correct token domain based on packet capture information
            # Format: {id}.b1b7ecc3.us-west-2.token.awswaf.com
            token_domain = f"{waf_id}.b1b7ecc3.us-west-2.token.awswaf.com"
            
            print(f"🔍 Constructing token domain based on packet capture: {token_domain}")
            
            # 尝试不同的API URL格式
            api_urls = [
                f"https://{token_domain}/{waf_id}/inputs?client=browser",
                f"https://{token_domain}/inputs?client=browser",
                f"https://{token_domain}/{waf_id}/api/inputs?client=browser",
                f"https://{token_domain}/api/inputs?client=browser",
                # Also try original endpoint
                f"{base_endpoint}/inputs?client=browser",
                f"https://{endpoint_info['domain']}/inputs?client=browser",
            ]
        else:
            print("⚠️ Unable to parse domain, using original endpoint")
            api_urls = [
                f"{base_endpoint}/inputs?client=browser",
                f"https://{endpoint_info['domain']}/inputs?client=browser",
            ]
        
        # Set request headers (based on your packet capture information)
        headers = {
            'sec-ch-ua-platform': '"Windows"',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
            'sec-ch-ua': '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
            'sec-ch-ua-mobile': '?0',
            'accept': '*/*',
            'sec-fetch-site': 'cross-site',
            'sec-fetch-mode': 'no-cors',
            'sec-fetch-dest': 'script',
            'referer': 'https://www.cityline.com/',
            'accept-language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7',
        }
        
        # Try each URL
        for i, inputs_url in enumerate(api_urls, 1):
            print(f"\n🔍 Trying #{i}: {inputs_url}")
            
            try:
                # Try GET method first
                print(f"🚀 Sending GET request...")
                response = requests.get(
                    inputs_url,
                    headers=headers,
                    verify=False,
                    timeout=30
                )
                
                print(f"📊 GET response status code: {response.status_code}")
                
                if response.status_code == 200:
                    break
                elif response.status_code == 405:  # Method Not Allowed
                    print(f"⚠️ GET method not allowed, trying POST method...")
                    response = requests.post(
                        inputs_url,
                        headers=headers,
                        verify=False,
                        timeout=30
                    )
                    print(f"📊 POST response status code: {response.status_code}")
                    if response.status_code == 200:
                        break
                else:
                    print(f"❌ Status code: {response.status_code}, Response: {response.text[:200]}...")
                    
            except Exception as e:
                print(f"❌ Request failed: {e}")
                continue
        else:
            print("❌ All URLs failed")
            return None
        
        print(f"📊 Response status code: {response.status_code}")
        print(f"📄 Response headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            try:
                inputs_data = response.json()
                print(f"\n✅ Successfully obtained inputs:")
                print(json.dumps(inputs_data, indent=2, ensure_ascii=False))
                
                # Save inputs to file
                with open('aws_waf_inputs.json', 'w', encoding='utf-8') as f:
                    json.dump(inputs_data, f, indent=2, ensure_ascii=False)
                print(f"\n💾 Inputs saved to aws_waf_inputs.json")
                
                return inputs_data
                
            except json.JSONDecodeError as e:
                print(f"❌ JSON parsing failed: {e}")
                print(f"📄 Raw response content: {response.text[:500]}...")
                return None
        else:
            print(f"❌ Request failed, status code: {response.status_code}")
            print(f"📄 Response content: {response.text[:500]}...")
            return None
        
    except FileNotFoundError:
        print("❌ aws_waf_endpoint.json file not found")
        print("💡 Please run aws_waf_solver.py first to get endpoint information")
        return None
    except Exception as e:
        print(f"❌ Failed to get inputs: {e}")
        print(f"   Error type: {type(e).__name__}")
        return None

if __name__ == "__main__":
    simple_get_inputs()
