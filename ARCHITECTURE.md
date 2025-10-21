# AWS WAF Captcha Auto Solver - Project Architecture

## 🏗️ Overall Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    AWS WAF Captcha Auto Solver                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐    ┌──────────────┐ │
│  │  Model Training │    │  Auto Solving   │    │  Auxiliary   │ │
│  │  (model_train)  │    │     (src)       │    │   (tools)    │ │
│  └─────────────────┘    └─────────────────┘    └──────────────┘ │
│           │                       │                       │     │
│           ▼                       ▼                       ▼     │
│  ┌─────────────────┐    ┌─────────────────┐    ┌──────────────┐ │
│  │  YOLO 11 Train  │    │  Captcha Recog  │    │ Batch Process│ │
│  │  Data Preprocess│    │  Auto Solving   │    │  Perf Test   │ │
│  │  Model Optimize │    │  Token Obtain   │    │  Log Analysis│ │
│  └─────────────────┘    └─────────────────┘    └──────────────┘ │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## 📊 Data Flow Diagram

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ Raw Data    │───▶│ Data Label  │───▶│ Model Train │───▶│ Model Deploy│
│(Captcha Img)│    │(YOLO Format)│    │ (YOLO 11)   │    │ (best.pt)   │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
                                                                    │
                                                                    ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│Get Captcha  │───▶│Image Recog  │───▶│Gen Solution │───▶│Get Token    │
│(WAF Challenge)│   │(YOLO Pred) │    │(Target Sel) │    │(Final Result)│
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

## 🗂️ Detailed Directory Structure

```
aws_waf/
├── 📁 model_train/                    # Model training module
│   ├── 📁 data/                       # Training dataset
│   │   ├── 📁 images/                 # Captcha images (726 files)
│   │   ├── 📁 labels/                 # YOLO format annotation files
│   │   ├── 📄 classes.txt             # Class definition file
│   │   └── 📄 classes_db.db           # Class database
│   ├── 📁 train/                      # Training scripts
│   │   ├── 🐍 train.py                # Main training script
│   │   └── 🐍 simple_yolo_train.py    # Simplified training script
│   ├── 📁 test_data/                  # Test dataset (180 files)
│   ├── 📁 renamed_images/             # Renamed images
│   ├── 📄 README.md                   # Training module documentation
│   └── 📄 requirements.txt            # Training dependencies
│
├── 📁 src/                            # Auto solving module
│   ├── 📁 aws_waf_solver/             # Main solver
│   │   ├── 🐍 aws_waf_autosolve.py    # Integrated auto solver ⭐
│   │   ├── 🐍 batch_predict.py        # Batch prediction tool
│   │   ├── 🐍 continuous_test.py      # Continuous testing tool
│   │   └── 📄 requirements.txt        # Runtime dependencies
│   └── 📁 python/                     # Auxiliary tools and core modules
│       ├── 🐍 aws_waf_complete.py     # Complete solution
│       ├── 🐍 aws_waf_solver.py       # Basic solver
│       ├── 🐍 solve_challenge.py      # Challenge solving tool
│       ├── 🐍 submit_solution.py      # Solution submission tool
│       └── 📁 awswaf/                 # Core modules
│           ├── 🐍 aws.py              # AWS related functions
│           ├── 🐍 crypto_utils.py     # Encryption tools
│           ├── 🐍 fingerprint.py      # Browser fingerprint
│           └── 🐍 verify.py           # Verification tools
│
├── 📄 README.md                       # Main project documentation
├── 📄 ARCHITECTURE.md                 # Architecture documentation
└── 📄 .gitignore                      # Git ignore file
```

## 🔄 Core Workflow

### 1. Model Training Workflow

```mermaid
graph TD
    A[Raw Captcha Images] --> B[Data Labeling]
    B --> C[Dataset Splitting]
    C --> D[YOLO Configuration]
    D --> E[Model Training]
    E --> F[Model Evaluation]
    F --> G[Model Optimization]
    G --> H[Model Deployment]
```

### 2. Auto Solving Workflow

```mermaid
graph TD
    A[Get WAF Challenge] --> B[Parse Captcha Data]
    B --> C[YOLO Model Recognition]
    C --> D[Generate Solution]
    D --> E[Submit Solution]
    E --> F[Get Captcha Voucher]
    F --> G[Get Final Token]
    G --> H[Complete Verification]
```

## 🧩 Core Component Description

### Model Training Module (model_train/)

| Component | Function | Input | Output |
|-----------|----------|-------|--------|
| `train.py` | Main training script | Labeled data | Trained model |
| `data/images/` | Training images | Raw captcha | Preprocessed images |
| `data/labels/` | Annotation files | Manual labels | YOLO format labels |
| `classes.txt` | Class definition | Class names | Class mapping |

### Auto Solving Module (src/)

| Component | Function | Input | Output |
|-----------|----------|-------|--------|
| `aws_waf_autosolve.py` | Integrated solver | WAF endpoint | Access Token |
| `batch_predict.py` | Batch prediction | Image directory | Prediction results |
| `continuous_test.py` | Continuous testing | Test config | Performance report |
| `awswaf/` | Core modules | Various inputs | Processing results |

## 🔧 Technology Stack

### Deep Learning Framework
- **YOLO 11**: Object detection model
- **PyTorch**: Deep learning framework
- **Ultralytics**: YOLO implementation library

### Image Processing
- **OpenCV**: Image processing
- **PIL/Pillow**: Image manipulation
- **NumPy**: Numerical computing

### Network Requests
- **Requests**: HTTP client
- **urllib3**: Low-level network library

### Data Processing
- **Pandas**: Data analysis
- **Matplotlib**: Data visualization
- **Seaborn**: Statistical charts

## 📊 Performance Metrics

### Model Performance
- **Accuracy**: >95% (mAP@0.5)
- **Inference Speed**: <100ms per image
- **Model Size**: ~6MB (YOLO 11n)
- **Supported Classes**: 7 object types

### System Performance
- **Processing Latency**: <5 seconds (complete workflow)
- **Success Rate**: >90% (normal network environment)
- **Concurrency Support**: Multi-threaded processing
- **Memory Usage**: <2GB (during inference)

## 🔒 Security Considerations

### Data Security
- No storage of sensitive captcha data
- Use temporary files for image processing
- Automatic cleanup of intermediate files

### Network Security
- Support for HTTPS connections
- Configurable proxy settings
- Request timeout protection

### Compliance Usage
- For learning and research only
- Comply with relevant laws and regulations
- Not for malicious attacks

## 🚀 Deployment Recommendations

### Development Environment
```bash
# Clone project
git clone <repository-url>
cd aws_waf

# Install dependencies
pip install -r model_train/requirements.txt
pip install -r src/aws_waf_solver/requirements.txt

# Train model
cd model_train/train
python train.py

# Run solver
cd ../../src/aws_waf_solver
python aws_waf_autosolve.py
```

### Production Environment
- Use GPU acceleration for inference
- Configure load balancing
- Monitor system performance
- Regular model updates

## 📈 Scalability

### Horizontal Scaling
- Support for multi-GPU training
- Distributed inference
- Microservices architecture

### Feature Extension
- Support for more captcha types
- Integration of more deep learning models
- Add web interface

### Performance Optimization
- Model quantization
- Inference optimization
- Caching mechanisms

---

**Architecture Design Principles**:
1. **Modularity**: Independent components for easy maintenance
2. **Scalability**: Support for new features and models
3. **High Performance**: Optimized inference and processing speed
4. **Usability**: Simple and easy-to-use interfaces
5. **Maintainability**: Clear code structure and comprehensive documentation
