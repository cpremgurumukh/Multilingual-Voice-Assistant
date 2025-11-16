"""
Download Piper TTS Voice Models for Multilingual Support
Languages: English, Hindi, Tamil, Telugu
"""

import os
import urllib.request
from pathlib import Path


def download_file(url: str, destination: str):
    """Download file with progress"""
    print(f"📥 Downloading: {Path(destination).name}")
    
    def progress(block_num, block_size, total_size):
        downloaded = block_num * block_size
        percent = min(downloaded * 100 / total_size, 100) if total_size > 0 else 0
        print(f"\r  Progress: {percent:.1f}%", end='', flush=True)
    
    try:
        urllib.request.urlretrieve(url, destination, progress)
        print("\n  ✓ Download complete")
        return True
    except Exception as e:
        print(f"\n  ❌ Download failed: {e}")
        return False


def download_piper_models():
    """Download all Piper TTS models"""
    
    print("=" * 60)
    print("DOWNLOADING PIPER TTS VOICE MODELS")
    print("=" * 60)
    
    # Create models directory
    models_dir = Path("models/piper")
    models_dir.mkdir(parents=True, exist_ok=True)
    
    # Model URLs from Hugging Face
    models = {
        "🇺🇸 English (en_US-amy-low)": {
            "onnx": "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/low/en_US-amy-low.onnx",
            "json": "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/low/en_US-amy-low.onnx.json",
            "onnx_file": "en_US-amy-low.onnx",
            "json_file": "en_US-amy-low.onnx.json",
        },
        "🇮🇳 Hindi (hi_IN-sharma-low)": {
            "onnx": "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/sharma/low/hi_IN-sharma-low.onnx",
            "json": "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/sharma/low/hi_IN-sharma-low.onnx.json",
            "onnx_file": "hi_IN-sharma-low.onnx",
            "json_file": "hi_IN-sharma-low.onnx.json",
        },
        "🇮🇳 Tamil (ta_IN-vasanthi-low)": {
            "onnx": "https://huggingface.co/rhasspy/piper-voices/resolve/main/ta/ta_IN/vasanthi/low/ta_IN-vasanthi-low.onnx",
            "json": "https://huggingface.co/rhasspy/piper-voices/resolve/main/ta/ta_IN/vasanthi/low/ta_IN-vasanthi-low.onnx.json",
            "onnx_file": "ta_IN-vasanthi-low.onnx",
            "json_file": "ta_IN-vasanthi-low.onnx.json",
        },
        "🇮🇳 Telugu (te_IN-ramya-low)": {
            "onnx": "https://huggingface.co/rhasspy/piper-voices/resolve/main/te/te_IN/ramya/low/te_IN-ramya-low.onnx",
            "json": "https://huggingface.co/rhasspy/piper-voices/resolve/main/te/te_IN/ramya/low/te_IN-ramya-low.onnx.json",
            "onnx_file": "te_IN-ramya-low.onnx",
            "json_file": "te_IN-ramya-low.onnx.json",
        },
    }
    
    total_downloaded = 0
    total_skipped = 0
    total_failed = 0
    
    for language, files in models.items():
        print(f"\n{'='*60}")
        print(f"Language: {language}")
        print(f"{'='*60}")
        
        onnx_path = models_dir / files["onnx_file"]
        json_path = models_dir / files["json_file"]
        
        # Download ONNX model
        if onnx_path.exists():
            print(f"  ✓ {files['onnx_file']} already exists (skipping)")
            total_skipped += 1
        else:
            if download_file(files["onnx"], str(onnx_path)):
                total_downloaded += 1
            else:
                total_failed += 1
        
        # Download JSON config
        if json_path.exists():
            print(f"  ✓ {files['json_file']} already exists (skipping)")
            total_skipped += 1
        else:
            if download_file(files["json"], str(json_path)):
                total_downloaded += 1
            else:
                total_failed += 1
    
    print("\n" + "=" * 60)
    print("DOWNLOAD SUMMARY")
    print("=" * 60)
    print(f"✓ Downloaded: {total_downloaded} files")
    print(f"⊘ Skipped: {total_skipped} files (already exist)")
    print(f"❌ Failed: {total_failed} files")
    
    if total_failed == 0:
        print("\n🎉 All models downloaded successfully!")
        print("\nYour assistant now supports:")
        print("  🇺🇸 English")
        print("  🇮🇳 Hindi")
        print("  🇮🇳 Tamil")
        print("  🇮🇳 Telugu")
        print("\nRun the application:")
        print("  python app.py")
    else:
        print("\n⚠️  Some downloads failed. Please check your internet connection.")
        print("You can manually download from:")
        print("  https://huggingface.co/rhasspy/piper-voices")


if __name__ == "__main__":
    download_piper_models()
