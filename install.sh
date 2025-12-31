#!/bin/bash
# Install script for Terminal Anki

set -e

echo "Installing Terminal Anki..."
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.6 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "Found Python $PYTHON_VERSION"

# Get installation directory
INSTALL_DIR="${1:-$HOME/.local/bin}"
mkdir -p "$INSTALL_DIR"

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing to: $INSTALL_DIR"

# Create wrapper script
cat > "$INSTALL_DIR/anki" << 'EOF'
#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/../share/terminal-anki"
python3 terminal_anki.py "$@"
EOF

chmod +x "$INSTALL_DIR/anki"

# Copy files
SHARE_DIR="$HOME/.local/share/terminal-anki"
mkdir -p "$SHARE_DIR"

echo "Copying files..."
cp -r "$SCRIPT_DIR"/*.py "$SHARE_DIR/"
cp -r "$SCRIPT_DIR"/decks "$SHARE_DIR/"
cp -r "$SCRIPT_DIR"/coca-vocabulary-20000 "$SHARE_DIR/" 2>/dev/null || true
cp "$SCRIPT_DIR"/README.md "$SHARE_DIR/" 2>/dev/null || true
cp "$SCRIPT_DIR"/QUICK_REFERENCE.md "$SHARE_DIR/" 2>/dev/null || true

echo ""
echo "✓ Installation complete!"
echo ""
echo "Add to PATH:"
echo "  export PATH=\"\$PATH:$INSTALL_DIR\""
echo ""
echo "Or run directly:"
echo "  $INSTALL_DIR/anki"
echo ""
