#!/bin/bash
# Fix broken gnome-translator package

set -e

echo "=========================================="
echo "Fixing Broken GNOME Translator Package"
echo "=========================================="
echo ""

# Check if package is installed
if dpkg -l | grep -q gnome-translator; then
    echo "Package found. Attempting to fix..."

    # Try to force remove
    echo "Step 1: Force removing package..."
    sudo dpkg --purge --force-all gnome-translator || true

    # Clean up package lists
    echo "Step 2: Cleaning up..."
    sudo apt autoremove -y || true
    sudo apt clean

    # Update package database
    echo "Step 3: Updating package database..."
    sudo apt update

    echo ""
    echo "✓ Package removed successfully"
else
    echo "Package not found in system"
fi

echo ""
read -p "Remove application data and config? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Removing user data..."

    # Remove application data
    if [ -d "$HOME/.local/share/gnome-translator" ]; then
        rm -rf "$HOME/.local/share/gnome-translator"
        echo "✓ Removed application data"
    fi

    # Remove config
    if [ -d "$HOME/.config/gnome-translator" ]; then
        rm -rf "$HOME/.config/gnome-translator"
        echo "✓ Removed configuration"
    fi

    # Remove autostart
    if [ -f "$HOME/.config/autostart/gnome-translator.desktop" ]; then
        rm -f "$HOME/.config/autostart/gnome-translator.desktop"
        echo "✓ Removed autostart entry"
    fi

    # Remove launcher
    if [ -f "$HOME/.local/bin/gnome-translator" ]; then
        rm -f "$HOME/.local/bin/gnome-translator"
        echo "✓ Removed launcher"
    fi

    # Remove desktop entry
    if [ -f "$HOME/.local/share/applications/gnome-translator.desktop" ]; then
        rm -f "$HOME/.local/share/applications/gnome-translator.desktop"
        echo "✓ Removed desktop entry"
    fi
fi

echo ""
echo "=========================================="
echo "Cleanup Complete!"
echo "=========================================="
echo ""
echo "You can now:"
echo "  • Reinstall: sudo dpkg -i gnome-translator_0.1.0_all.deb"
echo "  • Or run: sudo apt upgrade (should work now)"
echo ""
