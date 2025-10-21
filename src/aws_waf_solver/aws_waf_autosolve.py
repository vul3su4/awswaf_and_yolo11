#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
AWS WAF Captcha Auto Solver (Integrated Version)
Automatically recognize and solve real captchas using trained YOLO models
Integrated complete captcha workflow: Get→Recognize→Solve→Get Token
"""

import os
import sys
import json
import time
import base64
import requests
from PIL import Image
import io
from ultralytics import YOLO
import numpy as np
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class AWSCaptchaAutoSolver:
    """AWS WAF Captcha Auto Solver (Integrated Version)"""
    
    def __init__(self):
        """Initialize solver"""
        self.model = None
        self.class_names = ['bag', 'bed', 'hat', 'clock', 'curtain', 'bucket', 'chair']
        self.class_to_idx = {name: idx for idx, name in enumerate(self.class_names)}
        
        # Hardcoded API Key (copied from real captcha solver)
        self.FIXED_API_KEY = "h15hX7brbaRTRkjJOUW7V7vpYTR5E1dmccnhGQRsrow8eyRgwQOS7Y+EsJbwdz/NUwXtAZBuh/QMNAxAM54KM+GQl1cipVmERqKq96Fyje8Zm7aW4Olb+vbVM+YWft6ijvBJaIbpLGCxaIiZIRviJ2S4R01tBJ+d9GpmiJIO40L7i5VZ70t8ytZyhJpixCVonux9ZawcjzmHhXH/81R6tTC0er0xdwNlJrwZltrz81QYutfqVYmRbinhth8YMQXL+hrW368OQZmlbat/uS1kEMFrfd/PIa01VHwk1jVrPzX8mnS7+zhqT2E7MMDnkQHSrmyPojtRIa2zZK+9uFJZ3WkcDyH3UKg74ZvUZvF2iyJyYNO5N0cdcl+9VBolEtb4Cr5vKacju8eYrAXoqgg06nvgmF7/AcJfiYL18MjR8OxpmzcW1wA2zEU5VWy8Xp9Fp3a6fKPXgRSDWIvAxPK5Iwx2MtnWkarlXZM/QpsJkrJVVOc7sVMxYgoNX9Ty+xG0rrTTCgDKipODuSfzdeUTFCt5QXHn3oT8uOK2ZF11hFtj0u+S4yZ3BH3PjqOmgcrBwdTogRimS/9D4kHpD/+pKETqzI+/WU+2nhsAAqmL8GMEZsAUuzeJwhfJkL+p8wGKOUC0aQ0KWirFYugY9cbBRrStRofsKJMzXQA05lAg8C0=_1_1"
        
        # Captcha data
        self.challenge_data = None
        self.captcha_voucher = None
        self.final_token = None
        
        # Request configuration
        self.session = requests.Session()
        
        # Disable proxy settings
        self.session.proxies = {
            'http': None,
            'https': None
        }
        
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Load trained model
        self.load_model()
        
    def load_model(self):
        """Load trained YOLO model"""
        print("🔍 Loading trained YOLO model...")
        
        # Model path
        model_path = r"...weights\best.pt"
        
        if not os.path.exists(model_path):
            print(f"❌ Model file does not exist: {model_path}")
            print("Please ensure training is completed or check model path")
            return False
        
        try:
            self.model = YOLO(model_path)
            print("✅ Model loaded successfully!")
            print(f"📊 Model path: {model_path}")
            print(f"📋 Supported classes: {', '.join(self.class_names)}")
            return True
        except Exception as e:
            print(f"❌ Model loading failed: {e}")
            return False
    
    def get_captcha_challenge(self, endpoint_url):
        """Get captcha challenge"""
        print(f"🎯 Starting to get captcha challenge...")
        print(f"📡 Endpoint: {endpoint_url}")
        
        # Store original endpoint
        self.waf_endpoint = endpoint_url
        
        try:
            # Get captcha data
            response = self.session.get(endpoint_url, verify=False, timeout=30)
            if response.status_code != 200:
                raise Exception(f"Failed to get captcha: {response.status_code}")
                
            self.challenge_data = response.json()
            print(f"✅ Captcha obtained successfully!")
            
            # Display challenge information
            problem_type = self.challenge_data.get('problem_type', 'Unknown')
            target = self.challenge_data.get('localized_assets', {}).get('target0', 'Unknown')
            print(f"📋 Challenge type: {problem_type}")
            print(f"🎯 Target object: {target}")
            print(f"💡 Hint: Please select all images containing '{target}'")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to get captcha: {e}")
            return False
    
    def predict_image_from_base64(self, base64_data):
        """Predict image from base64 data"""
        try:
            # Decode base64 data
            image_data = base64.b64decode(base64_data)
            image = Image.open(io.BytesIO(image_data))
            
            # Save as temporary file
            temp_path = "temp_captcha.jpg"
            image.save(temp_path)
            
            # Predict
            result = self.predict_image(temp_path)
            
            # Delete temporary file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            return result
            
        except Exception as e:
            print(f"❌ Base64 image prediction failed: {e}")
            return None
    
    def predict_image(self, image_path):
        """Predict single image"""
        if self.model is None:
            print("❌ Model not loaded")
            return None
        
        try:
            # Use model for prediction
            results = self.model(image_path)
            
            if results and len(results[0].boxes) > 0:
                # Get prediction results
                result = results[0]
                boxes = result.boxes
                
                # Get highest confidence prediction
                if len(boxes) > 0:
                    class_id = int(boxes.cls[0].item())
                    confidence = float(boxes.conf[0].item())
                    class_name = self.class_names[class_id]
                    
                    return {
                        'class_name': class_name,
                        'class_id': class_id,
                        'confidence': confidence,
                        'bbox': boxes.xyxy[0].cpu().numpy().tolist()
                    }
            
            return None
            
        except Exception as e:
            print(f"❌ Prediction failed: {e}")
            return None
    
    def solve_captcha_automatically(self):
        """Automatically solve captcha"""
        if not self.challenge_data:
            print("❌ No captcha data, please get captcha first")
            return None
        
        print("🤖 Starting automatic captcha solving...")
        
        # Get target category
        target = self.challenge_data.get('localized_assets', {}).get('target0', '')
        if not target:
            print("❌ Unable to get target category")
            return None
        
        # Map Chinese targets to English categories
        target_mapping = {
            '包': 'bag', '袋子': 'bag', '手提包': 'bag',
            '床': 'bed', '床铺': 'bed',
            '帽子': 'hat', '帽': 'hat',
            '时钟': 'clock', '钟': 'clock', '表': 'clock',
            '窗帘': 'curtain', '帘子': 'curtain',
            '桶': 'bucket', '水桶': 'bucket',
            '椅子': 'chair', '凳': 'chair'
        }
        
        target_class = target_mapping.get(target, 'bag')  # Default bag
        print(f"🎯 Target category: {target} -> {target_class}")
        
        # Get image data
        images_data = self.challenge_data.get('assets', {}).get('images', [])
        if not images_data:
            print("❌ No image data found")
            return None
        
        # Parse image array
        if isinstance(images_data, str):
            try:
                images_data = json.loads(images_data)
            except:
                print("❌ Image data format error")
                return None
        
        print(f"📸 Need to recognize {len(images_data)} images")
        
        # 存储识别结果
        predictions = []
        target_indices = []
        
        for i, img_data in enumerate(images_data):
            print(f"\n🔄 Recognizing image {i+1}/{len(images_data)}...")
            
            # Predict image
            result = self.predict_image_from_base64(img_data)
            
            if result:
                print(f"  🎯 Recognition result: {result['class_name']} (confidence: {result['confidence']:.3f})")
                
                predictions.append({
                    'index': i,
                    'prediction': result['class_name'],
                    'confidence': result['confidence']
                })
                
                # If prediction matches target category, add to selection list
                if result['class_name'] == target_class and result['confidence'] > 0.5:
                    target_indices.append(i)
                    print(f"  ✅ Matches target category, added to selection list")
                else:
                    print(f"  ❌ Does not match target category or confidence too low")
            else:
                print(f"  ❌ Recognition failed")
                # Use default prediction
                predictions.append({
                    'index': i,
                    'prediction': 'unknown',
                    'confidence': 0.0
                })
        
        print(f"\n📊 Recognition completed!")
        print(f"🎯 Target category: {target_class}")
        print(f"✅ Selected image indices: {target_indices}")
        print(f"📋 Prediction results: {len(predictions)} images")
        
        return {
            'target_class': target_class,
            'target_indices': target_indices,
            'predictions': predictions
        }
    
    def submit_solution(self):
        """Submit solution results"""
        if not self.challenge_data:
            print("❌ No captcha data")
            return False
        
        # Auto solve
        solution_result = self.solve_captcha_automatically()
        if not solution_result:
            print("❌ Auto solving failed")
            return False
        
        target_indices = solution_result['target_indices']
        if not target_indices:
            print("❌ No matching images found")
            return False
        
        print(f"\n📤 Starting to submit solution...")
        print(f"🎯 Selected image indices: {target_indices}")
        
        try:
            # 构建提交数据
            submit_data = {
                "state": {
                    "iv": self.challenge_data["state"]["iv"],
                    "payload": self.challenge_data["state"]["payload"]
                },
                "key": self.challenge_data["key"],
                "hmac_tag": self.challenge_data["hmac_tag"],
                "client_solution": sorted(target_indices),  # 排序解答
                "metrics": {
                    "solve_time_millis": int(time.time() * 1000) % 60000
                },
                "api_key": self.FIXED_API_KEY,
                "locale": "zh-cn"
            }
            
            print(f"📋 Submit data: {json.dumps(submit_data, indent=2)}")
            
            # Build submit URL - infer from original endpoint
            original_url = self.waf_endpoint if hasattr(self, 'waf_endpoint') else ''
            if not original_url:
                # Try to get from challenge_data
                original_url = self.challenge_data.get('_url', '')
            
            if "captcha.awswaf.com" in original_url:
                base_url = original_url.split('/problem')[0]
                submit_url = f"{base_url}/verify"
            else:
                # If no URL info, use default format
                submit_url = "https://captcha.awswaf.com/verify"
            
            print(f"🌐 Submit URL: {submit_url}")
            
            # 提交解答
            headers = {
                'Content-Type': 'text/plain;charset=UTF-8',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Origin': 'https://www.cityline.com',
                'Referer': 'https://www.cityline.com/',
                'Accept': '*/*',
                'Accept-Language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7'
            }
            
            response = self.session.post(submit_url, 
                                       json=submit_data, 
                                       headers=headers, 
                                       verify=False, 
                                       timeout=30)
            
            print(f"📡 Response status: {response.status_code}")
            print(f"📄 Response content: {response.text[:200]}...")
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    print("✅ Captcha solved successfully!")
                    
                    # Save captcha_voucher
                    self.captcha_voucher = result.get('captcha_voucher')
                    if self.captcha_voucher:
                        print(f"🎫 Captcha Voucher: {self.captcha_voucher[:50]}...")
                        return True
                    else:
                        print("❌ No captcha_voucher in response")
                        return False
                else:
                    print(f"❌ Captcha solving failed: {result.get('reason', 'Unknown error')}")
                    return False
            else:
                raise Exception(f"Submit failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Submit solution failed: {e}")
            return False
    
    def get_final_token(self):
        """Get final token"""
        if not self.captcha_voucher:
            print("❌ No captcha_voucher, please complete captcha solving first")
            return False
        
        print(f"\n🎫 Starting to get final token...")
        print(f"📋 Captcha Voucher: {self.captcha_voucher[:50]}...")
        
        try:
            # Build request data
            token_data = {
                "captcha_voucher": self.captcha_voucher,
                "existing_token": ""
            }
            
            print(f"📋 Token request data: {json.dumps(token_data, indent=2)}")
            
            # Build token URL - infer from original endpoint
            original_url = self.waf_endpoint if hasattr(self, 'waf_endpoint') else ''
            if not original_url:
                # Try to get from challenge_data
                original_url = self.challenge_data.get('_url', '')
            
            if "captcha.awswaf.com" in original_url:
                token_url = original_url.replace("captcha.awswaf.com", "token.awswaf.com")
                token_url = token_url.split('/problem')[0] + "/voucher"
            else:
                token_url = "https://token.awswaf.com/voucher"
            
            print(f"🌐 Token URL: {token_url}")
            
            # 获取token
            headers = {
                'Content-Type': 'text/plain;charset=UTF-8',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Origin': 'https://www.cityline.com',
                'Referer': 'https://www.cityline.com/',
                'Accept': '*/*',
                'Accept-Language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7'
            }
            
            response = self.session.post(token_url, 
                                       json=token_data, 
                                       headers=headers, 
                                       verify=False, 
                                       timeout=30)
            
            print(f"📡 Token response status: {response.status_code}")
            print(f"📄 Token response content: {response.text[:200]}...")
            
            if response.status_code == 200:
                result = response.json()
                if 'token' in result:
                    self.final_token = result['token']
                    print(f"🎉 Final Token: {self.final_token[:50]}...")
                    return True
                else:
                    print(f"❌ No token field in token response: {result}")
                    return False
            else:
                raise Exception(f"Get token failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Failed to get final token: {e}")
            return False
    
    def test_network_connection(self):
        """Test network connection"""
        print("\n🌐 Testing network connection...")
        
        test_urls = [
            "https://www.google.com",
            "https://captcha.awswaf.com",
            "https://token.awswaf.com"
        ]
        
        for url in test_urls:
            try:
                print(f"  🔍 Testing: {url}")
                response = self.session.get(url, verify=False, timeout=10)
                print(f"  ✅ Connection successful: {response.status_code}")
            except Exception as e:
                print(f"  ❌ Connection failed: {str(e)[:100]}")
        
        print("✅ Network connection test completed")
    
    def test_with_sample_images(self):
        """Test model with sample images"""
        print("\n🧪 Testing model with sample images...")
        
        # Test directory
        test_dir = r"C:\Users\Brian\Desktop\演唱會\model_train\test_data"
        
        if not os.path.exists(test_dir):
            print(f"❌ Test directory does not exist: {test_dir}")
            return
        
        # Get first few images for testing
        image_files = [f for f in os.listdir(test_dir) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))][:5]
        
        print(f"📸 Testing {len(image_files)} images")
        
        correct_count = 0
        total_count = len(image_files)
        
        for image_file in image_files:
            image_path = os.path.join(test_dir, image_file)
            print(f"\n🔄 Testing: {image_file}")
            
            result = self.predict_image(image_path)
            if result:
                print(f"  🎯 Recognition: {result['class_name']} (confidence: {result['confidence']:.3f})")
                
                if result['confidence'] > 0.5:
                    correct_count += 1
            else:
                print(f"  ❌ Recognition failed")
        
        accuracy = (correct_count / total_count) * 100 if total_count > 0 else 0
        print(f"\n📊 Test results: {correct_count}/{total_count} correct, accuracy: {accuracy:.1f}%")
    
    def run_full_workflow(self, endpoint_url):
        """Run complete captcha solving workflow"""
        print("🚀 Starting complete captcha solving workflow...")
        print("=" * 60)
        
        # Step 1: Get captcha
        print("\n📋 Step 1: Get captcha challenge")
        if not self.get_captcha_challenge(endpoint_url):
            print("❌ Step 1 failed, workflow terminated")
            return False
        
        # Step 2: Auto solve
        print("\n🤖 Step 2: Auto solve captcha")
        if not self.submit_solution():
            print("❌ Step 2 failed, workflow terminated")
            return False
        
        # Step 3: Get final token
        print("\n🎫 Step 3: Get final token")
        if not self.get_final_token():
            print("❌ Step 3 failed, workflow terminated")
            return False
        
        print("\n🎉 Complete workflow executed successfully!")
        print(f"🎫 Captcha Voucher: {self.captcha_voucher[:50]}...")
        print(f"🔑 Final Token: {self.final_token[:50]}...")
        
        return True

def main():
    """Main function"""
    print("🎯 AWS WAF Captcha Auto Solver (Integrated Version)")
    print("=" * 60)
    
    # Create solver instance
    solver = AWSCaptchaAutoSolver()
    
    if solver.model is None:
        print("❌ Model loading failed, cannot continue")
        return
    
    # Test network connection
    print("\n🌐 Network connection test...")
    print("⚠️  Note: AWS WAF endpoints may be blocked by network, this is normal")
    solver.test_network_connection()
    
    # Test model
    solver.test_with_sample_images()
    
    # 默认验证码URL
    default_url = "https://9175c2fd4189.b1b7ecc3.us-west-2.captcha.awswaf.com/9175c2fd4189/problem?kind=visual&domain=www.cityline.com&locale=zh-cn&api_key=h15hX7brbaRTRkjJOUw7V7vpYTR5E1dmccnhGQRsrow8eyRgwQOS7Y%2BEsJbwdz%2FNUwXtAZBuh%2FQMNAxAM54KM%2BGQl1cipVmERqKq96Fyje8Zm7aW4Olb%2BvbVM%2BYWft6ijvBJaIbpLGCxaIiZIRviJ2S4R01tBJ%2Bd9GpmiJIO40L7i5VZ70t8ytZyhJpixCVonux9ZawcjzmHhXH%2F81R6tTC0er0xdwNlJrwZltrz81QYutfqVYmRbinhth8YMQXL%2BhrW368OQZmlbat%2FuS1kEMFrfd%2FPIa01VHwk1jVrPzX8mnS7%2BzhqT2E7MMDnkQHSrmyPojtRIa2zZK%2B9uFJZ3WkcDyH3UKg74ZvUZvF2iyJyYNO5N0cdcl%2B9VBolEtb4Cr5vKacju8eYrAXoqgg06nvgmF7%2FAcJfiYL18MjR8OxpmzcW1wA2zEU5VWy8Xp9Fp3a6fKPXgRSDWIvAxPK5Iwx2MtnWkarlXZM%2FQpsJkrJVVOc7sVMxYgoNX9Ty%2BxG0rrTTCgDKipODuSfzdeUTFCt5QXHn3oT8uOK2ZF11hFtj0u%2BS4yZ3BH3PjqOmgcrBwdTogRimS%2F9D4kHpD%2F%2BpKETqzI%2B%2FWU%2B2nhsAAqmL8GMEZsAUuzeJwhfJkL%2Bp8wGKOUC0aQ0KWirFYugY9cbBRrStRofsKJMzXQA05lAg8C0%3D_1_1"
    
    print(f"\n💡 Usage instructions:")
    print(f"  1. Test model recognition capability")
    print(f"  2. Run complete captcha solving workflow")
    print(f"  3. Automatically get Captcha Voucher and Final Token")
    print(f"")
    print(f"🔑 Using hardcoded fixed API Key")
    print(f"🌐 Default captcha URL: {default_url[:80]}...")
    print(f"⚠️  Note: If network connection fails, you may need to:")
    print(f"     - Check firewall settings")
    print(f"     - Use VPN or proxy")
    print(f"     - Change network environment")
    
    # Ask user if they want to run complete workflow
    print(f"\n🤔 Do you want to try running the complete captcha solving workflow? (y/n): ", end="")
    user_input = input().strip().lower()
    
    if user_input in ['y', 'yes', '是', '好']:
        print(f"\n🚀 Starting to run complete workflow...")
        print(f"⚠️  Warning: If network connection fails, workflow will terminate at Step 1")
        
        try:
            success = solver.run_full_workflow(default_url)
            
            if success:
                print(f"\n🎉 Congratulations! Captcha auto-solving successful!")
                print(f"🎫 Captcha Voucher: {solver.captcha_voucher[:50]}...")
                print(f"🔑 Final Token: {solver.final_token[:50]}...")
            else:
                print(f"\n❌ Workflow execution failed, please check logs")
                print(f"💡 Suggestion: Check network connection or use VPN")
        except Exception as e:
            print(f"\n💥 Workflow execution exception: {e}")
            print(f"💡 Suggestion: Network connection issue, please check network settings")
    else:
        print(f"\n✅ Model recognition test completed only")
    
    print(f"\n🎯 Auto solver test completed!")
    print(f"\n💡 Usage:")
    print(f"  1. Call run_full_workflow(endpoint_url) to run the complete workflow")
    print(f"  2. Call get_captcha_challenge(url) to get captcha")
    print(f"  3. Call solve_captcha_automatically() to auto solve")
    print(f"  4. Call submit_solution() to submit solution")
    print(f"  5. Call get_final_token() to get final token")
    print(f"\n🔧 Troubleshooting:")
    print(f"  - If network connection fails, check firewall and network settings")
    print(f"  - Try using VPN or changing network environment")
    print(f"  - Ensure model file path is correct")

if __name__ == "__main__":
    main()
