#!/bin/bash
# Uninstallation script for GNOME Translator

set -e

echo "=========================================="
echo "GNOME Translator - Uninstallation"
echo "=========================================="
echo ""

read -p "This will remove GNOME Translator. Continue? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Uninstallation cancelled"
    exit 0
fi

# Stop running instance
echo "Stopping GNOME Translator..."
pkill -f "gnome-translator" || true
sleep 1

# Remove application files
INSTALL_DIR="$HOME/.local/share/gnome-translator"
if [ -d "$INSTALL_DIR" ]; then
    echo "Removing application files..."
    rm -rf "$INSTALL_DIR"
    echo "✓ Removed $INSTALL_DIR"
fi

# Remove launcher
BIN_FILE="$HOME/.local/bin/gnome-translator"
if [ -f "$BIN_FILE" ]; then
    rm "$BIN_FILE"
    echo "✓ Removed launcher"
fi

# Remove desktop entry
DESKTOP_FILE="$HOME/.local/share/applications/gnome-translator.desktop"
if [ -f "$DESKTOP_FILE" ]; then
    rm "$DESKTOP_FILE"
    echo "✓ Removed desktop entry"
fi

# Remove autostart entry
AUTOSTART_FILE="$HOME/.config/autostart/gnome-translator.desktop"
if [ -f "$AUTOSTART_FILE" ]; then
    rm "$AUTOSTART_FILE"
    echo "✓ Removed autostart entry"
fi

# Update desktop database
if command -v update-desktop-database &> /dev/null; then
    update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
fi

echo ""
read -p "Remove saved translations and settings? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    # Remove data
    DATA_DIR="$HOME/.local/share/gnome-translator"
    if [ -d "$DATA_DIR" ]; then
        rm -rf "$DATA_DIR"
        echo "✓ Removed saved translations"
    fi

    # Remove config
    CONFIG_DIR="$HOME/.config/gnome-translator"
    if [ -d "$CONFIG_DIR" ]; then
        rm -rf "$CONFIG_DIR"
        echo "✓ Removed settings"
    fi
else
    echo "Kept saved translations and settings"
fi

echo ""
echo "=========================================="
echo "Uninstallation Complete!"
echo "=========================================="
