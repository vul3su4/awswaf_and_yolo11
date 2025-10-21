#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
AWS WAF 验证码连续性测试脚本
连续测试多次验证码解答，记录每次耗时和成功率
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
import csv
from datetime import datetime

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class ContinuousAWSTester:
    """AWS WAF 连续性测试器"""
    
    def __init__(self):
        """初始化测试器"""
        self.model = None
        self.class_names = ['bag', 'bed', 'hat', 'clock', 'curtain', 'bucket', 'chair']
        self.class_to_idx = {name: idx for idx, name in enumerate(self.class_names)}
        
        # 硬编码的API Key
        self.FIXED_API_KEY = "h15hX7brbaRTRkjJOUW7V7vpYTR5E1dmccnhGQRsrow8eyRgwQOS7Y+EsJbwdz/NUwXtAZBuh/QMNAxAM54KM+GQl1cipVmERqKq96Fyje8Zm7aW4Olb+vbVM+YWft6ijvBJaIbpLGCxaIiZIRviJ2S4R01tBJ+d9GpmiJIO40L7i5VZ70t8ytZyhJpixCVonux9ZawcjzmHhXH/81R6tTC0er0xdwNlJrwZltrz81QYutfqVYmRbinhth8YMQXL+hrW368OQZmlbat/uS1kEMFrfd/PIa01VHwk1jVrPzX8mnS7+zhqT2E7MMDnkQHSrmyPojtRIa2zZK+9uFJZ3WkcDyH3UKg74ZvUZvF2iyJyYNO5N0cdcl+9VBolEtb4Cr5vKacju8eYrAXoqgg06nvgmF7/AcJfiYL18MjR8OxpmzcW1wA2zEU5VWy8Xp9Fp3a6fKPXgRSDWIvAxPK5Iwx2MtnWkarlXZM/QpsJkrJVVOc7sVMxYgoNX9Ty+xG0rrTTCgDKipODuSfzdeUTFCt5QXHn3oT8uOK2ZF11hFtj0u+S4yZ3BH3PjqOmgcrBwdTogRimS/9D4kHpD/+pKETqzI+/WU+2nhsAAqmL8GMEZsAUuzeJwhfJkL+p8wGKOUC0aQ0KWirFYugY9cbBRrStRofsKJMzXQA05lAg8C0=_1_1"
        
        # 验证码数据
        self.challenge_data = None
        self.captcha_voucher = None
        self.final_token = None
        
        # 请求配置
        self.session = requests.Session()
        self.session.proxies = {'http': None, 'https': None}
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # 测试结果存储
        self.test_results = []
        
        # 加载训练好的模型
        self.load_model()
        
    def load_model(self):
        """加载训练好的YOLO模型"""
        print("🔍 Loading trained YOLO model...")
        
        model_path = r"...train\weights\best.pt"
        
        if not os.path.exists(model_path):
            print(f"❌ Model file does not exist: {model_path}")
            return False
        
        try:
            self.model = YOLO(model_path)
            print("✅ Model loaded successfully!")
            return True
        except Exception as e:
            print(f"❌ Model loading failed: {e}")
            return False
    
    def get_captcha_challenge(self, endpoint_url):
        """获取验证码挑战"""
        try:
            response = self.session.get(endpoint_url, verify=False, timeout=30)
            if response.status_code != 200:
                raise Exception(f"获取验证码失败: {response.status_code}")
                
            self.challenge_data = response.json()
            self.waf_endpoint = endpoint_url
            return True
            
        except Exception as e:
            print(f"❌ Failed to get captcha: {e}")
            return False
    
    def predict_image_from_base64(self, base64_data):
        """从base64数据预测图片"""
        try:
            image_data = base64.b64decode(base64_data)
            image = Image.open(io.BytesIO(image_data))
            
            temp_path = "temp_captcha.jpg"
            image.save(temp_path)
            
            result = self.predict_image(temp_path)
            
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            return result
            
        except Exception as e:
            return None
    
    def predict_image(self, image_path):
        """预测单张图片"""
        if self.model is None:
            return None
        
        try:
            results = self.model(image_path)
            
            if results and len(results[0].boxes) > 0:
                result = results[0]
                boxes = result.boxes
                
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
            return None
    
    def solve_captcha_automatically(self):
        """自动解答验证码"""
        if not self.challenge_data:
            return None
        
        # 获取目标类别
        target = self.challenge_data.get('localized_assets', {}).get('target0', '')
        if not target:
            return None
        
        # 映射中文目标到英文类别
        target_mapping = {
            '包': 'bag', '袋子': 'bag', '手提包': 'bag',
            '床': 'bed', '床铺': 'bed',
            '帽子': 'hat', '帽': 'hat',
            '时钟': 'clock', '钟': 'clock', '表': 'clock',
            '窗帘': 'curtain', '帘子': 'curtain',
            '桶': 'bucket', '水桶': 'bucket',
            '椅子': 'chair', '凳': 'chair'
        }
        
        target_class = target_mapping.get(target, 'bag')
        
        # 获取图片数据
        images_data = self.challenge_data.get('assets', {}).get('images', [])
        if not images_data:
            return None
        
        # 解析图片数组
        if isinstance(images_data, str):
            try:
                images_data = json.loads(images_data)
            except:
                return None
        
        # 存储识别结果
        predictions = []
        target_indices = []
        
        for i, img_data in enumerate(images_data):
            # 预测图片
            result = self.predict_image_from_base64(img_data)
            
            if result:
                predictions.append({
                    'index': i,
                    'prediction': result['class_name'],
                    'confidence': result['confidence']
                })
                
                # 如果预测结果匹配目标类别，加入选择列表
                if result['class_name'] == target_class and result['confidence'] > 0.5:
                    target_indices.append(i)
            else:
                predictions.append({
                    'index': i,
                    'prediction': 'unknown',
                    'confidence': 0.0
                })
        
        return {
            'target_class': target_class,
            'target_indices': target_indices,
            'predictions': predictions
        }
    
    def submit_solution(self):
        """提交解答结果"""
        if not self.challenge_data:
            return False
        
        # 自动解答
        solution_result = self.solve_captcha_automatically()
        if not solution_result:
            return False
        
        target_indices = solution_result['target_indices']
        if not target_indices:
            return False
        
        try:
            # 构建提交数据
            submit_data = {
                "state": {
                    "iv": self.challenge_data["state"]["iv"],
                    "payload": self.challenge_data["state"]["payload"]
                },
                "key": self.challenge_data["key"],
                "hmac_tag": self.challenge_data["hmac_tag"],
                "client_solution": sorted(target_indices),
                "metrics": {
                    "solve_time_millis": int(time.time() * 1000) % 60000
                },
                "api_key": self.FIXED_API_KEY,
                "locale": "zh-cn"
            }
            
            # 构建提交URL
            original_url = self.waf_endpoint if hasattr(self, 'waf_endpoint') else ''
            if "captcha.awswaf.com" in original_url:
                base_url = original_url.split('/problem')[0]
                submit_url = f"{base_url}/verify"
            else:
                submit_url = "https://captcha.awswaf.com/verify"
            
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
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    self.captcha_voucher = result.get('captcha_voucher')
                    if self.captcha_voucher:
                        return True
            
            return False
                
        except Exception as e:
            return False
    
    def get_final_token(self):
        """获取最终token"""
        if not self.captcha_voucher:
            return False
        
        try:
            # 构建请求数据
            token_data = {
                "captcha_voucher": self.captcha_voucher,
                "existing_token": ""
            }
            
            # 构建token URL
            original_url = self.waf_endpoint if hasattr(self, 'waf_endpoint') else ''
            if "captcha.awswaf.com" in original_url:
                token_url = original_url.replace("captcha.awswaf.com", "token.awswaf.com")
                token_url = token_url.split('/problem')[0] + "/voucher"
            else:
                token_url = "https://token.awswaf.com/voucher"
            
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
            
            if response.status_code == 200:
                result = response.json()
                if 'token' in result:
                    self.final_token = result['token']
                    return True
            
            return False
                
        except Exception as e:
            return False
    
    def run_single_test(self, test_number, endpoint_url):
        """运行单次测试"""
        print(f"\n🔄 Starting test #{test_number}...")
        
        # 记录开始时间
        start_time = time.time()
        
        # 重置状态
        self.challenge_data = None
        self.captcha_voucher = None
        self.final_token = None
        
        try:
            # 步骤1: 获取验证码
            step1_start = time.time()
            if not self.get_captcha_challenge(endpoint_url):
                return {
                    'test_number': test_number,
                    'status': 'failed',
                    'step': 'get_captcha',
                    'total_time': time.time() - start_time,
                    'step1_time': time.time() - step1_start,
                    'step2_time': 0,
                    'step3_time': 0,
                    'error': '获取验证码失败'
                }
            step1_time = time.time() - step1_start
            
            # 步骤2: 自动解答
            step2_start = time.time()
            if not self.submit_solution():
                return {
                    'test_number': test_number,
                    'status': 'failed',
                    'step': 'submit_solution',
                    'total_time': time.time() - start_time,
                    'step1_time': step1_time,
                    'step2_time': time.time() - step2_start,
                    'step3_time': 0,
                    'error': '提交解答失败'
                }
            step2_time = time.time() - step2_start
            
            # 步骤3: 获取最终token
            step3_start = time.time()
            if not self.get_final_token():
                return {
                    'test_number': test_number,
                    'status': 'failed',
                    'step': 'get_token',
                    'total_time': time.time() - start_time,
                    'step1_time': step1_time,
                    'step2_time': step2_time,
                    'step3_time': time.time() - step3_start,
                    'error': '获取token失败'
                }
            step3_time = time.time() - step3_start
            
            # 成功完成
            total_time = time.time() - start_time
            
            result = {
                'test_number': test_number,
                'status': 'success',
                'step': 'completed',
                'total_time': total_time,
                'step1_time': step1_time,
                'step2_time': step2_time,
                'step3_time': step3_time,
                'error': None,
                'captcha_voucher': self.captcha_voucher[:50] + '...' if self.captcha_voucher else None,
                'final_token': self.final_token[:50] + '...' if self.final_token else None
            }
            
            print(f"✅ Test #{test_number} completed successfully!")
            print(f"⏱️  Total time: {total_time:.2f} seconds")
            print(f"📋 Step 1 (Get): {step1_time:.2f} seconds")
            print(f"🤖 Step 2 (Solve): {step2_time:.2f} seconds")
            print(f"🎫 Step 3 (Get token): {step3_time:.2f} seconds")
            
            return result
            
        except Exception as e:
            total_time = time.time() - start_time
            print(f"❌ Test #{test_number} exception: {e}")
            
            return {
                'test_number': test_number,
                'status': 'error',
                'step': 'exception',
                'total_time': total_time,
                'step1_time': 0,
                'step2_time': 0,
                'step3_time': 0,
                'error': str(e)
            }
    
    def run_continuous_test(self, test_count, endpoint_url):
        """运行连续性测试"""
        print(f"🚀 Starting continuous testing, {test_count} tests total")
        print("=" * 60)
        
        # 记录测试开始时间
        overall_start_time = time.time()
        
        for i in range(1, test_count + 1):
            # 运行单次测试
            result = self.run_single_test(i, endpoint_url)
            self.test_results.append(result)
            
            # 显示进度
            success_count = len([r for r in self.test_results if r['status'] == 'success'])
            print(f"📊 Progress: {i}/{test_count} | Success: {success_count} | Failed: {i-success_count}")
            
            # If not the last test, wait a bit
            if i < test_count:
                print("⏳ Waiting 3 seconds before next test...")
                time.sleep(3)
        
        # 计算总体统计
        overall_time = time.time() - overall_start_time
        success_count = len([r for r in self.test_results if r['status'] == 'success'])
        failed_count = len([r for r in self.test_results if r['status'] == 'failed'])
        error_count = len([r for r in self.test_results if r['status'] == 'error'])
        
        # 计算平均时间
        successful_tests = [r for r in self.test_results if r['status'] == 'success']
        if successful_tests:
            avg_total_time = sum(r['total_time'] for r in successful_tests) / len(successful_tests)
            avg_step1_time = sum(r['step1_time'] for r in successful_tests) / len(successful_tests)
            avg_step2_time = sum(r['step2_time'] for r in successful_tests) / len(successful_tests)
            avg_step3_time = sum(r['step3_time'] for r in successful_tests) / len(successful_tests)
        else:
            avg_total_time = avg_step1_time = avg_step2_time = avg_step3_time = 0
        
        # 显示总体结果
        print(f"\n🎯 Continuous testing completed!")
        print("=" * 60)
        print(f"📊 Overall statistics:")
        print(f"  Total tests: {test_count}")
        print(f"  Successful: {success_count}")
        print(f"  Failed: {failed_count}")
        print(f"  Errors: {error_count}")
        print(f"  Success rate: {(success_count/test_count)*100:.1f}%")
        print(f"  Total time: {overall_time:.2f} seconds")
        
        if successful_tests:
            print(f"\n⏱️  Average time statistics:")
            print(f"  Average total time: {avg_total_time:.2f} seconds")
            print(f"  Average get captcha: {avg_step1_time:.2f} seconds")
            print(f"  Average solve captcha: {avg_step2_time:.2f} seconds")
            print(f"  Average get token: {avg_step3_time:.2f} seconds")
        
        # 保存结果到CSV
        self.save_results_to_csv()
        
        return self.test_results
    
    def save_results_to_csv(self):
        """保存测试结果到CSV文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"aws_waf_test_results_{timestamp}.csv"
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'test_number', 'status', 'step', 'total_time', 
                    'step1_time', 'step2_time', 'step3_time', 
                    'error', 'captcha_voucher', 'final_token'
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for result in self.test_results:
                    writer.writerow(result)
            
            print(f"📁 Test results saved to: {filename}")
            
        except Exception as e:
            print(f"❌ Failed to save CSV: {e}")

def main():
    """Main function"""
    print("🎯 AWS WAF Captcha Continuous Tester")
    print("=" * 60)
    
    # Create tester instance
    tester = ContinuousAWSTester()
    
    if tester.model is None:
        print("❌ Model loading failed, cannot continue")
        return
    
    # 询问测试次数
    while True:
        try:
            test_count = int(input("🤔 请输入要测试的次数: "))
            if test_count > 0:
                break
            else:
                print("❌ Please enter a number greater than 0")
        except ValueError:
            print("❌ Please enter a valid number")
    
    # 默认验证码URL
    default_url = "https://9175c2fd4189.b1b7ecc3.us-west-2.captcha.awswaf.com/9175c2fd4189/problem?kind=visual&domain=www.cityline.com&locale=zh-cn&api_key=h15hX7brbaRTRkjJOUW7V7vpYTR5E1dmccnhGQRsrow8eyRgwQOS7Y%2BEsJbwdz%2FNUwXtAZBuh%2FQMNAxAM54KM%2BGQl1cipVmERqKq96Fyje8Zm7aW4Olb%2BvbVM%2BYWft6ijvBJaIbpLGCxaIiZIRviJ2S4R01tBJ%2Bd9GpmiJIO40L7i5VZ70t8ytZyhJpixCVonux9ZawcjzmHhXH%2F81R6tTC0er0xdwNlJrwZltrz81QYutfqVYmRbinhth8YMQXL%2BhrW368OQZmlbat%2FuS1kEMFrfd%2FPIa01VHwk1jVrPzX8mnS7%2BzhqT2E7MMDnkQHSrmyPojtRIa2zZK%2B9uFJZ3WkcDyH3UKg74ZvUZvF2iyJyYNO5N0cdcl%2B9VBolEtb4Cr5vKacju8eYrAXoqgg06nvgmF7%2FAcJfiYL18MjR8OxpmzcW1wA2zEU5VWy8Xp9Fp3a6fKPXgRSDWIvAxPK5Iwx2MtnWkarlXZM%2FQpsJkrJVVOc7sVMxYgoNX9Ty%2BxG0rrTTCgDKipODuSfzdeUTFCt5QXHn3oT8uOK2ZF11hFtj0u%2BS4yZ3BH3PjqOmgcrBwdTogRimS/9D4kHpD%2F%2BpKETqzI%2B%2FWU%2B2nhsAAqmL8GMEZsAUuzeJwhfJkL%2Bp8wGKOUC0aQ0KWirFYugY9cbBRrStRofsKJMzXQA05lAg8C0%3D_1_1"
    
    print(f"\n🌐 Using default captcha URL: {default_url[:80]}...")
    print(f"⚠️  Note: If network connection fails, testing will not proceed")
    
    # 确认开始测试
    confirm = input(f"\n🤔 确认开始 {test_count} 次连续性测试? (y/n): ").strip().lower()
    
    if confirm in ['y', 'yes', '是', '好']:
        print(f"\n🚀 Starting continuous testing...")
        results = tester.run_continuous_test(test_count, default_url)
        
        print(f"\n🎉 Continuous testing completed!")
        print(f"📁 Detailed results saved to CSV file")
        
    else:
        print(f"\n✅ Test cancelled")

if __name__ == "__main__":
    main()
