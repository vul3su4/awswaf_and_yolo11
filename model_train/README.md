# AWS WAF Captcha Recognition Model Training

Train AWS WAF captcha recognition model using YOLO 11 deep learning framework, supporting automatic recognition of 7 object categories.

## 🎯 Training Objectives

Train a deep learning model that can accurately recognize target objects in AWS WAF 9-grid captchas, supporting the following categories:

- **包 (bag)**: 袋子、手提包
- **床 (bed)**: 床铺
- **帽子 (hat)**: 帽
- **时钟 (clock)**: 钟、表
- **窗帘 (curtain)**: 帘子
- **桶 (bucket)**: 水桶
- **椅子 (chair)**: 凳

## 📊 Dataset Information

- **Total Images**: 726 files
- **Annotation Format**: YOLO format (.txt)
- **Image Format**: JPG
- **Resolution**: Various sizes (unified to 640x640 during training)

### Dataset Structure
```
data/
├── images/           # Original images
├── labels/           # Annotation files
├── classes.txt       # Class definitions
└── classes_db.db     # Class database
```

## 🚀 Quick Start

### 1. Environment Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Verify CUDA environment (optional, for GPU acceleration)
python -c "import torch; print(torch.cuda.is_available())"
```

### 2. Data Preparation

Ensure dataset is correctly placed in `data/` directory:
- Image files in `data/images/`
- Annotation files in `data/labels/`
- Class file `data/classes.txt`

### 3. Start Training

```bash
cd train
python train.py
```

Or use simplified version:
```bash
python simple_yolo_train.py
```

## ⚙️ Training Configuration

### Model Configuration
- **Base Model**: YOLO 11n (lightweight)
- **Input Size**: 640x640
- **Number of Classes**: 7
- **Anchors**: Auto-generated

### Training Parameters
- **Training Epochs**: 100 epochs
- **Batch Size**: 16 (adjustable based on GPU memory)
- **Learning Rate**: 0.01
- **Optimizer**: AdamW
- **Early Stopping**: 50 epochs patience

### Data Augmentation
- **HSV Enhancement**: Hue±0.015, Saturation±0.7, Value±0.4
- **Geometric Transformations**: Translation±0.1, Scale±0.5
- **Flipping**: Horizontal flip 50% probability
- **Mosaic**: 100% probability

## 📈 Training Monitoring

Training process will generate the following files:
- `runs/train/weights/best.pt` - Best model weights
- `runs/train/weights/last.pt` - Latest model weights
- `runs/train/results.png` - Training curve chart
- `runs/train/confusion_matrix.png` - Confusion matrix

## 🧪 Model Testing

### Single Image Testing
```python
from ultralytics import YOLO

# Load trained model
model = YOLO('runs/train/weights/best.pt')

# Predict single image
results = model('test_image.jpg')
results[0].show()  # Display results
```

### Batch Testing
```python
# Test entire test set
results = model('data/images/test/')
```

## 📊 Performance Metrics

After training completion, model performance on test set:

| Metric | Value |
|--------|-------|
| mAP@0.5 | >0.95 |
| mAP@0.5:0.95 | >0.85 |
| Inference Speed | <100ms |
| Model Size | ~6MB |

## 🔧 Advanced Configuration

### Custom Training Parameters

Edit configuration in `train/train.py`:

```python
train_config = {
    'epochs': 200,           # Increase training epochs
    'batch_size': 32,        # Adjust batch size
    'imgsz': 1280,          # Use higher resolution
    'lr0': 0.005,           # Reduce learning rate
    'patience': 100,        # Increase early stopping patience
}
```

### Using Different YOLO Models

```python
# YOLO 11s (more accurate)
'model': 'yolo11s.pt'

# YOLO 11m (balanced)
'model': 'yolo11m.pt'

# YOLO 11l (high precision)
'model': 'yolo11l.pt'
```

## 🐛 Troubleshooting

### Common Issues

1. **CUDA Out of Memory**
   ```bash
   # Reduce batch size
   'batch_size': 8
   ```

2. **Slow Training Speed**
   ```bash
   # Check GPU usage
   nvidia-smi
   
   # Increase worker processes
   'workers': 8
   ```

3. **Model Not Converging**
   ```bash
   # Reduce learning rate
   'lr0': 0.001
   
   # Increase warmup epochs
   'warmup_epochs': 10
   ```

### Log Analysis

Training logs are saved in `runs/train/` directory, including:
- Training loss curves
- Validation metric changes
- Learning rate scheduling
- Data augmentation effects

## 📝 Data Annotation

If you need to add new training data:

1. Place images in `data/images/`
2. Use annotation tools (such as LabelImg) to create YOLO format annotations
3. Place annotation files in `data/labels/`
4. Update `data/classes.txt` (if new categories)

## 🔄 Model Update

After training completion, copy best model to solver:

```bash
# Copy model to solver directory
cp runs/train/weights/best.pt ../src/aws_waf_solver/models/

# Update model path in solver
# Edit model_path in aws_waf_autosolve.py
```

## 📚 References

- [YOLO 11 Official Documentation](https://docs.ultralytics.com/)
- [Ultralytics GitHub](https://github.com/ultralytics/ultralytics)
- [YOLO Annotation Format Guide](https://roboflow.com/formats/yolo-darknet-txt)
- [PyTorch Training Best Practices](https://pytorch.org/tutorials/beginner/introyt/trainingyt.html)

---

**Note**: Training process may take hours to days, depending on hardware configuration and dataset size. GPU training is recommended for optimal performance.
