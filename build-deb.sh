#!/bin/bash
# Build .deb package for GNOME Translator

set -e

VERSION="0.1.0"
ARCH="all"
PACKAGE_NAME="gnome-translator"
DEB_DIR="build/${PACKAGE_NAME}_${VERSION}_${ARCH}"

echo "=========================================="
echo "Building .deb package"
echo "=========================================="
echo ""

# Check for required tools
if ! command -v dpkg-deb &> /dev/null; then
    echo "Error: dpkg-deb not found"
    echo "Install with: sudo apt install dpkg-dev"
    exit 1
fi

# Clean and create build directory
echo "Preparing build directory..."
rm -rf build
mkdir -p "$DEB_DIR"

# Create directory structure
mkdir -p "$DEB_DIR/opt/gnome-translator"
mkdir -p "$DEB_DIR/usr/bin"
mkdir -p "$DEB_DIR/usr/share/applications"
mkdir -p "$DEB_DIR/DEBIAN"

# Copy application files
echo "Copying application files..."
cp -r src "$DEB_DIR/opt/gnome-translator/"
cp -r data "$DEB_DIR/opt/gnome-translator/"
cp requirements.txt "$DEB_DIR/opt/gnome-translator/"

# Create launcher script
cat > "$DEB_DIR/usr/bin/gnome-translator" <<'EOF'
#!/bin/bash
# GNOME Translator launcher

APP_DIR="/opt/gnome-translator"
VENV_DIR="$HOME/.local/share/gnome-translator/venv"

# Create venv if it doesn't exist
if [ ! -d "$VENV_DIR" ]; then
    mkdir -p "$(dirname "$VENV_DIR")"
    python3 -m venv --system-site-packages "$VENV_DIR"
    "$VENV_DIR/bin/pip" install -q -r "$APP_DIR/requirements.txt"
fi

cd "$APP_DIR"
exec "$VENV_DIR/bin/python" src/main.py "$@"
EOF

chmod +x "$DEB_DIR/usr/bin/gnome-translator"

# Create desktop entry
cat > "$DEB_DIR/usr/share/applications/gnome-translator.desktop" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=GNOME Translator
GenericName=Translation Tool
Comment=Translate selected text with a hotkey
Icon=preferences-desktop-locale-symbolic
Exec=gnome-translator
Terminal=false
Categories=Utility;Office;Translation;
Keywords=translate;translation;language;dictionary;
StartupNotify=true
X-GNOME-UsesNotifications=true
EOF

# Create DEBIAN control file
cat > "$DEB_DIR/DEBIAN/control" <<EOF
Package: gnome-translator
Version: $VERSION
Section: utils
Priority: optional
Architecture: $ARCH
Depends: python3 (>= 3.10), python3-gi, gir1.2-gtk-4.0, gir1.2-gtk-3.0, gir1.2-adw-1, gir1.2-appindicator3-0.1, xclip, xdotool, python3-pip, python3-venv
Maintainer: GNOME Translator Team <noreply@example.com>
Description: Translation tool for GNOME
 A beautiful GNOME-style translation tool that allows you to translate
 selected text using a global hotkey (Ctrl+Alt+T).
 .
 Features:
  * Instant translation popup
  * Save favorite translations
  * Multiple languages supported
  * Native GNOME integration
  * Export translations to CSV/JSON
Homepage: https://github.com/yourusername/gnome-translator
EOF

# Create postinst script
cat > "$DEB_DIR/DEBIAN/postinst" <<'EOF'
#!/bin/bash
set -e

# Update desktop database
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database /usr/share/applications || true
fi

echo ""
echo "GNOME Translator installed successfully!"
echo ""
echo "Run: gnome-translator"
echo "Or search for 'Translator' in your application menu"
echo ""

exit 0
EOF

chmod +x "$DEB_DIR/DEBIAN/postinst"

# Create prerm script
cat > "$DEB_DIR/DEBIAN/prerm" <<'EOF'
#!/bin/bash
set -e

# Stop running instances
pkill -f "gnome-translator" || true

exit 0
EOF

chmod +x "$DEB_DIR/DEBIAN/prerm"

# Build the package
echo "Building package..."
dpkg-deb --build --root-owner-group "$DEB_DIR"

# Move to current directory
mv "build/${PACKAGE_NAME}_${VERSION}_${ARCH}.deb" .

echo ""
echo "=========================================="
echo "Package built successfully!"
echo "=========================================="
echo ""
echo "Package: ${PACKAGE_NAME}_${VERSION}_${ARCH}.deb"
echo ""
echo "Install with:"
echo "  sudo dpkg -i ${PACKAGE_NAME}_${VERSION}_${ARCH}.deb"
echo "  sudo apt install -f  # Install dependencies if needed"
echo ""
echo "Or double-click the .deb file in file manager"
echo ""
