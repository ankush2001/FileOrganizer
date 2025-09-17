#!/bin/bash

echo "Building File Organizer for Linux..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ using your package manager:"
    echo "  Ubuntu/Debian: sudo apt install python3 python3-pip python3-tk"
    echo "  CentOS/RHEL: sudo yum install python3 python3-pip python3-tkinter"
    echo "  Fedora: sudo dnf install python3 python3-pip python3-tkinter"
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

# Build the executable
echo "Building Linux executable..."
pyinstaller --onefile --windowed --name file-organizer file_organizer.py

# Check if build was successful
if [ -f "dist/file-organizer" ]; then
    echo ""
    echo "Build successful!"
    echo "Executable created: dist/file-organizer"
    echo ""

    # Make executable
    chmod +x dist/file-organizer

    # Create .desktop file for Linux desktop integration
    cat > file-organizer.desktop << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=File Organizer
Comment=Cross-platform file organization tool
Exec=$(pwd)/dist/file-organizer
Icon=$(pwd)/file-organizer.png
Terminal=false
Categories=Utility;FileTools;
EOF

    echo "Desktop integration file created: file-organizer.desktop"
    echo ""
    echo "Build completed successfully!"
    echo ""
    echo "To install system-wide (optional):"
    echo "  sudo cp dist/file-organizer /usr/local/bin/"
    echo "  sudo cp file-organizer.desktop /usr/share/applications/"
    echo "  sudo cp file-organizer.png /usr/share/icons/hicolor/256x256/apps/  # if icon exists"
else
    echo "ERROR: Build failed"
    exit 1
fi
