# Installation Guide

Terminal Anki is a pure Python application that works on **macOS**, **Linux**, and **Windows** without compilation.

## Requirements

- Python 3.6 or higher
- No external dependencies (uses standard library only)

## Quick Install

### macOS / Linux

```bash
# Clone the repository
git clone https://github.com/dudujerry452/qanki.git
cd qanki

# Run the installer
chmod +x install.sh
./install.sh

# Add to PATH (add to ~/.zshrc or ~/.bashrc)
export PATH="$PATH:$HOME/.local/bin"

# Start using
anki
```

### Windows

```batch
REM Clone the repository
git clone https://github.com/dudujerry452/qanki.git
cd qanki

REM Run the installer
install.bat

REM Add %USERPROFILE%\AppData\Local\Programs\TerminalAnki to PATH
REM Or run directly:
%USERPROFILE%\AppData\Local\Programs\TerminalAnki\anki.bat
```

## Manual Installation

### Option 1: Run Directly

```bash
# Clone the repository
git clone https://github.com/dudujerry452/qanki.git
cd qanki

# Run directly
python3 terminal_anki.py
```

### Option 2: Add to PATH

```bash
# Add the qanki directory to your PATH
export PATH="$PATH:/path/to/qanki"

# Run from anywhere
anki
```

### Option 3: Create Symlink (macOS/Linux)

```bash
# Create symlink
ln -s /path/to/qanki/anki /usr/local/bin/anki

# Run from anywhere
anki
```

## Download Release

Download the latest release from: https://github.com/dudujerry452/qanki/releases

Extract and run:

```bash
# macOS/Linux
tar -xzf qanki-v1.0.0.tar.gz
cd qanki-v1.0.0
./install.sh

# Windows
# Extract qanki-v1.0.0.zip
# Run install.bat
```

## Verify Installation

```bash
python3 --version  # Should be 3.6+
anki --help        # Should show help message
```

## Platform-Specific Notes

### macOS
- Terminal.app or iTerm2 recommended
- Python 3 is usually pre-installed

### Linux
- Most distributions include Python 3
- Install if needed: `sudo apt install python3` (Debian/Ubuntu)

### Windows
- Download Python from: https://www.python.org/downloads/
- Make sure to check "Add Python to PATH" during installation
- Use PowerShell or Command Prompt

## Troubleshooting

### "python3: command not found"
- Install Python 3.6 or higher
- On Windows, try `python` instead of `python3`

### "Permission denied"
- Run: `chmod +x install.sh` (macOS/Linux)
- Or run: `bash install.sh`

### Path not found
- Reload shell: `source ~/.zshrc` or restart terminal
- Or use full path: `~/.local/bin/anki`

## Uninstall

```bash
# macOS/Linux
rm -rf ~/.local/share/terminal-anki
rm ~/.local/bin/anki

# Windows
rmdir /s %USERPROFILE%\AppData\Local\Programs\TerminalAnki
```

## Update

```bash
cd qanki
git pull
./install.sh  # Reinstall
```
