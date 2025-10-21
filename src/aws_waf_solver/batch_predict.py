#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Batch Image Recognition Script - Specifically for Go Program Calls
Input: Multiple images' base64 data
Output: JSON format recognition results
"""

import os
import sys
import json
import base64
import io
from PIL import Image
from ultralytics import YOLO
import tempfile

def load_model():
    """Load YOLO model"""
    try:
        # Model path
        model_path = r"...\train\weights\best.pt"
        
        if not os.path.exists(model_path):
            return None, f"Model file does not exist: {model_path}"
        
        # Output model loading info to stderr to avoid polluting stdout
        print("Loading YOLO model...", file=sys.stderr)
        model = YOLO(model_path)
        print("Model loaded successfully", file=sys.stderr)
        return model, None
    except Exception as e:
        return None, f"Model loading failed: {str(e)}"

def predict_image_batch(model, images_base64, target_class):
    """Batch image recognition"""
    if model is None:
        return {"error": "Model not loaded"}
    
    try:
        class_names = ['bag', 'bed', 'hat', 'clock', 'curtain', 'bucket', 'chair']
        results = []
        
        for i, img_base64 in enumerate(images_base64):
            try:
                # Decode base64 data
                image_data = base64.b64decode(img_base64)
                image = Image.open(io.BytesIO(image_data))
                
                # Save as temporary file
                with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_file:
                    temp_path = temp_file.name
                    image.save(temp_path)
                
                try:
                    # Predict
                    predictions = model(temp_path)
                    
                    if predictions and len(predictions[0].boxes) > 0:
                        # Get prediction results
                        pred = predictions[0]
                        boxes = pred.boxes
                        
                        if len(boxes) > 0:
                            class_id = int(boxes.cls[0].item())
                            confidence = float(boxes.conf[0].item())
                            class_name = class_names[class_id]
                            
                            # Check if matches target class
                            is_target = class_name == target_class and confidence > 0.5
                            
                            results.append({
                                "index": i,
                                "class_name": class_name,
                                "confidence": confidence,
                                "is_target": is_target,
                                "success": True
                            })
                        else:
                            results.append({
                                "index": i,
                                "class_name": "unknown",
                                "confidence": 0.0,
                                "is_target": False,
                                "success": False
                            })
                    else:
                        results.append({
                            "index": i,
                            "class_name": "unknown",
                            "confidence": 0.0,
                            "is_target": False,
                            "success": False
                        })
                
                finally:
                    # Delete temporary file
                    if os.path.exists(temp_path):
                        os.unlink(temp_path)
                        
            except Exception as e:
                results.append({
                    "index": i,
                    "class_name": "error",
                    "confidence": 0.0,
                    "is_target": False,
                    "success": False,
                    "error": str(e)
                })
        
        # Find image indices that match target class
        target_indices = [r["index"] for r in results if r.get("is_target", False)]
        
        return {
            "success": True,
            "target_class": target_class,
            "target_indices": target_indices,
            "results": results,
            "total_images": len(images_base64),
            "matched_count": len(target_indices)
        }
        
    except Exception as e:
        return {"error": f"Batch recognition failed: {str(e)}"}

def main():
    """Main function - Read JSON input from stdin, output JSON results"""
    try:
        # Read input from stdin
        input_data = sys.stdin.read().strip()
        
        if not input_data:
            print(json.dumps({"error": "No input data"}))
            return
        
        # Parse input
        try:
            data = json.loads(input_data)
            images_base64 = data.get("images", [])
            target_class = data.get("target_class", "hat")
        except json.JSONDecodeError as e:
            print(json.dumps({"error": f"JSON parsing failed: {str(e)}"}))
            return
        
        if not images_base64:
            print(json.dumps({"error": "No image data"}))
            return
        
        # Load model
        print(f"Processing {len(images_base64)} images for target class: {target_class}", file=sys.stderr)
        model, error = load_model()
        if error:
            print(json.dumps({"error": error}))
            return
        
        # Batch recognition
        result = predict_image_batch(model, images_base64, target_class)
        
        # Output JSON results to stdout
        print(json.dumps(result, ensure_ascii=False))
        
    except Exception as e:
        print(json.dumps({"error": f"Program execution failed: {str(e)}"}))

if __name__ == "__main__":
    main()
