"""
OCR Studio Launcher - Integration with IDFC Invoice Extraction System
Provides a web-based UI for testing and visualizing the invoice extraction
"""

import subprocess
import sys
import os

def check_dependencies():
    """Check if all required packages are installed"""
    try:
        import streamlit
        import ollama
        from PIL import Image
        print("✓ All dependencies installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("\nPlease install missing packages:")
        print("  pip install -r requirements.txt")
        return False

def check_ollama_service():
    """Check if Ollama service is running"""
    try:
        import ollama
        ollama.list()
        print("✓ Ollama service is running")
        return True
    except Exception as e:
        print("❌ Ollama service not running or not accessible")
        print("\nPlease start Ollama:")
        print("  Windows: Open Ollama from Start Menu or run 'ollama serve'")
        print("  Linux/Mac: Run 'ollama serve' in a separate terminal")
        return False

def check_model():
    """Check if a suitable OCR model is available"""
    try:
        import ollama
        models = ollama.list()
        model_names = [m.model for m in models.models]
        
        # Check for available models (minicpm-v or deepseek-ocr)
        if any('minicpm-v' in name for name in model_names):
            print("✓ MiniCPM-V model found (using minicpm-v:latest)")
            return True
        elif any('deepseek-ocr' in name for name in model_names):
            print("✓ DeepSeek-OCR model found")
            return True
        else:
            print("⚠️  No suitable OCR model found")
            print("\nPlease pull a model:")
            print("  ollama pull minicpm-v")
            return False
    except Exception as e:
        print(f"❌ Error checking model: {e}")
        return False

def launch_studio():
    """Launch the Streamlit OCR Studio"""
    print("\n" + "=" * 60)
    print("🚀 Launching DeepSeek-OCR Pro Studio...")
    print("=" * 60)
    
    # Run streamlit
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", 
        "ocr_studio.py",
        "--server.port=8501",
        "--server.headless=true"
    ])

if __name__ == "__main__":
    print("=" * 60)
    print("OCR Studio - IDFC Invoice Extraction System")
    print("=" * 60)
    print("\nPerforming pre-flight checks...\n")
    
    checks_passed = True
    
    # Run all checks
    if not check_dependencies():
        checks_passed = False
    
    if not check_ollama_service():
        checks_passed = False
    
    if not check_model():
        checks_passed = False
    
    if checks_passed:
        print("\n✅ All checks passed!")
        launch_studio()
    else:
        print("\n❌ Some checks failed. Please resolve the issues above before launching.")
        sys.exit(1)
