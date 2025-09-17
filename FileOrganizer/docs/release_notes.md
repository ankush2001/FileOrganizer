# File Organizer – Release Notes

---

## v1.1.0 (Cross-Platform Release)

### Release Date
2025-09-17

### Major New Features

- 🌐 **Cross-Platform Support**: Native builds for Windows, macOS, and Linux
- 📡 **Built-in Auto-Update**: Automatic update checking and secure download
- 🏗️ **Universal Build System**: Platform detection and automated build scripts
- 📱 **Platform-Specific Integration**: Native file dialogs and folder opening

### Technical Improvements

- Enhanced path validation for all platforms
- Platform-specific security restrictions
- Improved error handling and logging
- Menu system with update checking and help options
- Version tracking and management
- Cross-platform subprocess calls

### Build System

- Universal Python build script (`build.py`)
- Platform-specific build scripts for Windows, macOS, and Linux
- Automated dependency checking and installation
- Executable generation with PyInstaller

### Compatibility

- **Windows**: Python 3.8+, PyInstaller, Inno Setup (optional)
- **macOS**: Python 3.8+, PyInstaller, create-dmg (optional)
- **Linux**: Python 3.8+, PyInstaller, desktop integration support

### Security Enhancements

- Platform-specific forbidden path detection
- Enhanced input sanitization for all operating systems
- Secure update download with integrity checking
- Local-only update mechanism (no external servers required)

---

## v1.0.0 (Initial Release)

### Release Date
2025-09-17

### New Features

- Interactive, responsive GUI for organized file management
- Password-protected access with local SHA-256 hashing
- Folder and input path sanitization/safety checks
- Organize files by type *or* by date
- Custom folder name support
- Preview/confirm organization plan before changes
- Full undo for actions in-session
- Secure audit logging of all operations
- "Open folder" button post-organization
- Graceful error dialogs and rollback

### Security

- Restricted operations to user folders only (safe-sandboxed)
- Config/log/settings never leave the user's computer
- No system- or root-path access

### Compatibility

- Tested on macOS 12/13/14, Python 3.8+ (Homebrew)
- Requires Pillow, imagehash, tkinter

### Known Issues (v1.0.0)

- No drag-and-drop
- Not packaged as a standalone .app (PyInstaller packaging recommended)
- No network sync or auto-updates
- Not tested on Windows/Linux

---

## Upgrade Instructions

### From v1.0.0 to v1.1.0

1. Backup your configuration file (`~/.file_organizer_config.json`) and logs (`~/file_organizer.log`)
2. Download the new version
3. Install dependencies: `pip install -r requirements.txt`
4. Run the application - your existing password and settings will be preserved

### Building from Source

```bash
# Automatic cross-platform build
python build.py

# Or platform-specific builds
# Windows: build_windows.bat
# macOS: ./build_macos.sh
# Linux: ./build_linux.sh
```

---

## Future Planned Features

- AI-based grouping and smart folder suggestions
- Drag & drop, multi-folder selection, plugins
- Cloud storage integration
- Advanced file type detection
- Batch processing capabilities

---

## Contribution

- Bug reports and feature requests: [GitHub Issues](https://github.com/your-repo/file-organizer/issues)
- Platform-specific testing and feedback welcome!

---

# Thank you for using File Organizer!
