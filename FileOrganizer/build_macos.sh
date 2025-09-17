#!/bin/bash

echo "Building File Organizer for macOS..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://python.org or using Homebrew:"
    echo "  brew install python@3.9"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "ERROR: Python $REQUIRED_VERSION or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

echo "Python version: $PYTHON_VERSION ✓"

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "ERROR: pip3 is not available"
    echo "Installing pip3..."
    curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
    python3 get-pip.py
    rm get-pip.py
fi

# Install dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

# Check if PyInstaller is installed
if ! command -v pyinstaller &> /dev/null; then
    echo "Installing PyInstaller..."
    pip3 install pyinstaller
fi

# Create build directories
mkdir -p build
mkdir -p dist

# Build the .app bundle
echo "Building macOS application bundle..."
pyinstaller --onefile --windowed --name "File Organizer" --osx-bundle-identifier com.fileorganizer.app file_organizer.py

# Check if build was successful
if [ -f "dist/File Organizer.app" ]; then
    echo ""
    echo "Build successful!"
    echo "Application bundle created: dist/File Organizer.app"
    echo ""

    # Create DMG if create-dmg is available (for distribution)
    if command -v create-dmg &> /dev/null; then
        echo "Creating DMG installer..."
        create-dmg \
            --volname "File Organizer" \
            --volicon "file-organizer.icns" \
            --window-pos 200 120 \
            --window-size 800 400 \
            --icon-size 100 \
            --icon "File Organizer.app" 200 190 \
            --hide-extension "File Organizer.app" \
            --app-drop-link 600 185 \
            "FileOrganizer.dmg" \
            "dist/"

        if [ -f "FileOrganizer.dmg" ]; then
            echo "DMG created: FileOrganizer.dmg"
        fi
    else
        echo "create-dmg not found. Install with: brew install create-dmg"
    fi

    echo ""
    echo "Build completed successfully!"
    echo ""
    echo "To install the app:"
    echo "  cp -r 'dist/File Organizer.app' /Applications/"
    echo ""
    echo "Or run directly:"
    echo "  open 'dist/File Organizer.app'"

else
    echo "ERROR: Build failed"
    exit 1
fi
