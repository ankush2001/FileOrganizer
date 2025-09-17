@echo off
echo Building File Organizer for Windows...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Check if pip is available
pip --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: pip is not available
    pause
    exit /b 1
)

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt

REM Check if PyInstaller is installed
pyinstaller --version >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

REM Create build directory
if not exist "build" mkdir build
if not exist "dist" mkdir dist

REM Build the executable
echo Building Windows executable...
pyinstaller --onefile --windowed --name FileOrganizer --icon file_organizer.ico file_organizer.py

REM Check if build was successful
if exist "dist\FileOrganizer.exe" (
    echo.
    echo Build successful!
    echo Executable created: dist\FileOrganizer.exe
    echo.

    REM Create installer if Inno Setup is available
    iscc >nul 2>&1
    if not errorlevel 1 (
        echo Creating Windows installer...
        iscc installer_windows.iss
        if exist "installer\FileOrganizer_Setup.exe" (
            echo Installer created: installer\FileOrganizer_Setup.exe
        )
    )

    echo.
    echo Build completed successfully!
) else (
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
pause
