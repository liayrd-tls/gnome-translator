#!/bin/bash
# Installation script for GNOME Translator

set -e  # Exit on error

echo "=========================================="
echo "GNOME Translator - Installation"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo "Error: Do not run this script as root or with sudo"
    echo "It will ask for sudo when needed"
    exit 1
fi

# Check for required system packages
echo "Checking system dependencies..."
MISSING_PACKAGES=""

check_package() {
    if ! dpkg -l | grep -q "^ii  $1 "; then
        MISSING_PACKAGES="$MISSING_PACKAGES $1"
    fi
}

check_package "python3"
check_package "python3-gi"
check_package "gir1.2-gtk-4.0"
check_package "gir1.2-gtk-3.0"
check_package "gir1.2-adw-1"
check_package "gir1.2-appindicator3-0.1"
check_package "xclip"
check_package "xdotool"

if [ -n "$MISSING_PACKAGES" ]; then
    echo "Missing packages:$MISSING_PACKAGES"
    echo "Installing missing packages..."
    sudo apt update
    sudo apt install -y $MISSING_PACKAGES
fi

echo "✓ System dependencies satisfied"
echo ""

# Install Python packages
echo "Installing Python dependencies..."
if [ ! -d "venv" ]; then
    python3 -m venv --system-site-packages venv
fi

./venv/bin/pip install -q -r requirements.txt
echo "✓ Python dependencies installed"
echo ""

# Install application files
INSTALL_DIR="$HOME/.local/share/gnome-translator"
echo "Installing application to $INSTALL_DIR..."

mkdir -p "$INSTALL_DIR"
cp -r src "$INSTALL_DIR/"
cp -r data "$INSTALL_DIR/"
cp requirements.txt "$INSTALL_DIR/"

# Copy venv or create new one
if [ -d "venv" ]; then
    cp -r venv "$INSTALL_DIR/"
else
    cd "$INSTALL_DIR"
    python3 -m venv --system-site-packages venv
    ./venv/bin/pip install -q -r requirements.txt
    cd -
fi

echo "✓ Application files installed"
echo ""

# Create launcher script
BIN_DIR="$HOME/.local/bin"
mkdir -p "$BIN_DIR"

cat > "$BIN_DIR/gnome-translator" <<'EOF'
#!/bin/bash
# GNOME Translator launcher

INSTALL_DIR="$HOME/.local/share/gnome-translator"
cd "$INSTALL_DIR"
exec ./venv/bin/python src/main.py "$@"
EOF

chmod +x "$BIN_DIR/gnome-translator"
echo "✓ Launcher created at $BIN_DIR/gnome-translator"
echo ""

# Install desktop entry
DESKTOP_DIR="$HOME/.local/share/applications"
mkdir -p "$DESKTOP_DIR"

cat > "$DESKTOP_DIR/gnome-translator.desktop" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=GNOME Translator
GenericName=Translation Tool
Comment=Translate selected text with a hotkey
Icon=preferences-desktop-locale-symbolic
Exec=$HOME/.local/bin/gnome-translator
Terminal=false
Categories=Utility;Office;Translation;
Keywords=translate;translation;language;dictionary;
StartupNotify=true
X-GNOME-UsesNotifications=true
EOF

chmod +x "$DESKTOP_DIR/gnome-translator.desktop"
echo "✓ Desktop entry created"
echo ""

# Update desktop database
if command -v update-desktop-database &> /dev/null; then
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true
fi

# Optional: Create autostart entry
read -p "Start automatically on login? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    AUTOSTART_DIR="$HOME/.config/autostart"
    mkdir -p "$AUTOSTART_DIR"
    cp "$DESKTOP_DIR/gnome-translator.desktop" "$AUTOSTART_DIR/"
    echo "✓ Autostart enabled"
fi

echo ""
echo "=========================================="
echo "Installation Complete!"
echo "=========================================="
echo ""
echo "You can now:"
echo "  • Run from terminal: gnome-translator"
echo "  • Launch from app menu: Search 'Translator'"
echo "  • Press Ctrl+Alt+T to translate selected text"
echo ""
echo "To uninstall, run: ./uninstall.sh"
echo ""

# Check if ~/.local/bin is in PATH
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo "⚠ Warning: $HOME/.local/bin is not in your PATH"
    echo "Add this line to your ~/.bashrc or ~/.profile:"
    echo '  export PATH="$HOME/.local/bin:$PATH"'
    echo ""
fi
