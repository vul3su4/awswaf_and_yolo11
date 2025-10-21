#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AWS WAF 解决器 - 支持从jsapi.js中提取真实host
"""

import re
import json
import requests
from urllib3.exceptions import InsecureRequestWarning
import urllib3

# 禁用SSL警告
urllib3.disable_warnings(InsecureRequestWarning)

class AwsWafSolver:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
    
    def extract_from_html(self, html: str):
        """从HTML中提取信息"""
        goku_props = None
        host = None
        
        # 方法1: 尝试提取 window.gokuProps
        try:
            if "window.gokuProps = " in html:
                goku_props = html.split("window.gokuProps = ")[1].split(";")[0]
                print("✅ Found window.gokuProps")
        except Exception as e:
            print(f"⚠️ Failed to extract window.gokuProps: {e}")
        
        # 方法2: 尝试提取 challenge.js 的host
        try:
            if "challenge.js" in html:
                host = html.split("src=\"https://")[1].split("/challenge.js")[0]
                print("✅ Found challenge.js host")
        except Exception as e:
            print(f"⚠️ Failed to extract challenge.js host: {e}")
        
        # 方法3: 尝试从 jsapi.js 中提取真实host
        if not host and "jsapi.js" in html:
            try:
                # 查找包含 "edge.captcha-sdk.awswaf.com" 的jsapi.js引用
                if "edge.captcha-sdk.awswaf.com" in html:
                    # 使用更精确的提取方法
                    start_marker = 'src="'
                    end_marker = 'jsapi.js"'
                    
                    start_pos = html.find(start_marker)
                    while start_pos != -1:
                        end_pos = html.find(end_marker, start_pos)
                        if end_pos != -1:
                            jsapi_url = html[start_pos + len(start_marker):end_pos + len(end_marker) - 1]
                            if "edge.captcha-sdk.awswaf.com" in jsapi_url:
                                print(f"🔍 Found AWS WAF jsapi.js URL: {jsapi_url}")
                                return goku_props, "NEED_JSAPI_REQUEST:" + jsapi_url
                        
                        # 继续查找下一个
                        start_pos = html.find(start_marker, start_pos + 1)
                
                print("⚠️ No valid AWS WAF jsapi.js reference found")
            except Exception as e:
                print(f"⚠️ Failed to extract jsapi.js URL: {e}")
        
        return goku_props, host
    
    def extract_from_jsapi(self, jsapi_url: str):
        """从jsapi.js文件中提取真实的AWS WAF服务器地址"""
        try:
            print(f"🔍 Requesting jsapi.js: {jsapi_url}")
            response = self.session.get(jsapi_url, verify=False, timeout=30)
            js_content = response.text
            
            print(f"📄 jsapi.js content length: {len(js_content)} characters")
            
            # 查找包含真实host的字符串
            # 通常格式是: "https://xxx.captcha.awswaf.com/xxx"
            host_pattern = r'https://[^"]+\.captcha\.awswaf\.com/[^"]+'
            matches = re.findall(host_pattern, js_content)
            
            if matches:
                real_host = matches[0]
                print(f"✅ Successfully extracted real host from jsapi.js: {real_host}")
                return real_host
            else:
                print("❌ No captcha.awswaf.com format URL found in jsapi.js")
                
                # 尝试其他可能的模式
                print("🔍 Trying other patterns...")
                
                # 模式1: 查找包含 "captcha.awswaf.com" 的字符串
                if "captcha.awswaf.com" in js_content:
                    start = js_content.find("captcha.awswaf.com")
                    # 向前查找协议开始
                    protocol_start = js_content.rfind("https://", 0, start)
                    if protocol_start != -1:
                        # 向后查找字符串结束
                        end = js_content.find('"', start)
                        if end == -1:
                            end = js_content.find("'", start)
                        if end == -1:
                            end = js_content.find(";", start)
                        
                        if end != -1:
                            real_host = js_content[protocol_start:end]
                            print(f"✅ Host extracted using pattern 1: {real_host}")
                            return real_host
                
                # 模式2: 查找包含完整URL的函数
                url_pattern = r'https://[^"]+\.awswaf\.com/[^"]*'
                url_matches = re.findall(url_pattern, js_content)
                if url_matches:
                    # 过滤掉包含jsapi.js的URL，寻找真实的服务器地址
                    for url in url_matches:
                        if "jsapi.js" not in url and "edge.captcha-sdk.awswaf.com" not in url:
                            real_host = url
                            print(f"✅ Real host extracted using pattern 2: {real_host}")
                            return real_host
                    
                    # 如果没有找到合适的，使用第一个匹配的
                    real_host = url_matches[0]
                    print(f"⚠️ Host extracted using pattern 2 (may not be final address): {real_host}")
                    return real_host
                
                print("❌ All patterns failed")
                return None
                
        except Exception as e:
            print(f"❌ Failed to process jsapi.js: {e}")
            return None
    
    def get_aws_waf_endpoint(self, html_content: str):
        """获取AWS WAF endpoint的完整流程"""
        print("🚀 Starting to get AWS WAF endpoint...")
        
        # 步骤1: 从HTML中提取jsapi.js URL
        goku_props, host = self.extract_from_html(html_content)
        
        if not host or not host.startswith("NEED_JSAPI_REQUEST:"):
            print("❌ Failed to extract jsapi.js URL from HTML")
            return None
        
        # 步骤2: 提取jsapi.js URL
        jsapi_url = host.split("NEED_JSAPI_REQUEST:")[1]
        print(f"🔍 Extracted jsapi.js URL: {jsapi_url}")
        
        # 步骤3: 请求jsapi.js文件
        real_endpoint = self.extract_from_jsapi(jsapi_url)
        if not real_endpoint:
            print("❌ Failed to extract real endpoint from jsapi.js")
            return None
        
        # 步骤4: 返回完整的endpoint信息
        return {
            'goku_props': goku_props,
            'jsapi_url': jsapi_url,
            'real_endpoint': real_endpoint,
            'domain': real_endpoint.replace("https://", "").split("/")[0]
        }
    
    def solve_aws_waf(self, html_content: str):
        """解决AWS WAF挑战的主函数"""
        print("🚀 Starting to solve AWS WAF challenge...")
        
        # 步骤1: 从HTML中提取信息
        goku_props, host = self.extract_from_html(html_content)
        
        print(f"📊 Initial extraction results:")
        print(f"   goku_props: {goku_props}")
        print(f"   host: {host}")
        
        # 步骤2: 如果需要，从jsapi.js中提取真实host
        if host and host.startswith("NEED_JSAPI_REQUEST:"):
            jsapi_url = host.split("NEED_JSAPI_REQUEST:")[1]
            print(f"\n🔍 Need to request jsapi.js: {jsapi_url}")
            
            real_host = self.extract_from_jsapi(jsapi_url)
            if real_host:
                host = real_host
                print(f"✅ Successfully extracted real host: {host}")
            else:
                print("❌ Failed to extract real host, cannot continue")
                return None
        
        # 步骤3: 从host中提取域名部分
        if host:
            if host.startswith("https://"):
                domain = host.replace("https://", "").split("/")[0]
            else:
                domain = host.split("/")[0]
            print(f"🌐 Final domain: {domain}")
            
            return {
                'goku_props': goku_props,
                'host': host,
                'domain': domain
            }
        else:
            print("❌ Failed to extract valid host")
            return None

def test_with_real_data():
    """使用真实数据测试"""
    import os
    
    solver = AwsWafSolver()
    
    # 设置cookies和headers
    cookies = {
        'CL_ccb': 'true',
        'cl-lang': 'zh-TW',
        '_gid': 'GA1.2.929945055.1755682274',
        'org.springframework.web.servlet.i18n.CookieLocaleResolver.LOCALE': 'zh_HK',
        'cl-font-size': '16px',
        'cl-theme-color': 'default',
        'CL_uid': '28222081',
        'CLSID': '917E87B778A300B025A50EA381A4D89C',
        '__gads': 'ID=653a50601f5ecfed:T=1755588425:RT=1755728549:S=ALNI_MYadKBgrMw3FajWyumGIxbyXkAtjQ',
        '__gpi': 'UID=0000125ed0a2d579:T=1755588425:RT=1755728549:S=ALNI_MZkzhvxjF5haf9MZCriNyFkuJLUkw',
        '__eoi': 'ID=770cba38f7ac32d9:T=1755588425:RT=1755728549:S=AA-AfjY-Q6mg_JpaHjW3I3sIyGbQ',
        '_ga_K0T1R01WMW': 'GS2.1.s1755725213' + os.getenv('o1', '') + os.getenv('g1', '') + os.getenv('t1755728534', '') + os.getenv('j55', '') + os.getenv('l0', '') + os.getenv('h0', ''),
        '_ga_3DXLK9N5DR': 'GS2.1.s1755725213' + os.getenv('o1', '') + os.getenv('g1', '') + os.getenv('t1755728534', '') + os.getenv('j55', '') + os.getenv('l0', '') + os.getenv('h0', ''),
        '_gat_gtag_UA_111662758_1': '1',
        '_cc_id': '59e1b8afa7e802044a81d4a28d70979d',
        'panoramaId_expiry': '1756333598363',
        'panoramaId': '43db14fbd1a1075c9edd61859d1516d5393837a927dccd01d555267f0658ba88',
        'panoramaIdType': 'panoIndiv',
        'AWSALB': 'v2HSs4uQv9yXMI/pmQTM9JIbly5gHAlrDHJV/QnXb8cvBgidU0F0ewkIFsjRe/VEhs0t3ZQB27rl2EdyPsZVJGxm1wW4xiggKvkHzY9SRD2OlKGKgOGYTS+BKzbs',
        'cto_bundle': 'wS6L5F9tb01paFRkdEJSNSUyRkJuYSUyRkl1a2ZKMG4wT3hGQ0RoTHd3QkdQaCUyQkZHbHpIb2R5SEMlMkZaZTBUMXpDZGJuc3I3VGhhaCUyQjQlMkYyQmpwUmZFZWE2NEQyJTJGV3Z5NXd6bGlIYk9WY2pqdyUyRk1maW5HMXgwYmR1UWpDYTAlMkZISGRudGUzciUyRmdEOVYzN3k1cmNvVW51Sm1rU0xOYzVaQVFNaFhSekg4c1E3dUhQc3N2RUlBNGNrczh5ckdHVDA1SHM3QkFyeURiWlhKZzRKN1l3OXJYOTFIR3FtdGpGMXclM0QlM0Q',
        'cto_bidid': 'jytQzl90elBjUVYyNXclMkZiSnpHNXBNNWlSRTFKaUxreklKN05OdUdtOXp1bnU3N0phJTJCVTFjVkJCbVRENktNc05FajcwY0Z0RE1zT1pnV21LRHBMTFAzVjZDZUNmMTVjaXk3OXZrU1RycTUwVERoUzglM0Q',
        'FCNEC': '%5B%5B%22AKsRol_y1TveAUGX_ZbYHwLJBWO9ubBrjHoXnh1MWx1SqWkNo3jyasfU1zv0I8UeSV3kapRTJJE-P3v05QudKTo-QuAkxF4Quuv7XL9fRZrlN2oBVOhEPi-noxEWmttM2kE0Oy2YipUxbLTDCoWpWjxGtV6PAuyt9Q%3D%3D%22%5D%5D',
        'aws-waf-token': '50db3a25-d1ff-41cc-9b02-0f7a5ff8b1dc:FAoAhTqcVQ6SAAAA:Xp2iewoptwNKbNwj9zRwM1gOcBoFS+ipJ9z91Vpz2KFbgeqis9h+e+7IcYBKXliuKQiDlHai8BjqX1AqQmfkYkEYnJ4uUbtCNQNuc+o3KZBto+d5w+nbvtOq4ec79emj1VJWXE7zV0vMtV0yq/SZfd/hfAvueMNFMli/s/Y1uPy122pyIHo73TS0gncvXvVC1vA+OGUYKbsqWxgB4oSV4oiY+qMNTyqL6zVhqpdWryES9a1SR2upMMHXGsv5JqD15OLKFAI70g==',
        '_ga': 'GA1.1.1739201254.1755682274',
        '_ga_BD9VNGC0M6': 'GS2.1.s1755724876' + os.getenv('o13', '') + os.getenv('g1', '') + os.getenv('t1755728783', '') + os.getenv('j41', '') + os.getenv('l0', '') + os.getenv('h0', ''),
        'lang': 'Tc',
        '_ga_0M1K5NPYZE': 'GS2.1.s1755724876' + os.getenv('o13', '') + os.getenv('g1', '') + os.getenv('t1755728783', '') + os.getenv('j42', '') + os.getenv('l0', '') + os.getenv('h0', ''),
    }

    headers = {
        'Host': 'www.cityline.com',
        'sec-ch-ua': '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'sec-fetch-site': 'same-site',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-dest': 'document',
        'referer': 'https://cultural.cityline.com/',
        'accept-language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7',
        'priority': 'u=0, i',
    }

    params = {
        'targetUrl': 'https://cultural.cityline.com/tc/2025/chinagoespop.html',
    }
    
    print("🌐 Requesting Cityline login page...")
    try:
        response = requests.get(
            'https://www.cityline.com/Login.html', 
            params=params, 
            cookies=cookies, 
            headers=headers,
            verify=False,
            timeout=30
        )
        
        print(f"📊 Response status code: {response.status_code}")
        print(f"📄 Response content length: {len(response.text)} characters")
        
        # 检查是否包含AWS WAF相关的内容
        html_content = response.text
        
        if "jsapi.js" in html_content:
            print("🔍 Detected jsapi.js reference, possibly containing AWS WAF challenge")
        elif "challenge.js" in html_content:
            print("🔍 Detected challenge.js reference, possibly containing AWS WAF challenge")
        elif "window.gokuProps" in html_content:
            print("🔍 Detected window.gokuProps, possibly containing AWS WAF challenge")
        else:
            print("ℹ️ No obvious AWS WAF challenge content detected")
        
        # 保存响应内容到文件以便检查
        with open('cityline_login_response.html', 'w', encoding='utf-8') as f:
            f.write(html_content)
        print("💾 Response content saved to cityline_login_response.html")
        
        # 使用我们的AWS WAF解决器获取endpoint
        print("\n🔍 Starting to get AWS WAF endpoint...")
        endpoint_info = solver.get_aws_waf_endpoint(html_content)
        
        if endpoint_info:
            print(f"\n🎉 Successfully obtained AWS WAF endpoint!")
            print(f"   jsapi.js URL: {endpoint_info['jsapi_url']}")
            print(f"   Real endpoint: {endpoint_info['real_endpoint']}")
            print(f"   Domain: {endpoint_info['domain']}")
            print(f"   goku_props: {endpoint_info['goku_props']}")
            
            print(f"\n💡 You can now use this endpoint to call other functions in aws.py:")
            print(f"   - endpoint: {endpoint_info['real_endpoint']}")
            print(f"   - domain: {endpoint_info['domain']}")
            
            # 保存endpoint信息到文件
            with open('aws_waf_endpoint.json', 'w', encoding='utf-8') as f:
                import json
                json.dump(endpoint_info, f, indent=2, ensure_ascii=False)
            print(f"💾 Endpoint information saved to aws_waf_endpoint.json")
            
        else:
            print("\n❌ Failed to get endpoint")
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return None

if __name__ == "__main__":
    test_with_real_data()
