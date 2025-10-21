#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
YOLO模型测试和图片重命名脚本
使用训练好的模型识别图片，并根据识别结果重命名文件
"""

import os
import shutil
from pathlib import Path
from ultralytics import YOLO
import time

def load_model():
    """加载训练好的模型"""
    print("🔍 Loading trained YOLO model...")
    
    model_path = r"runs\detect\train\weights\best.pt"
    
    if not os.path.exists(model_path):
        print(f"❌ Model file does not exist: {model_path}")
        print("Please ensure training is completed or check model path")
        return None
    
    try:
        model = YOLO(model_path)
        print("✅ Model loaded successfully!")
        print(f"📊 Model path: {model_path}")
        return model
    except Exception as e:
        print(f"❌ Model loading failed: {e}")
        return None

def get_class_names():
    """获取类别名称列表"""
    return ['bag', 'bed', 'hat', 'clock', 'curtain', 'bucket', 'chair']

def predict_and_rename_images(model, test_dir, output_dir):
    """预测图片并重命名"""
    print(f"\n🎯 Starting to recognize and rename images...")
    print(f"📁 Test directory: {test_dir}")
    print(f"📁 Output directory: {output_dir}")
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 获取所有图片文件
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
    image_files = []
    
    for file in os.listdir(test_dir):
        if any(file.lower().endswith(ext) for ext in image_extensions):
            image_files.append(file)
    
    print(f"📸 Found {len(image_files)} images")
    
    if len(image_files) == 0:
        print("❌ No image files found")
        return
    
    # 类别计数器
    class_counters = {class_name: 0 for class_name in get_class_names()}
    
    # 处理每张图片
    for i, image_file in enumerate(image_files):
        image_path = os.path.join(test_dir, image_file)
        print(f"\n🔄 Processing image {i+1}/{len(image_files)}: {image_file}")
        
        try:
            # 使用模型预测
            results = model(image_path)
            
            if len(results) > 0 and len(results[0].boxes) > 0:
                # 获取预测结果
                result = results[0]
                boxes = result.boxes
                
                # 获取最高置信度的预测
                if len(boxes) > 0:
                    # 获取类别和置信度
                    class_id = int(boxes.cls[0].item())
                    confidence = float(boxes.conf[0].item())
                    class_name = get_class_names()[class_id]
                    
                    print(f"  🎯 Recognition result: {class_name} (confidence: {confidence:.3f})")
                    
                    # 更新计数器
                    class_counters[class_name] += 1
                    new_filename = f"{class_name}_{class_counters[class_name]}{Path(image_file).suffix}"
                    
                    # 复制并重命名文件
                    output_path = os.path.join(output_dir, new_filename)
                    shutil.copy2(image_path, output_path)
                    
                    print(f"  ✅ Renamed: {image_file} → {new_filename}")
                    print(f"  📁 Saved to: {output_path}")
                    
                else:
                    print(f"  ❌ No objects detected")
                    # 保存为unknown类别
                    class_counters['unknown'] = class_counters.get('unknown', 0) + 1
                    new_filename = f"unknown_{class_counters['unknown']}{Path(image_file).suffix}"
                    output_path = os.path.join(output_dir, new_filename)
                    shutil.copy2(image_path, output_path)
                    print(f"  ❓ Saved as: {new_filename}")
            else:
                print(f"  ❌ Prediction failed or no objects detected")
                # 保存为unknown类别
                class_counters['unknown'] = class_counters.get('unknown', 0) + 1
                new_filename = f"unknown_{class_counters['unknown']}{Path(image_file).suffix}"
                output_path = os.path.join(output_dir, new_filename)
                shutil.copy2(image_path, output_path)
                print(f"  ❓ Saved as: {new_filename}")
                
        except Exception as e:
            print(f"  ❌ Processing failed: {e}")
            # 保存为error类别
            class_counters['error'] = class_counters.get('error', 0) + 1
            new_filename = f"error_{class_counters['error']}{Path(image_file).suffix}"
            output_path = os.path.join(output_dir, new_filename)
            shutil.copy2(image_path, output_path)
            print(f"  💥 Saved as: {new_filename}")
    
    # 显示统计结果
    print(f"\n📊 Recognition results statistics:")
    print("=" * 40)
    
    total_processed = 0
    for class_name, count in class_counters.items():
        if count > 0:
            print(f"  {class_name}: {count} images")
            total_processed += count
    
    print(f"  Total: {total_processed} images")
    print(f"✅ All images processed!")
    print(f"📁 Results saved to: {output_dir}")

def main():
    """主函数"""
    print("🎯 YOLO Model Testing and Image Renaming Tool")
    print("=" * 50)
    
    # 测试目录
    test_dir = r"...\model_train\test_data"
    output_dir = r"...\model_train\renamed_images"
    
    # 检查测试目录
    if not os.path.exists(test_dir):
        print(f"❌ Test directory does not exist: {test_dir}")
        print("Please ensure test directory exists and contains image files")
        return
    
    print(f"📁 Test directory: {test_dir}")
    
    # 加载模型
    model = load_model()
    if model is None:
        return
    
    # 显示模型信息
    print(f"\n📋 Model information:")
    print(f"  Number of classes: {len(get_class_names())}")
    print(f"  Class list: {', '.join(get_class_names())}")
    
    # 开始预测和重命名
    start_time = time.time()
    predict_and_rename_images(model, test_dir, output_dir)
    end_time = time.time()
    
    print(f"\n⏱️  Total time: {end_time - start_time:.2f} seconds")
    print(f"🎉 Test completed!")

if __name__ == "__main__":
    main()
