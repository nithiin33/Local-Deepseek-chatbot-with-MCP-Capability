#!/usr/bin/env python3
"""
Setup and Dependency Checker for Local Chatbot
Checks all dependencies and provides installation guidance
"""

import sys
import subprocess
import importlib.util
from pathlib import Path


def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  ✗ Python {version.major}.{version.minor}.{version.micro} (need 3.8+)")
        return False


def check_package(package_name, import_name=None):
    """Check if a Python package is installed"""
    if import_name is None:
        import_name = package_name
    
    spec = importlib.util.find_spec(import_name)
    return spec is not None


def check_ollama():
    """Check if Ollama is installed and accessible"""
    print("\nChecking Ollama...")
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print("  ✓ Ollama is installed and running")
            
            # Check for DeepSeek-R1 model
            if "deepseek-r1" in result.stdout.lower():
                print("  ✓ DeepSeek-R1 model found")
                return True, True
            else:
                print("  ⚠ DeepSeek-R1 model not found")
                print("    Install with: ollama pull deepseek-r1")
                return True, False
        else:
            print("  ✗ Ollama command failed")
            return False, False
    except FileNotFoundError:
        print("  ✗ Ollama not installed")
        print("    Install from: https://ollama.ai")
        return False, False
    except Exception as e:
        print(f"  ✗ Error checking Ollama: {e}")
        return False, False


def check_ffmpeg():
    """Check if FFmpeg is installed"""
    print("\nChecking FFmpeg (for voice features)...")
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print("  ✓ FFmpeg is installed")
            return True
        else:
            print("  ✗ FFmpeg command failed")
            return False
    except FileNotFoundError:
        print("  ⚠ FFmpeg not found (optional, needed for voice)")
        print("    Ubuntu/Debian: sudo apt-get install ffmpeg")
        print("    macOS: brew install ffmpeg")
        print("    Windows: download from ffmpeg.org")
        return False
    except Exception as e:
        print(f"  ✗ Error checking FFmpeg: {e}")
        return False


def check_dependencies():
    """Check all dependencies"""
    print("\n" + "="*60)
    print("Dependency Check")
    print("="*60)
    
    results = {
        "core": {},
        "optional": {},
        "tools": {},
        "voice": {}
    }
    
    # Core dependencies
    print("\nCore Dependencies:")
    results["core"]["python"] = check_python_version()
    results["core"]["ollama_lib"] = check_package("ollama")
    print(f"  {'✓' if results['core']['ollama_lib'] else '✗'} ollama library")
    
    # Check Ollama installation
    ollama_installed, model_installed = check_ollama()
    results["core"]["ollama"] = ollama_installed
    results["core"]["deepseek_r1"] = model_installed
    
    # Optional: Web UI
    print("\nWeb Interface (Optional):")
    results["optional"]["streamlit"] = check_package("streamlit")
    print(f"  {'✓' if results['optional']['streamlit'] else '✗'} streamlit")
    
    # Optional: Tools
    print("\nMCP Tools (Optional):")
    results["tools"]["requests"] = check_package("requests")
    print(f"  {'✓' if results['tools']['requests'] else '✗'} requests")
    results["tools"]["ddg_search"] = check_package("duckduckgo_search")
    print(f"  {'✓' if results['tools']['ddg_search'] else '✗'} duckduckgo-search")
    
    # Optional: Voice
    print("\nVoice Features (Optional):")
    results["voice"]["whisper"] = check_package("whisper")
    print(f"  {'✓' if results['voice']['whisper'] else '✗'} openai-whisper")
    results["voice"]["sounddevice"] = check_package("sounddevice")
    print(f"  {'✓' if results['voice']['sounddevice'] else '✗'} sounddevice")
    results["voice"]["numpy"] = check_package("numpy")
    print(f"  {'✓' if results['voice']['numpy'] else '✗'} numpy")
    results["voice"]["soundfile"] = check_package("soundfile")
    print(f"  {'✓' if results['voice']['soundfile'] else '✗'} soundfile")
    results["voice"]["TTS"] = check_package("TTS")
    print(f"  {'✓' if results['voice']['TTS'] else '✗'} TTS")
    results["voice"]["ffmpeg"] = check_ffmpeg()
    
    return results


