"""
Quick test to see if DeepSeek-OCR model is working
"""

import ollama
from PIL import Image
from io import BytesIO

print("Testing DeepSeek-OCR model...")

# Load image
img_path = r"E:\Model\90018937344_1_v1_pg1.jpg"
with open(img_path, "rb") as f:
    img_bytes = f.read()

print(f"✓ Loaded image: {len(img_bytes)} bytes")

# Test with simple prompt
try:
    print("\nSending request to Ollama...")
    response = ollama.generate(
        model='deepseek-ocr:3b',
        prompt="What text do you see in this image?",
        images=[img_bytes]
    )
    
    print("\n✓ Response received!")
    print("="*60)
    print(response['response'][:500])  # Print first 500 chars
    print("="*60)
    
except Exception as e:
    print(f"\n❌ Error: {e}")
