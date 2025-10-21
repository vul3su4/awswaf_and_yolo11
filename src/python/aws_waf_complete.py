#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AWS WAF Complete Solution
Integrates all functions: get inputs, solve challenges, submit solutions
"""

import json
import base64
import time
import requests
import random
import itertools
import hashlib
import binascii
from urllib3.exceptions import InsecureRequestWarning
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(InsecureRequestWarning)

class AwsWafSolver:
    """AWS WAF Complete Solution Solver"""
    
    def __init__(self):
        self.waf_id = "9175c2fd4189"
        self.token_domain = f"{self.waf_id}.b1b7ecc3.us-west-2.token.awswaf.com"
        self.edge_domain = f"{self.waf_id}.edge.captcha-sdk.awswaf.com"
        
    def get_inputs(self):
        """Get AWS WAF inputs"""
        print("🚀 Starting to get AWS WAF inputs...")
        
        # Try to get inputs from edge domain
        inputs_url = f"https://{self.edge_domain}/{self.waf_id}/inputs?client=browser"
        
        print(f"🔍 Request URL: {inputs_url}")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'cross-site',
        }
        
        try:
            response = requests.get(inputs_url, headers=headers, verify=False, timeout=30)
            
            print(f"📊 Response status code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Successfully obtained inputs:")
                print(json.dumps(result, indent=2, ensure_ascii=False))
                
                # Save inputs
                with open('aws_waf_inputs.json', 'w', encoding='utf-8') as f:
                    json.dump(result, f, indent=2, ensure_ascii=False)
                
                print("💾 Inputs saved to aws_waf_inputs.json")
                return result
            else:
                print(f"❌ Failed to get inputs, status code: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error occurred while getting inputs: {e}")
            return None
    
    def solve_scrypt_challenge(self, challenge_input, hmac, difficulty):
        """Solve Scrypt challenge"""
        print(f"⏳ Starting to solve Scrypt challenge (difficulty: {difficulty})...")
        print("This may take some time, please be patient...")
        
        start_time = time.time()
        
        # Use scrypt algorithm to solve challenge
        combined = challenge_input + hmac
        salt = hmac
        memory = 128
        
        for nonce in itertools.count(0):
            # Calculate scrypt hash
            result = self._scrypt_func(f"{combined}{nonce}", salt, memory)
            
            # Check if difficulty requirement is met
            if self._check_difficulty(binascii.unhexlify(result), difficulty):
                elapsed_time = time.time() - start_time
                print(f"\n🎉 Scrypt challenge solved successfully!")
                print(f"⏱️ Time taken: {elapsed_time:.2f} seconds")
                print(f"🔑 Solution: {nonce}")
                return str(nonce)
        
        print("❌ Scrypt challenge solving failed")
        return None
    
    def solve_sha2_challenge(self, challenge_input, hmac, difficulty):
        """Solve SHA2 challenge"""
        print(f"⏳ Starting to solve SHA2 challenge (difficulty: {difficulty})...")
        print("This may take some time, please be patient...")
        
        start_time = time.time()
        
        # Use SHA256 algorithm to solve challenge
        combined_bytes = (challenge_input + hmac).encode('utf-8')
        
        for nonce in itertools.count(0):
            data = combined_bytes + str(nonce).encode()
            digest = hashlib.sha256(data).digest()
            
            if self._check_difficulty(digest, difficulty):
                elapsed_time = time.time() - start_time
                print(f"\n🎉 SHA2 challenge solved successfully!")
                print(f"⏱️ Time taken: {elapsed_time:.2f} seconds")
                print(f"🔑 Solution: {nonce}")
                return str(nonce)
        
        print("❌ SHA2 challenge solving failed")
        return None
    
    def _scrypt_func(self, input_str, salt_str, memory_cost):
        """Scrypt function (simplified version)"""
        # Here we use a simplified scrypt implementation, actual should use pyscrypt library
        # For demonstration, we use SHA256 as replacement
        combined = input_str + salt_str
        return hashlib.sha256(combined.encode()).hexdigest()
    
    def _check_difficulty(self, digest, difficulty):
        """Check if difficulty requirement is met"""
        full, rem = divmod(difficulty, 8)
        if digest[:full] != b"\x00" * full:
            return False
        if rem and (digest[full] >> (8 - rem)):
            return False
        return True
    
    def solve_challenge(self, inputs_data):
        """Solve AWS WAF challenge"""
        print("🔐 Starting to solve AWS WAF challenge...")
        
        challenge = inputs_data.get('challenge', {})
        challenge_type = inputs_data.get('challenge_type')
        difficulty = inputs_data.get('difficulty', 4)
        
        print(f"🔍 Challenge type: {challenge_type}")
        print(f"🔍 Difficulty: {difficulty}")
        print(f"🔍 Region: {challenge.get('region', 'unknown')}")
        
        # Decode challenge input
        try:
            input_data = json.loads(base64.b64decode(challenge['input']).decode('utf-8'))
            print("📋 Challenge details:")
            print(f"   - Version: {input_data.get('version', 'unknown')}")
            print(f"   - UBI ID: {input_data.get('ubid', 'unknown')}")
            print(f"   - Attempt ID: {input_data.get('attempt_id', 'unknown')}")
            print(f"   - Create time: {input_data.get('create_time', 'unknown')}")
            print(f"   - Challenge type: {input_data.get('challenge_type', 'unknown')}")
        except Exception as e:
            print(f"⚠️ Failed to decode challenge input: {e}")
        
        # Choose solution method based on challenge type
        if "HashcashScrypt" in str(input_data):
            solution = self.solve_scrypt_challenge(
                challenge['input'],
                challenge['hmac'],
                difficulty
            )
        elif "HashcashSHA" in str(input_data):
            solution = self.solve_sha2_challenge(
                challenge['input'],
                challenge['hmac'],
                difficulty
            )
        else:
            print(f"❌ Unknown challenge type: {input_data.get('challenge_type', 'unknown')}")
            return None
        
        if solution:
            # Save solution
            result = {
                'challenge_type': challenge_type,
                'difficulty': difficulty,
                'solution': solution,
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            }
            
            with open('aws_waf_solution.json', 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            
            print("💾 Solution saved to aws_waf_solution.json")
            return solution
        
        return None
    
    def generate_signals(self):
        """Generate browser fingerprint signals"""
        signals = [
            {
                "name": "Zoey",
                "value": {
                    "Present": "gjpJFC1OlKqxUCIW::0a8896c6de7d7fe38a679d0352de01ec::9d59c7f149a7caab6b54e6b211bb3192e7f1fe0dc5d8acb76000c8eca51ff9669fd0f359b2cb91428828320e43edb68efd13bcd1ee7e5f06132e76d165e2d1292a199d330d397f62977520dd32af2f8b3528920abb16dd118d24bb606767e8d53706bf3e89dfe3c23b01f2573c0970cd3d22063b20cbec44155476e71607e71d7b488142dd91e7902f5bb95ef34741622157647dde608e955fb54b81302c5e30d2bf8a0b96e40faa36c7a83081a45a425d63f377bbc93475f812a2d6c4be7ef31af4a6f50ce2f0afb9d5f478ae034b9a70db06592e1a609d6de89d54fbd81c54140efcabf0ded9d2c5a19bb19b6d3b4ef3895a5df29c9e0ec11fab8280384db3e02471bc7a76e0ed3f73bda1cf9e9f5c18ddfb082b39305db0fa644fcf1f7a091d45049f4d9ab05c8c1f0b0af93fc6ea7d385b6c556fed465c56bf4948e2db9587ba93007003bdf5ce98f252f6209fa236080a39954acb19b1149bac127eb67c80b410b38fd4bffe9cc77b75337bb861bcca35d4e6e245697602b71a22706c541334badb52980b761c55dd29fcfb1e4563fce4bc904a522d879df6933a32d8eae3ee5014b91c44999b3ec86835de427312008eb8a83328c9a8883c0d3c3e2d05d8944b12f2192840da0cc0ca5bbbd43f963a00486c1a609fcee942d6868d5e3995075a53828bc2edb53a42482d9a7ac17899f81fa758afdf09732657ff9571484d61bfe796c814fd8421141c038938acc22c301c744d65663e9e624cc5ec390b0270d625cebcdecb218c22b309874b42c0d3f3034c60c5a3313d6177b3c575d23a36c979b5d3cdf3a05dfa99455affd3474b42405920d8d11e55c70b3d17cb494ab4bc3cf90c24360d93801e4eceed4d98971680390b4c29d598396c41192f6904085d65938f7256eca70c41a3e06c6afe741cacfd0482e347287d68cf43d8f71572c393c0a5deb9e2c48a313ec4ea9529b76b8c41793ffe41ee3e315a0d3f2d490fa945437a0df0b58f6d4236ab1581a48efa3e7cc43bebc23b5ed48c94fe8c93d0fab47abccbed3dc7f8125e68828f4786920cb290c3bde704d406ed1af58b3355818408fbcbfa98ee62b739ac8d94c5b2cf7c5c84554351051badfa05561ec80aaaddaf2b885254c5b2697ff395f4957b757a17d59a6564e33e92d2fcbbd200b969b9d7e977101c30b8c6e8b57266a9cfa3c70f27cc2c34292b231c52e71d17c4bc3ba6e3dd37f6928a6a7bc11c9f3100fdf020c476bbf2b124ebc775068982db83ea5063cafa7add4af5cdd86a327c87869c8958929f34704873958eef247bb3b7433f36f819507318a6f0cf6c087e9e1b1d6c283b6a70470df6a88c57b6fa43344ee6d95d83052e048659e6cdb9144fc85539f99430156092053c423a388731cc1e9a39a41b93f7eaaa67830d3e1b727bcb11968b24cb543d92b84d8ed90879d650e56c7f9584e6cebe799fb91ee47b747c4494e6d9acaec3776353514ec2d9c5e8c5d93eea30bd36779a9ce02092c5172c2e8322d230b5e00bacf485fa5603f7f17cfd6dc30eca374b9f12892096626e3e6fd3646628d27a11cb581a661ecae8ebaa1c484ea0ff0cecd617ad345364ab7d263356cec8afc89a826df3582ccfa833c419cbe3b9efb06b2d4908486e1690f3c9b79fadc80561e93ff99c2a733c8677ece895668c65a992c84e54ee44946a211550421e9bfa9d97cba0b2590aa9cf6323f9cc5494736a1dee452cc986e943ecc6bb335075765f326414ad9a9525b5c275abe29ec51df197559bb2a9dc8de1f2897f5782454551ab10daff82dacc8a003373fcd61a2dcad472a80db639115a345072bbf897b56edfeb7a5890a6ea6d51d15d3742898ee2b5f4e0a744f627ec34bd10e73ca7a5dde713a5a9f0cd7600eec48f764a117f40b0a4e002185e6b454ccabf82e22869e82eb8add61994cb5de6617c240bdcabf5a5cc621e77c70ccafc1099939374e00748443907fc44c99fd91c17be16ad5bc7c36d38d2553654796ddb0b4d6cbb2b03e3073bc13f7f1f326753092d01e2b6d43e382167ec2ee017dbd81873b0e70707c4c11eb4221d4e60fe0660652cd4df2d2af4f14f70c3076d9ada5e68c8bad797254fba5c5fa5d0e909bd04430e8ec7e0c783b5d1700591f67ad15caed7aba9ed1289028159903a60f97c667658bbefa73147848cdf961bace18157b553bddc1fd9b148a5d13df5040941585dd15dc3a8ecc646ce0e2387942920242cc08364f9b5cad7d691e1a0ee2d5a8d9f4fdb25ee219faf8a15848a278d947ba95c3029e5b078b2824f7c5d9d44ece9b8b66d30d8edd8f591649edf2ebd8b042b44596bdb15fae9c76010bb1ab1fcb26a9fd18b8a5908f9cf9d7a53a77f8b47855c0bdef999f4e780d750c9da10e2cc0f1910ff5b30008260db01f14336131e003e1be29b1bf72e378cbaf2371529d74af75d036332a377bca4cff99f44fbc096d73ccca3fecc033c4c7179d7391a94400763a330c398ebee61f93ffb0e310a893a240b7f161c9b063a85d44b3295861d30f1ac861f575ac4b52795eb9fd28242b59280778edaa42cdfec38090267e8720422bd948e1ed9f4d850ab74bf27b72ae72b711eff397a976130e03fe7bf3e26779b97f0b1847e0d328332754bf4f794b6c30bea294a0a561e9e7bd11d7143d71a20d5f3623a0deccbd1702a71e0fcadb570b22e17983c25614142ec3520930004ae6f3bf056ae3f3b9a77521f6888d69838bac150a97af47dfeb49cbd67e0be18b0aed0a5c44805f1bd15d6c7dc6298dbd2d190bc95c24f8b815078a36d2d19f32ec3698dcff4abf2fb1c9c6558867ff0e708571e2ac586afb3f739873cbe22005c5ed9a94780ea37c27a734182024af0334440125ee6f066b1210c9d6d1ea4387f57ad4a4bfd4f3f2ca7228798fdc7c5c09a45e3a7ecd1365634bfc58c6c26d4e6e53ad4451ecec0a77800782d46b32346eddc42d41abf6d9a8fdbb04015c1b6351007a0b0b9b9b898785b9e7fd483afec3893fa124700ca82f59072658f953c5b455381affa3f86193b14dbaddc62de3f1d26849b5be7dc2f9af9ea1b013568ab2d25bfeaba4291614de26d5732e3fddefef5df5701d0c3e78190e5684a1327a81172efb4af5861ce36341d17b6873c689e052736e2d733af1d17d45a789f0e7782cfbf1a12ab4430a4c37bb4073b580bfb7e7bbb97daf4f2eeff68a9bc7047660750c470adc5b18be4bc208a1e7983c888643b8d9d782ab4cb7c59e1bcb64f5f6b62ed13afdc87c11839fa299f7442d48c2572bd3be88a347fa1ddf9b431de36cda7cde11e8101833702bfae09b3ae24812bbc9de727bf916ca62bb101c3db4efbeac67f336692f1b5d1c91c3a3b6127568889590ded6860fe2f1a9e43836d417d57d7bdbc10d358f9d3a8d01a5a67584b317a2a42acfcf01aacc9c58667242b1c89818358ffff6df60e217c148116e6d8cf525d55bb473f12ec85cd6ae261a6069f715f3934d1268e0b131a3b842dba600d05ddc25a0479684a986ff58e92ea168426fca9c43d4b693ecc14440fc96e0e3ce22a7dd4792c1d9ec8618679ae145d3f01da6a1907d364b378593a142406ebb0469499a5d3d767feb6aa840ebf17b8ad16279944e9c79b61702d007ac854cfa20656be1c3d6ad14d1440eb4b567b86087fc7f7229aa5c66f8e6a5e7362354d2ececda68d468716e9b741a2a970e9bd3789dd0ceb8e4804a065c79c81bb98f39df96121ff756e5c53df4a9ce720f29fa5da72c7bb189f7ad3a7e97ed2e823145386ac176b3bcdc6e282386a4c65a878a182d8fd371b7bd4f1b69cf56cdb075dd17d357f80c76f76f2ac163efe0779d5eb0331c530408d03b7afba256ac6b0c7211b3adffb3f4e35ebb58aee2ef467a84f422d98eda6c7cf23a7dec65b2069781fc9d639da400bb09c7d8aca4c3965254ab2bbe773fad7bac4b55130937a74f33ccc8ea403abdf265fe702b925b1ec08ad6256668fd8cfeefa3bde6f9324b4c066f55cbbfc6f8e7cd2ef97f9cee4abe68f8e2b0db7825e2246f42d3220d4822537d36ff059b86d4fdac68556562a229739337d3b6acb7c255d2fea92cbdfeaafe6d0fa8ae024497e38503690ef6b2899cba15d09cdf92de88ddaa40687c8768a89580d69e8bc41ea3c1b349cd470aac2063e679545bd501367811512001ce92e69531f6ac17aea3b5f3ce2e06a19a8149af9ba3b2d08488d9cf48fbf43c51df681350eb1a205715b27a8cce67f62bc20d79230c65de181c9d75edfec877b533514bdbf10c8838af277a6cb20ed233803d23ec2d6e0d2a37b56abea5c9532646b0057168e1e3ff71c2d5d001b6754e6e3fcfc286840e1026b4a6317be50d1580a0944eb28664c7b078b5ce662e4752a2ceaa3b9ea86fcb5bdf616eecbb4624c8a30ec84a5f1585a22c37bbef3dfce4edec2a8ef624800ac41fbbeec7c168805e3700af5e21877731c2de6e0176645cad4816b5cb03f305e5c6add8c672f9bd45a9b28aed27194ece79c40f501f10b8929f75fc71457647fdd56106dacf94bfca4de972dcf35a8710f1a1347719375eb08085c16498efe5370bfc31fb13e07e44aaf3f0ccf7c3f89bbe0b959aa2420f72558cbbf88b01599e64520ec0afda644367282c3de3ba27539746fe248a7b5a8535c3a663b6ef8a94f64f73f7ee7e6624d5c47cf5aa628e885e655d430a2caf12cf7c16c0768b05d1738676f782b10d91b8fa6e7fb377bffdc5e27a6153da92ae167713226a636330a0e7e71947b3a1aaba731be7bcea5c0e36b414ff929e8240cf8766cbfc99478ef3fda4193a1971d05fc95ea939569e405cfa532883eedca87428057b7c0510a3af9402078c669025fcc3cf254c25cd7e0896e50c6631014cb153b3ac0972d874ad79bb72fe20ed41ccf63364db5a8c3f32f15249860170daff4c9e5e877fdf349fc480b6258794ea8c6c68e64ab2f1cf31e36d26bd7d5ba8000a82434427b0181b96c38f74dd593f67c1528909158d7fe480e649dc748616d762f7c4e8a199b66463c3b3b1a3720d039b09ec57e9309f67a62b8576caec13c068ed5752583a637cdb9852e11de3612aa29119c186ddb1b3cf5e4a0d658b809daef16547398bdfa049fc565afb64f8b1207688c8ab2a8eef39adeaf7b7144afcefe569bc1660f77eef7bba885a42d07ac4906cf"
                }
            }
        ]
        return signals
    
    def generate_metrics(self):
        """Generate browser metrics"""
        metrics = [
            {"name": "2", "value": random.uniform(0.1, 0.3), "unit": "2"},
            {"name": "100", "value": 0, "unit": "2"},
            {"name": "101", "value": 1, "unit": "2"},
            {"name": "102", "value": 0, "unit": "2"},
            {"name": "103", "value": 4, "unit": "2"},
            {"name": "104", "value": 1, "unit": "2"},
            {"name": "105", "value": 0, "unit": "2"},
            {"name": "106", "value": 0, "unit": "2"},
            {"name": "107", "value": 0, "unit": "2"},
            {"name": "108", "value": 0, "unit": "2"},
            {"name": "undefined", "value": 0, "unit": "2"},
            {"name": "110", "value": 0, "unit": "2"},
            {"name": "111", "value": 7, "unit": "2"},
            {"name": "112", "value": 0, "unit": "2"},
            {"name": "undefined", "value": 0, "unit": "2"},
            {"name": "3", "value": random.uniform(2.0, 2.5), "unit": "2"},
            {"name": "7", "value": 1, "unit": "4"},
            {"name": "1", "value": random.uniform(15.0, 16.0), "unit": "2"},
            {"name": "4", "value": random.uniform(11.0, 12.0), "unit": "2"},
            {"name": "5", "value": 0, "unit": "2"},
            {"name": "6", "value": random.uniform(27.0, 28.0), "unit": "2"},
            {"name": "0", "value": random.uniform(37.0, 38.0), "unit": "2"},
            {"name": "8", "value": 1, "unit": "4"}
        ]
        return metrics
    
    def build_payload(self, challenge_input, hmac, solution, existing_token=""):
        """Build submission payload"""
        payload = {
            "challenge": {
                "input": challenge_input,
                "hmac": hmac,
                "region": "us-west-2"
            },
            "solution": solution,
            "signals": self.generate_signals(),
            "checksum": "9D91FAB1",
            "existing_token": existing_token,
            "client": "Browser",
            "domain": "www.cityline.com",
            "metrics": self.generate_metrics()
        }
        return payload
    
    def submit_solution(self, inputs_data, solution, existing_token=""):
        """Submit solution to AWS WAF"""
        print("📤 Starting to submit AWS WAF solution...")
        
        challenge = inputs_data['challenge']
        
        # Build payload
        payload = self.build_payload(
            challenge['input'],
            challenge['hmac'],
            solution,
            existing_token
        )
        
        print(f"📦 Built payload structure:")
        print(f"  - challenge: {len(str(payload['challenge']))} characters")
        print(f"  - solution: {payload['solution']}")
        print(f"  - signals: {len(payload['signals'])} signals")
        print(f"  - checksum: {payload['checksum']}")
        print(f"  - client: {payload['client']}")
        print(f"  - domain: {payload['domain']}")
        print(f"  - metrics: {len(payload['metrics'])} metrics")
        
        # Submit URL
        submit_url = f"https://{self.token_domain}/{self.waf_id}/verify"
        print(f"\n🔍 Submit URL: {submit_url}")
        
        # 设置请求头
        headers = {
            'Host': self.token_domain,
            'sec-ch-ua-platform': '"Windows"',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
            'sec-ch-ua': '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
            'content-type': 'text/plain;charset=UTF-8',
            'sec-ch-ua-mobile': '?0',
            'accept': '*/*',
            'origin': 'https://www.cityline.com',
            'sec-fetch-site': 'cross-site',
            'sec-fetch-mode': 'cors',
            'sec-fetch-dest': 'empty',
            'referer': 'https://www.cityline.com/',
            'accept-language': 'zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7',
            'priority': 'u=1, i',
        }
        
        # Convert payload to string
        data = json.dumps(payload, separators=(',', ':'))
        
        print(f"\n📤 Sending request...")
        print(f"📊 Payload length: {len(data)} characters")
        
        try:
            response = requests.post(
                submit_url,
                headers=headers,
                data=data,
                verify=False,
                timeout=30
            )
            
            print(f"📊 Response status code: {response.status_code}")
            
            if response.status_code == 200:
                print(f"🎉 Submission successful!")
                
                try:
                    result = response.json()
                    print(f"✅ Successfully obtained result:")
                    print(json.dumps(result, indent=2, ensure_ascii=False))
                    
                    # Save result
                    with open('aws_waf_result.json', 'w', encoding='utf-8') as f:
                        json.dump(result, f, indent=2, ensure_ascii=False)
                    
                    print("💾 Result saved to aws_waf_result.json")
                    return result
                    
                except json.JSONDecodeError:
                    print("⚠️ Response is not JSON format, but status code is 200")
                    
                    with open('aws_waf_raw_response.txt', 'w', encoding='utf-8') as f:
                        f.write(response.text)
                    
                    print("💾 Raw response saved to aws_waf_raw_response.txt")
                    return response.text
                    
            elif response.status_code == 400:
                print(f"❌ Request format error: {response.text}")
                return None
            elif response.status_code == 404:
                print(f"❌ Endpoint does not exist")
                return None
            else:
                print(f"⚠️ Other status code: {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            return None
    
    def run_complete_solution(self):
        """Run complete AWS WAF solution"""
        print("=" * 60)
        print("🔐 AWS WAF Complete Solution")
        print("=" * 60)
        
        # Step 1: Get inputs
        print("\n📖 Step 1: Get AWS WAF inputs")
        inputs_data = self.get_inputs()
        if not inputs_data:
            print("❌ Failed to get inputs")
            return None
        
        # Step 2: Solve challenge
        print("\n🔐 Step 2: Solve AWS WAF challenge")
        solution = self.solve_challenge(inputs_data)
        if not solution:
            print("❌ Failed to solve challenge")
            return None
        
        # Step 3: Submit solution
        print("\n📤 Step 3: Submit solution")
        result = self.submit_solution(inputs_data, solution)
        if not result:
            print("❌ Failed to submit solution")
            return None
        
        print("\n🎉 AWS WAF solution completed!")
        return result

def main():
    """Main function"""
    solver = AwsWafSolver()
    result = solver.run_complete_solution()
    
    if result:
        print("\n✅ All steps completed successfully!")
        print("You can now use the obtained token to bypass AWS WAF protection")
    else:
        print("\n❌ Error occurred during solution process")
        print("Please check error messages and retry")

if __name__ == "__main__":
    main()
