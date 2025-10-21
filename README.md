# AWS WAF Captcha Auto Solver

A YOLO deep learning model-based AWS WAF captcha automatic recognition and solving system that can automatically identify target objects in 9-grid captchas and obtain access tokens.

## 🎯 Project Overview

This project consists of two main components:
- **Model Training** (`model_train/`): Train AWS WAF captcha recognition model using YOLO 11
- **Auto Solving** (`src/`): Integrate trained model to automatically solve captchas and obtain tokens

## 🏗️ Project Architecture

```
aws_waf/
├── model_train/              # YOLO model training module
│   ├── data/                 # Training dataset
│   │   ├── images/          # Captcha images
│   │   ├── labels/          # Annotation files
│   │   └── classes.txt      # Class definitions
│   ├── train/               # Training scripts
│   │   ├── train.py         # Main training script
│   │   └── simple_yolo_train.py
│   ├── test_data/           # Test data
│   └── requirements.txt     # Training dependencies
├── src/                     # AWS WAF solving module
│   ├── aws_waf_solver/      # Main solver
│   │   ├── aws_waf_autosolve.py  # Integrated auto solver
│   │   ├── batch_predict.py      # Batch prediction
│   │   └── requirements.txt      # Runtime dependencies
│   └── python/              # Auxiliary tools
│       ├── aws_waf_complete.py   # Complete solution
│       └── awswaf/               # Core modules
└── README.md               # Project documentation
```

## 🚀 Features

### Model Training Module
- ✅ Support for latest YOLO 11 version
- ✅ Automatic dataset splitting (train/validation/test)
- ✅ Support for 7 object categories: bag, bed, hat, clock, curtain, bucket, chair
- ✅ GPU-accelerated training (CUDA support)
- ✅ Automatic training parameter configuration

### Auto Solving Module
- ✅ Automatic AWS WAF captcha challenge retrieval
- ✅ YOLO model-based automatic target object recognition
- ✅ Automatic solution submission and captcha voucher acquisition
- ✅ Automatic final access token retrieval
- ✅ Support for batch processing and continuous testing

## 📋 Supported Captcha Types

| Category | Chinese Name | English ID |
|----------|--------------|------------|
| 包   | 袋子、手提包 | bag |
| 床   | 床铺 | bed |
| 帽子 | 帽 | hat |
| 时钟 | 钟、表 | clock |
| 窗帘 | 帘子 | curtain |
| 桶   | 水桶 | bucket |
| 椅子 | 凳 | chair |

## 🛠️ Installation and Usage

### Requirements
- Python 3.8+
- CUDA 12.1+ (for GPU training)
- 8GB+ GPU memory (recommended)

### 1. Model Training

```bash
cd model_train
pip install -r requirements.txt
cd train
python train.py
```

### 2. Auto Solving

```bash
cd src/aws_waf_solver
pip install -r requirements.txt
python aws_waf_autosolve.py
```

## 📊 Model Performance

- **Accuracy**: >95% (on test set)
- **Inference Speed**: <100ms per image
- **Supported Resolution**: 640x640
- **Model Size**: ~6MB (YOLO 11n)

## 🔧 Configuration

### Training Configuration
- Epochs: 100
- Batch Size: 16 (adjustable based on GPU memory)
- Learning Rate: 0.01
- Image Size: 640x640

### Solving Configuration
- Confidence Threshold: 0.5
- Timeout: 30 seconds
- Retry Count: 3 times

## 📝 Usage Example

```python
from aws_waf_autosolve import AWSCaptchaAutoSolver

# Create solver instance
solver = AWSCaptchaAutoSolver()

# Run complete solving workflow
endpoint_url = "https://your-waf-endpoint.com/problem"
success = solver.run_full_workflow(endpoint_url)

if success:
    print(f"Token: {solver.final_token}")
```

## ⚠️ Important Notes

1. **Network Connection**: Ensure access to AWS WAF endpoints
2. **Model Path**: Update model path after training completion
3. **API Key**: Valid AWS WAF API key required
4. **Legal Compliance**: For learning and research purposes only

## 🤝 Contributing

Welcome to submit Issues and Pull Requests to improve the project!

## 📄 License

This project is for learning and research purposes only. Please comply with relevant laws and regulations.

## 🔗 Related Links

- [YOLO 11 Official Documentation](https://docs.ultralytics.com/)
- [AWS WAF Documentation](https://docs.aws.amazon.com/waf/)
- [PyTorch Installation Guide](https://pytorch.org/get-started/locally/)

---

**Disclaimer**: This project is for technical learning and research purposes only. Users are responsible for their own usage risks and must comply with relevant laws and regulations.
