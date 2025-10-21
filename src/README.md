# AWS WAF Auto Solver

Complete solution for automatically recognizing and solving AWS WAF captchas using trained YOLO models to obtain access tokens.

## 🎯 Function Overview

- ✅ Automatic AWS WAF captcha challenge retrieval
- ✅ YOLO model-based target object recognition
- ✅ Automatic solution submission and captcha voucher acquisition
- ✅ Automatic final access token retrieval
- ✅ Support for batch processing and continuous testing

## 📁 Directory Structure

```
src/
├── aws_waf_solver/          # Main solver module
│   ├── aws_waf_autosolve.py # Integrated auto solver (recommended)
│   ├── batch_predict.py     # Batch prediction tool
│   ├── continuous_test.py   # Continuous testing tool
│   └── requirements.txt     # Runtime dependencies
└── python/                  # Auxiliary tools and core modules
    ├── aws_waf_complete.py  # Complete solution
    ├── aws_waf_solver.py    # Basic solver
    ├── solve_challenge.py   # Challenge solving tool
    ├── submit_solution.py   # Solution submission tool
    └── awswaf/              # Core modules
        ├── aws.py           # AWS related functions
        ├── crypto_utils.py  # Encryption tools
        ├── fingerprint.py   # Browser fingerprint
        └── verify.py        # Verification tools
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd aws_waf_solver
pip install -r requirements.txt
```

### 2. Configure Model Path

Edit model path in `aws_waf_autosolve.py`:

```python
# Update to your model path
model_path = r"path/to/your/trained/model/best.pt"
```

### 3. Run Auto Solver

```bash
python aws_waf_autosolve.py
```

## 🔧 Main Module Description

### aws_waf_autosolve.py (Recommended)

Integrated auto solver containing complete captcha solving workflow:

```python
from aws_waf_autosolve import AWSCaptchaAutoSolver

# Create solver instance
solver = AWSCaptchaAutoSolver()

# Run complete workflow
endpoint_url = "https://your-waf-endpoint.com/problem"
success = solver.run_full_workflow(endpoint_url)

if success:
    print(f"Captcha Voucher: {solver.captcha_voucher}")
    print(f"Final Token: {solver.final_token}")
```

**Main Functions**:
- Automatic loading of trained YOLO model
- Captcha challenge data retrieval
- Target object recognition and solution generation
- Solution submission and captcha voucher acquisition
- Final access token retrieval

### batch_predict.py

Batch prediction tool for testing model performance:

```python
# Batch predict test images
python batch_predict.py --input_dir test_images/ --output_dir results/
```

### continuous_test.py

Continuous testing tool for long-term stability testing:

```python
# Run 100 consecutive tests
python continuous_test.py --iterations 100 --interval 30
```

## ⚙️ Configuration

### Model Configuration

```python
class_names = ['bag', 'bed', 'hat', 'clock', 'curtain', 'bucket', 'chair']
confidence_threshold = 0.5  # Confidence threshold
```

### Network Configuration

```python
# Request timeout setting
timeout = 30

# Retry setting
max_retries = 3

# Proxy setting (optional)
proxies = {
    'http': None,
    'https': None
}
```

### API Configuration

```python
# Hardcoded API Key (replace with yours)
FIXED_API_KEY = "your-api-key-here"

# Target domain
domain = "www.cityline.com"
```

## 📊 Usage Examples

### Basic Usage

```python
from aws_waf_autosolve import AWSCaptchaAutoSolver

# Create solver
solver = AWSCaptchaAutoSolver()

# Check if model loaded successfully
if solver.model is None:
    print("Model loading failed, please check path")
    exit(1)

# Run complete workflow
endpoint = "https://your-endpoint.com/problem"
success = solver.run_full_workflow(endpoint)
```

### Step-by-step Execution

```python
# Step 1: Get captcha
if solver.get_captcha_challenge(endpoint):
    print("Captcha obtained successfully")
    
    # Step 2: Auto solve
    if solver.submit_solution():
        print("Solution submitted successfully")
        
        # Step 3: Get token
        if solver.get_final_token():
            print("Token obtained successfully")
```

### Batch Processing

```python
# Process multiple endpoints
endpoints = [
    "https://endpoint1.com/problem",
    "https://endpoint2.com/problem",
    "https://endpoint3.com/problem"
]

for endpoint in endpoints:
    solver = AWSCaptchaAutoSolver()
    success = solver.run_full_workflow(endpoint)
    print(f"Endpoint {endpoint}: {'Success' if success else 'Failed'}")
```

## 🧪 Testing and Debugging

### Model Testing

```python
# Test model recognition capability
solver.test_with_sample_images()

# Test network connection
solver.test_network_connection()
```

### Debug Mode

```python
# Enable detailed logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Run solver
solver.run_full_workflow(endpoint)
```

## 📈 Performance Optimization

### Model Optimization

1. **Use Faster Models**:
   ```python
   # Use YOLO 11n (fastest)
   model_path = "yolo11n.pt"
   ```

2. **Adjust Confidence Threshold**:
   ```python
   # Increase threshold to reduce false positives
   confidence_threshold = 0.7
   ```

### Network Optimization

1. **Connection Pool**:
   ```python
   # Use connection pool for efficiency
   session = requests.Session()
   ```

2. **Concurrent Processing**:
   ```python
   # Use multi-threading for multiple requests
   from concurrent.futures import ThreadPoolExecutor
   ```
