"""
Run script for the Multi-Channel Voice Assistant
Provides easy startup with various options
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path


def check_ollama():
    """Check if Ollama is running"""
    try:
        import requests
        response = requests.get("http://localhost:11434/api/version", timeout=2)
        if response.status_code == 200:
            print("✓ Ollama is running")
            return True
    except Exception:
        pass
    
    print("✗ Ollama is not running")
    print("  Please start Ollama: 'ollama serve'")
    return False


def check_ffmpeg():
    """Check if FFmpeg is installed"""
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            timeout=5
        )
        if result.returncode == 0:
            print("✓ FFmpeg is installed")
            return True
    except Exception:
        pass
    
    print("✗ FFmpeg is not installed")
    print("  Please install FFmpeg: https://ffmpeg.org/download.html")
    return False


def check_dependencies():
    """Check if Python dependencies are installed"""
    try:
        import fastapi
        import uvicorn
        import TTS
        import faster_whisper
        print("✓ Python dependencies installed")
        return True
    except ImportError as e:
        print(f"✗ Missing Python dependencies: {e}")
        print("  Please run: pip install -r requirements.txt")
        return False


def create_env_file():
    """Create .env file from example if it doesn't exist"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        print("Creating .env file from example...")
        env_example.read_text()
        # Note: .env.example might be ignored, so we'll create a minimal one
        with open(".env", "w") as f:
            f.write("# Auto-generated .env file\n")
            f.write("OLLAMA_BASE=http://localhost:11434\n")
            f.write("OLLAMA_MODEL=llama3\n")
            f.write("TELEGRAM_ENABLED=True\n")
            f.write("TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN_HERE\n")
            f.write("WEB_ENABLED=True\n")
            f.write("WEB_PORT=8000\n")
        print("✓ Created .env file - please edit it with your credentials")


def run_web_only():
    """Run only web interface"""
    print("\n🚀 Starting Web Interface Only...")
    print("Access at: http://localhost:8000\n")
    
    os.environ["TELEGRAM_ENABLED"] = "False"
    os.environ["FB_ENABLED"] = "False"
    
    subprocess.run([sys.executable, "app.py"])


def run_telegram_only():
    """Run only Telegram bot"""
    print("\n🚀 Starting Telegram Bot Only...")
    
    os.environ["WEB_ENABLED"] = "False"
    os.environ["FB_ENABLED"] = "False"
    os.environ["TELEGRAM_ENABLED"] = "True"
    
    subprocess.run([sys.executable, "app.py"])


def run_all():
    """Run all channels"""
    print("\n🚀 Starting All Channels...")
    print("Web Interface: http://localhost:8000")
    print("Telegram: Enabled")
    print("Facebook: Check configuration\n")
    
    subprocess.run([sys.executable, "app.py"])


def run_docker():
    """Run with Docker Compose"""
    print("\n🐳 Starting with Docker Compose...")
    subprocess.run(["docker-compose", "up", "--build"])


def main():
    parser = argparse.ArgumentParser(
        description="Multi-Channel Voice Assistant Runner"
    )
    parser.add_argument(
        "--mode",
        choices=["all", "web", "telegram", "docker"],
        default="all",
        help="Run mode (default: all)"
    )
    parser.add_argument(
        "--skip-checks",
        action="store_true",
        help="Skip dependency checks"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Multi-Channel Voice Assistant")
    print("=" * 60)
    
    if not args.skip_checks:
        print("\nPerforming system checks...")
        checks_passed = True
        
        if not check_ffmpeg():
            checks_passed = False
        
        if not check_ollama():
            checks_passed = False
        
        if not check_dependencies():
            checks_passed = False
        
        if not checks_passed:
            print("\n⚠️  Some checks failed. Fix issues above or use --skip-checks")
            sys.exit(1)
        
        print("\n✓ All checks passed!")
    
    # Create .env file if needed
    create_env_file()
    
    # Run based on mode
    if args.mode == "docker":
        run_docker()
    elif args.mode == "web":
        run_web_only()
    elif args.mode == "telegram":
        run_telegram_only()
    else:
        run_all()


if __name__ == "__main__":
    main()