def generate_install_commands(results):
    """Generate installation commands based on missing dependencies"""
    print("\n" + "="*60)
    print("Installation Guide")
    print("="*60)
    
    missing_packages = []
    
    # Core
    if not results["core"]["ollama_lib"]:
        missing_packages.append("ollama")
    
    # Optional
    if not results["optional"]["streamlit"]:
        print("\nFor Web UI:")
        print("  pip install streamlit")
    
    # Tools
    tools_missing = []
    if not results["tools"]["requests"]:
        tools_missing.append("requests")
    if not results["tools"]["ddg_search"]:
        tools_missing.append("duckduckgo-search")
    
    if tools_missing:
        print("\nFor MCP Tools:")
        print(f"  pip install {' '.join(tools_missing)}")
    
    # Voice
    voice_missing = []
    if not results["voice"]["whisper"]:
        voice_missing.append("openai-whisper")
    if not results["voice"]["sounddevice"]:
        voice_missing.append("sounddevice")
    if not results["voice"]["numpy"]:
        voice_missing.append("numpy")
    if not results["voice"]["soundfile"]:
        voice_missing.append("soundfile")
    if not results["voice"]["TTS"]:
        voice_missing.append("TTS")
    
    if voice_missing:
        print("\nFor Voice Features:")
        print(f"  pip install {' '.join(voice_missing)}")
    
    # Core installation
    if missing_packages:
        print("\nCore packages:")
        print(f"  pip install {' '.join(missing_packages)}")
    
    # All at once
    print("\nInstall everything:")
    print("  pip install -r requirements.txt")
    
    # Ollama
    if not results["core"]["ollama"]:
        print("\nInstall Ollama:")
        print("  Visit: https://ollama.ai")
    
    if results["core"]["ollama"] and not results["core"]["deepseek_r1"]:
        print("\nPull DeepSeek-R1 model:")
        print("  ollama pull deepseek-r1")


def show_summary(results):
    """Show summary of what's available"""
    print("\n" + "="*60)
    print("Feature Availability Summary")
    print("="*60)
    
    # Core chatbot
    core_ready = all([
        results["core"]["python"],
        results["core"]["ollama_lib"],
        results["core"]["ollama"],
        results["core"]["deepseek_r1"]
    ])
    
    print(f"\n{'✓' if core_ready else '✗'} Core Chatbot (CLI)")
    if not core_ready:
        print("  Missing core dependencies - see installation guide above")
    
    # Web UI
    web_ready = core_ready and results["optional"]["streamlit"]
    print(f"{'✓' if web_ready else '✗'} Web UI (Streamlit)")
    if not web_ready and core_ready:
        print("  Install: pip install streamlit")
    
    # Tools
    tools_ready = all([
        results["tools"]["requests"],
        results["tools"]["ddg_search"]
    ])
    print(f"{'✓' if tools_ready else '⚠'} MCP Tools")
    if not tools_ready:
        print("  Optional - enhances functionality")
    
    # Voice
    voice_ready = all([
        results["voice"]["whisper"],
        results["voice"]["sounddevice"],
        results["voice"]["numpy"],
        results["voice"]["soundfile"],
        results["voice"]["TTS"],
        results["voice"]["ffmpeg"]
    ])
    print(f"{'✓' if voice_ready else '⚠'} Voice Features")
    if not voice_ready:
        print("  Optional - enables voice input/output")
    
    print("\n" + "="*60)
    
    if core_ready:
        print("\n🎉 You're ready to start!")
        print("\nQuick start:")
        print("  python chatbot.py              # Basic CLI")
        print("  python enhanced_chatbot.py     # Enhanced CLI")
        if web_ready:
            print("  streamlit run streamlit_app.py # Web UI")
    else:
        print("\n⚠ Please install missing dependencies to continue")
        print("See installation guide above")


def main():
    """Main setup check"""
    print("""
╔══════════════════════════════════════════════════════════╗
║   Local Chatbot with DeepSeek-R1 - Setup Checker        ║
╚══════════════════════════════════════════════════════════╝
""")
    
    results = check_dependencies()
    generate_install_commands(results)
    show_summary(results)
    
    print("\n" + "="*60)
    print("For detailed documentation, see README.md")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()