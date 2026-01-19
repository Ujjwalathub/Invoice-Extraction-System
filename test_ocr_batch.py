"""
Batch test script for OCR processing on sample images
"""

import os
import json
import ollama
from PIL import Image
import io
from pathlib import Path

def get_available_model():
    """Get the first available vision model from Ollama"""
    try:
        response = ollama.list()
        
        # Extract model names from the response
        if hasattr(response, 'models'):
            models = response.models
        else:
            models = response.get('models', [])
        
        if not models:
            return None
        
        # Get list of model names
        available_models = []
        for m in models:
            if hasattr(m, 'model'):
                available_models.append(m.model)
            elif isinstance(m, dict) and 'model' in m:
                available_models.append(m['model'])
        
        if not available_models:
            return None
        
        print(f"Available models: {available_models}")
        
        # Prefer deepseek-ocr, but use any available vision model
        vision_models = ['deepseek-ocr', 'minicpm-v', 'llava', 'moondream']
        for vm in vision_models:
            for model in available_models:
                if vm in model.lower():
                    return model
        
        # If no specific vision model, use the first available
        return available_models[0]
    except Exception as e:
        print(f"Error getting models: {e}")
        import traceback
        traceback.print_exc()
        return None

def process_image(image_path, model_name, prompt="Convert the document to markdown. Extract all text and maintain structure."):
    """Process a single image with Ollama OCR"""
    try:
        # Load image
        image = Image.open(image_path)
        
        # Convert to bytes
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format=image.format or 'PNG')
        img_bytes = img_byte_arr.getvalue()
        
        # Process with Ollama
        response = ollama.chat(
            model=model_name,
            messages=[{
                'role': 'user',
                'content': prompt,
                'images': [img_bytes]
            }],
            options={
                'temperature': 0.1,
                'top_p': 0.9,
                'num_ctx': 8192
            }
        )
        
        return {
            'status': 'success',
            'content': response['message']['content']
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }

def main():
    """Main batch processing function"""
    sample_data_path = Path('sample_data')
    
    if not sample_data_path.exists():
        print("❌ sample_data folder not found!")
        return
    
    # Get available model
    model_name = get_available_model()
    if not model_name:
        print("❌ No vision model found! Please pull a model like:")
        print("   ollama pull deepseek-ocr")
        print("   ollama pull minicpm-v")
        print("   ollama pull llava")
        return
    
    print(f"Using model: {model_name}")
    print("=" * 60)
    
    # Find all image files
    image_files = list(sample_data_path.glob('*.png')) + \
                  list(sample_data_path.glob('*.jpg')) + \
                  list(sample_data_path.glob('*.jpeg'))
    
    if not image_files:
        print("❌ No image files found in sample_data folder!")
        return
    
    print(f"✓ Found {len(image_files)} images")
    print("=" * 60)
    
    results = {}
    
    for idx, image_file in enumerate(image_files, 1):
        print(f"\n[{idx}/{len(image_files)}] Processing: {image_file.name}")
        print("-" * 60)
        
        result = process_image(str(image_file), model_name)
        results[image_file.name] = result
        
        if result['status'] == 'success':
            print(f"✓ Success!")
            content = result['content']
            if len(content) > 300:
                print(f"Output preview (first 300 chars):\n{content[:300]}...\n")
            else:
                print(f"Output:\n{content}\n")
        else:
            print(f"❌ Error: {result['error']}")
    
    # Save results
    print("\n" + "=" * 60)
    print("Saving results...")
    
    output_file = 'ocr_batch_results.json'
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"✓ Results saved to {output_file}")
    
    # Summary
    successful = sum(1 for r in results.values() if r['status'] == 'success')
    print(f"\n✓ Summary: {successful}/{len(results)} images processed successfully")

if __name__ == '__main__':
    main()
