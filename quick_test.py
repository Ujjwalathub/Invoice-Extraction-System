"""Quick test to verify Ollama and model are working"""
import ollama
from PIL import Image
from io import BytesIO

print("Testing Ollama connection...")

try:
    # Load a small sample image
    img_path = "sample_data/172561841_pg1.png"
    img = Image.open(img_path)
    
    # Resize to very small size for testing
    img = img.resize((512, 512))
    img = img.convert('RGB')
    
    buffer = BytesIO()
    img.save(buffer, format='JPEG', quality=85)
    img_bytes = buffer.getvalue()
    
    print(f"Image loaded: {len(img_bytes)} bytes")
    print("Sending to model...")
    
    response = ollama.generate(
        model='minicpm-v',
        prompt="What do you see in this image?",
        images=[img_bytes],
        options={'temperature': 0.1}
    )
    
    print("\n✓ SUCCESS!")
    print("="*60)
    print(response['response'][:300])
    print("="*60)
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
