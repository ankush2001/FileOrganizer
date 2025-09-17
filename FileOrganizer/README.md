# File Organizer

A secure, interactive, cross-platform file organizer with an intuitive GUI, strong security features, and robust error handling for personal and professional use.

---

## Features

- 🌟 **Interactive and Beautiful UI**
    - Responsive layout, emoji icons, status feedback
    - Confirmable plan window before organizing

- 🔐 **Security**
    - Password-protected access (SHA-256 hashed, local only)
    - Path and input sanitization
    - Restricts access to system folders
    - Secure, configurable audit logs

- 📂 **Smart Organization**
    - Organize by file type or by modification date
    - Customizable folder names
    - Manual undo capability

- 🧰 **Robust Functionality**
    - User confirmation at every destructive step
    - Handles errors gracefully, logs all actions
    - No system data exposure

- 🌐 **Cross-Platform Support**
    - Native builds for Windows, macOS, and Linux
    - Platform-specific file dialogs and folder opening
    - Universal build scripts with automatic platform detection

- 📡 **Built-in Auto-Update**
    - Automatic update checking on startup
    - Manual update check via menu
    - Secure update download and installation
    - Version tracking and comparison

---

## Installation

### Option 1: Run from Source

1. **Python 3.8+** required.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python file_organizer.py
   ```

### Option 2: Build Executable (Recommended)

#### Automatic Build (Cross-Platform)
```bash
python build.py
```

#### Manual Build by Platform

**Windows:**
```cmd
build_windows.bat
```

**macOS:**
```bash
chmod +x build_macos.sh
./build_macos.sh
```

**Linux:**
```bash
chmod +x build_linux.sh
./build_linux.sh
```

---

## Usage

- Launch the app. On first use, set your password.
- Select a folder (must be within your user home directory).
- Review the organization plan, customize folder names, and choose how to organize.
- Confirm the plan and watch the progress bar.
- Use the "Undo" button to instantly revert organization, if needed.
- Check for updates via File → Check for Updates menu.
- All actions are logged in your home directory.

---

## Security Model

- **Sandboxed:** Works only within your user directory.
- **No system risk:** Blocks system folders and dangerous characters.
- **Audit logging:** Actions are logged but never sent outside your device.
- **No personal data collected:** App is fully local.

---

## FAQ

**Q:** Where is my password stored?  
**A:** It is hashed with SHA-256 and stored locally, never sent over the internet.

**Q:** Can I organize files anywhere?  
**A:** Only within your user home directory for your safety.

**Q:** What if something goes wrong?  
**A:** Use “Undo” to revert, and check the log for more details.

---

## License

_MIT License (recommended)_  
See the LICENSE file for details.

---

## Contribution & Support

- Issues: [GitHub Issues](https://github.com/your-repo/file-organizer/issues)
- Email: support@yourorg.com
