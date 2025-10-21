#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
YOLO 11 Training Script
Train AWS WAF captcha classification model using RTX 5070 Ti GPU
"""

import os
import yaml
import shutil
from pathlib import Path

def create_yolo_config():
    """Create YOLO configuration file"""
    
    # Dataset configuration
    data_config = {
        'path': '../data',  # Path relative to training script
        'train': 'images/train',  # Training images directory
        'val': 'images/val',      # Validation images directory
        'test': 'images/test',    # Test images directory
        
        # Class information
        'nc': 7,  # Number of classes
        'names': ['bag', 'bed', 'hat', 'clock', 'curtain', 'bucket', 'chair']  # Class names
    }
    
    # Save dataset configuration
    with open('../data/dataset.yaml', 'w', encoding='utf-8') as f:
        yaml.dump(data_config, f, default_flow_style=False, allow_unicode=True)
    
    print("✅ Dataset configuration file created: ../data/dataset.yaml")
    return data_config

def create_model_config():
    """Create model configuration file"""
    
    # YOLO 11 model configuration
    model_config = {
        'nc': 7,  # Number of classes
        'scales': {
            'n': [0.25, 0.50],      # YOLO 11n
            's': [0.50, 0.75],      # YOLO 11s  
            'm': [0.75, 1.00],      # YOLO 11m
            'l': [1.00, 1.25],      # YOLO 11l
            'x': [1.25, 1.50],      # YOLO 11x
        }
    }
    
    # 保存模型配置
    with open('../configs/model.yaml', 'w', encoding='utf-8') as f:
        yaml.dump(model_config, f, default_flow_style=False, allow_unicode=True)
    
    print("✅ Model configuration file created: ../configs/model.yaml")
    return model_config

def create_training_config():
    """Create training configuration file"""
    
    # Training configuration
    train_config = {
        'task': 'detect',           # Task type: detection
        'mode': 'train',            # Mode: training
        
        # Data configuration
        'data': '../data/dataset.yaml',
        'cfg': '../configs/model.yaml',
        
        # Model configuration
        'model': 'yolo11n.pt',      # Pre-trained model
        'weights': '',               # Custom weights (empty means from scratch)
        
        # Training parameters
        'epochs': 100,              # Number of epochs
        'batch_size': 16,           # Batch size (adjust based on GPU memory)
        'imgsz': 640,               # Image size
        
        # Optimizer configuration
        'lr0': 0.01,                # Initial learning rate
        'lrf': 0.01,                # Final learning rate
        'momentum': 0.937,          # Momentum
        'weight_decay': 0.0005,     # Weight decay
        'warmup_epochs': 3.0,       # Warmup epochs
        'warmup_momentum': 0.8,     # Warmup momentum
        'warmup_bias_lr': 0.1,      # Warmup bias learning rate
        
        # Data augmentation
        'hsv_h': 0.015,             # HSV hue augmentation
        'hsv_s': 0.7,               # HSV saturation augmentation
        'hsv_v': 0.4,               # HSV value augmentation
        'degrees': 0.0,             # Rotation degrees
        'translate': 0.1,            # Translation
        'scale': 0.5,                # Scale
        'shear': 0.0,                # Shear
        'perspective': 0.0,          # Perspective transform
        'flipud': 0.0,               # Vertical flip
        'fliplr': 0.5,               # Horizontal flip
        'mosaic': 1.0,               # Mosaic augmentation
        'mixup': 0.0,                # Mixup augmentation
        'copy_paste': 0.0,           # Copy paste
        
        # Save configuration
        'save_period': 10,           # Save every N epochs
        'save_dir': '../runs/train', # Save directory
        
        # Validation configuration
        'val': True,                 # Enable validation
        'plots': True,               # Generate plots
        
        # Device configuration
        'device': '0',               # GPU device ID (0 means first GPU)
        'workers': 4,                # Data loader worker processes
        
        # Other configuration
        'patience': 50,              # Early stopping patience
        'verbose': True,             # Verbose output
        'seed': 0,                   # Random seed
    }
    
    # Save training configuration
    with open('../configs/train.yaml', 'w', encoding='utf-8') as f:
        yaml.dump(train_config, f, default_flow_style=False, allow_unicode=True)
    
    print("✅ Training configuration file created: ../configs/train.yaml")
    return train_config

def setup_directory_structure():
    """Set up directory structure"""
    
    # Create necessary directories
    directories = [
        '../configs',
        '../runs/train',
        '../runs/val',
        '../runs/detect',
        '../weights',
        '../data/images/train',
        '../data/images/val', 
        '../data/images/test',
        '../data/labels/train',
        '../data/labels/val',
        '../data/labels/test'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"📁 Creating directory: {directory}")

def split_dataset():
    """Split dataset into train/validation/test sets"""
    
    # Source directories
    images_dir = r"...\model_train\data\images"
    labels_dir = r"...\model_train\data\labels"
    
    # Target directories
    train_images = "../data/images/train"
    val_images = "../data/images/val"
    test_images = "../data/images/test"
    
    train_labels = "../data/labels/train"
    val_labels = "../data/labels/val"
    test_labels = "../data/labels/test"
    
    # Get all image files
    image_files = [f for f in os.listdir(images_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    
    # Split ratio: 70% train, 20% validation, 10% test
    total = len(image_files)
    train_count = int(total * 0.7)
    val_count = int(total * 0.2)
    test_count = total - train_count - val_count
    
    print(f"📊 Dataset split:")
    print(f"  Total images: {total}")
    print(f"  Training set: {train_count}")
    print(f"  Validation set: {val_count}")
    print(f"  Test set: {test_count}")
    
    # Split and copy files
    for i, image_file in enumerate(image_files):
        # Corresponding label file
        label_file = os.path.splitext(image_file)[0] + '.txt'
        
        if i < train_count:
            # Training set
            shutil.copy2(os.path.join(images_dir, image_file), os.path.join(train_images, image_file))
            if os.path.exists(os.path.join(labels_dir, label_file)):
                shutil.copy2(os.path.join(labels_dir, label_file), os.path.join(train_labels, label_file))
        elif i < train_count + val_count:
            # Validation set
            shutil.copy2(os.path.join(images_dir, image_file), os.path.join(val_images, image_file))
            if os.path.exists(os.path.join(labels_dir, label_file)):
                shutil.copy2(os.path.join(labels_dir, label_file), os.path.join(val_labels, label_file))
        else:
            # Test set
            shutil.copy2(os.path.join(images_dir, image_file), os.path.join(test_images, image_file))
            if os.path.exists(os.path.join(labels_dir, label_file)):
                shutil.copy2(os.path.join(labels_dir, label_file), os.path.join(test_labels, label_file))
    
    print("✅ Dataset split completed!")

def install_yolo11():
    """Install YOLO 11"""
    
    print("📦 Installing YOLO 11...")
    
    # Installation commands
    install_commands = [
        "pip install ultralytics",
        "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121",
        "pip install opencv-python",
        "pip install pillow",
        "pip install matplotlib",
        "pip install seaborn",
        "pip install pandas",
        "pip install tqdm"
    ]
    
    for cmd in install_commands:
        print(f"Executing: {cmd}")
        os.system(cmd)
    
    print("✅ YOLO 11 installation completed!")

def start_training():
    """Start training"""
    
    print("🚀 Starting YOLO 11 training...")
    
    # Training command
    train_command = "yolo train data=../data/dataset.yaml model=yolo11n.pt epochs=100 imgsz=640 batch=16 device=0"
    
    print(f"Executing training command: {train_command}")
    os.system(train_command)

def main():
    """Main function"""
    print("🎯 YOLO 11 Training System")
    print("=" * 50)
    
    try:
        # 1. Set up directory structure
        print("\n📁 Step 1: Setting up directory structure...")
        setup_directory_structure()
        
        # 2. Split dataset
        print("\n📊 Step 2: Splitting dataset...")
        split_dataset()
        
        # 3. Create configuration files
        print("\n⚙️  Step 3: Creating configuration files...")
        create_yolo_config()
        create_model_config()
        create_training_config()
        
        # 4. Install YOLO 11
        print("\n📦 Step 4: Installing YOLO 11...")
        install_yolo11()
        
        # 5. Start training
        print("\n🎯 Step 5: Starting training...")
        start_training()
        
        print("\n🎉 YOLO 11 training system setup completed!")
        
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
