# File Organizer App – Technical Specifications

---

## Overview

- **App Name:** File Organizer
- **Platform:** macOS (Python 3.8+, tkinter)
- **Distribution:** Source code and optionally .app bundle (PyInstaller)
- **Primary Files:** `file_organizer.py`, `README.md`, `specifications.md`

---

## Architecture

- **Language/Frameworks:** Python 3, tkinter, Pillow, imagehash
- **GUI:** Responsive grid layout, interactive dialogs
- **Password Auth:** Local, SHA-256
- **Config/Log Paths:** Stored in user home (e.g., `~/.file_organizer_config.json`, `~/file_organizer.log`)
- **File Operations:** Performed via Python’s standard libraries, atomic (move before delete in undo)

---

## Features

- **Modes:** Organize by file type or modification date
- **Undo:** Full session revert
- **User Confirmations:** Plan shown before any actual file operations
- **Custom Folder Names:** With sanitization and system-prohibited characters filtered
- **Audit Logging:** Logs all moves/fails, timestamped, in user home, append-only

---

## Security Model

- **Password Protection:** Master password, hashed, stored locally; 3-attempt lockout
- **Safe Paths:** Only user home and allowed directories, blocks system/critical paths (`/etc`, `/bin`, `/usr`, `/System`)
- **Input Sanitization:** All user folder/file names checked for forbidden characters (`<`, `>`, `|`, `*`, `?`)
- **Error Handling:** No internal exceptions or tracebacks exposed to the user
- **Logging:** All operations logged with success/failure, never exposes user password

---

## Compatibility

- **Tested:** macOS 12/13/14 (Apple Silicon and Intel, Python via Homebrew)
- **Requirements:** Python 3.8+, Pillow, imagehash, Tkinter (normally included with Python on macOS)
- **Limitations:** Cannot operate in system or root directories, requires Homebrew Python for full compatibility on macOS v13+

---

## Folder Structure

```
FileOrganizer/
│
├── README.md
├── file_organizer.py
├── docs/
│   ├── specifications.md
│   └── release_notes.md
├── (other files...)
```

---

## Logging & Privacy

- **Log Format:** `[time] [level] [msg]` (rotating, user can clear but not edit log file)
- **Privacy:** No personal data collected or sent externally
- **Logs/Config:** All files stored in user home.

---

## Release and QA

- **QA:**
    - Manual file/folder organization tests (all modes, edge cases)
    - Security and access tests with system folders
    - Undo, error, and authentication paths tested

- **Release:**
    - Tag with SemVer (e.g., v1.0.0)
    - Signed .app distribution (if packaged)
    - Documentation review and spelling
    - Announce on GitHub, website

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

## Future Features (planned)

- AI-powered auto-naming/grouping (future module)
- Drag and drop or multi-folder selection
- Plugin system for more file types
- Cloud storage integration
