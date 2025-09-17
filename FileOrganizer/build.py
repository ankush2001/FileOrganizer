#!/usr/bin/env python3
"""
Universal build script for File Organizer
Automatically detects the platform and runs the appropriate build script.
"""

import platform
import subprocess
import sys
import os
from pathlib import Path

def get_platform():
    """Get the current platform"""
    system = platform.system()
    if system == "Windows":
        return "windows"
    elif system == "Darwin":
        return "macos"
    elif system == "Linux":
        return "linux"
    else:
        return None

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"ERROR: Python 3.8+ is required. Found: {version.major}.{version.minor}.{version.micro}")
        return False
    return True

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import PIL
        import imagehash
        print("✓ Required dependencies are installed")
        return True
    except ImportError as e:
        print(f"ERROR: Missing dependency: {e}")
        print("Installing dependencies...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✓ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("ERROR: Failed to install dependencies")
            return False

def check_pyinstaller():
    """Check if PyInstaller is installed"""
    try:
        import PyInstaller
        print("✓ PyInstaller is installed")
        return True
    except ImportError:
        print("Installing PyInstaller...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("✓ PyInstaller installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("ERROR: Failed to install PyInstaller")
            return False

def run_build_script(platform_name):
    """Run the appropriate build script for the platform"""
    script_path = Path(__file__).parent / f"build_{platform_name}.{'bat' if platform_name == 'windows' else 'sh'}"

    if not script_path.exists():
        print(f"ERROR: Build script not found: {script_path}")
        return False

    print(f"Running {platform_name} build script...")
    try:
        if platform_name == "windows":
            result = subprocess.run([str(script_path)], shell=True)
        else:
            result = subprocess.run([str(script_path)])

        return result.returncode == 0
    except Exception as e:
        print(f"ERROR: Failed to run build script: {e}")
        return False

def main():
    """Main build function"""
    print("File Organizer - Universal Build Script")
    print("=" * 40)

    # Check Python version
    if not check_python_version():
        return 1

    # Get platform
    platform_name = get_platform()
    if not platform_name:
        print(f"ERROR: Unsupported platform: {platform.system()}")
        return 1

    print(f"✓ Detected platform: {platform_name}")

    # Check dependencies
    if not check_dependencies():
        return 1

    # Check PyInstaller
    if not check_pyinstaller():
        return 1

    # Run platform-specific build
    print(f"\nStarting build for {platform_name}...")
    if run_build_script(platform_name):
        print("\n🎉 Build completed successfully!")
        return 0
    else:
        print("\n❌ Build failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())
