#!/bin/bash
# Test tray icon functionality

echo "=========================================="
echo "Testing GNOME Translator Tray Icon"
echo "=========================================="
echo ""

# Check dependencies
echo "Checking dependencies..."
dpkg -l | grep -q gir1.2-appindicator3 && echo "✓ AppIndicator3 installed" || echo "✗ AppIndicator3 missing"
dpkg -l | grep -q gir1.2-gtk-3.0 && echo "✓ GTK3 installed" || echo "✗ GTK3 missing"
echo ""

# Check GNOME Shell extension
echo "Checking GNOME Shell AppIndicator extension..."
if gnome-extensions list | grep -q "appindicatorsupport"; then
    if gnome-extensions info appindicatorsupport@rgcjonas.gmail.com 2>/dev/null | grep -q "State: ENABLED"; then
        echo "✓ AppIndicator extension enabled"
    else
        echo "⚠ AppIndicator extension exists but not enabled"
        echo "  Enable with: gnome-extensions enable appindicatorsupport@rgcjonas.gmail.com"
    fi
else
    echo "⚠ AppIndicator extension not installed"
    echo "  Install with: sudo apt install gnome-shell-extension-appindicator"
fi
echo ""

# Test Python imports
echo "Testing Python imports..."
./venv/bin/python3 -c "
import sys
sys.path.insert(0, 'src')
from tray_icon import is_appindicator_available
if is_appindicator_available():
    print('✓ Tray icon will work')
else:
    print('✗ Tray icon will NOT work')
" 2>&1
echo ""

echo "=========================================="
echo "Test Complete"
echo "=========================================="
echo ""
echo "To test the tray icon:"
echo "  1. Run: ./run.sh"
echo "  2. Look for tray icon in top panel"
echo "  3. Right-click icon to see menu"
echo "  4. Close main window - app stays running"
echo "  5. Use Ctrl+Alt+T to translate"
echo ""
