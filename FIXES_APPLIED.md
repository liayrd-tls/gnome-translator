# Fixes Applied

## Issues Fixed

### 1. ✅ Popup Positioning Near Selected Text

**Problem**: Popup appeared at a fixed location instead of near the selected text.

**Solution Implemented**:
- Added mouse cursor position detection using multiple methods:
  - `xdotool` (primary method for X11)
  - `python-xlib` (fallback for X11)
  - Graceful fallback to screen center
- Updated `src/utils.py` with `get_mouse_position()` function
- Modified `src/popup.py` to accept x, y coordinates
- Added `_position_window()` method that positions the popup near cursor
- Updated `src/main.py` to get cursor position and pass it to popup

**How It Works**:
1. When you press Ctrl+Alt+T, the app captures mouse position
2. Popup window is created and shown
3. Window is positioned 20px offset from cursor (so it doesn't cover the text)
4. Uses xdotool or python-xlib for positioning (X11 only)
5. On Wayland, window manager decides position (limitation of Wayland security model)

**Requirements**:
- Install `xdotool` for best results: `sudo apt install xdotool`
- Works best on X11 (Wayland has positioning restrictions)

### 2. ✅ SettingsDialog AttributeError

**Problem**: Opening settings caused crash:
```
AttributeError: 'SettingsDialog' object has no attribute 'set_transient_for'
```

**Solution Implemented**:
- Fixed `src/window.py` SettingsDialog initialization
- Removed `set_transient_for()` call (not available in Adw.PreferencesDialog)
- Changed to use `dialog.present(parent)` instead
- Adw.PreferencesDialog handles parent relationship differently than regular dialogs

**Changes Made**:
```python
# Before (incorrect)
dialog = SettingsDialog(self, self.translator)
dialog.present()

# After (correct)
dialog = SettingsDialog(self.translator)
dialog.present(self)  # Pass parent to present()
```

## Files Modified

### Core Functionality
1. **src/utils.py** - Added mouse position detection
2. **src/popup.py** - Added window positioning logic
3. **src/main.py** - Pass mouse coordinates to popup
4. **src/window.py** - Fixed settings dialog

### Documentation
1. **INSTALL.md** - Added xdotool dependency
2. **QUICKSTART.md** - Added xdotool dependency
3. **README.md** - Added xdotool dependency

## Installation Required

To get popup positioning to work, install xdotool:

```bash
sudo apt install xdotool
```

This is already included in the updated installation instructions.

## Testing the Fixes

### Test Popup Positioning

1. Make sure xdotool is installed:
   ```bash
   sudo apt install xdotool
   ```

2. Run the application:
   ```bash
   ./run.sh
   ```

3. Select text in any application

4. Press Ctrl+Alt+T

5. **Expected**: Popup appears near your cursor (20px offset)

6. Check terminal for position messages:
   ```
   Translating: hello
   Positioned popup at (523, 342)
   ```

### Test Settings Dialog

1. Run the application

2. Click the "Settings" button at the bottom

3. **Expected**: Settings dialog opens without errors

4. You should see:
   - Target Language selector
   - Hotkey display

## Platform Compatibility

### X11 (Full Support)
- ✅ Popup positions near cursor
- ✅ Uses xdotool or python-xlib
- ✅ Accurate positioning

### Wayland (Limited Support)
- ⚠️ Popup positioning not supported (Wayland security model)
- ✅ Popup still appears (just not positioned)
- ✅ All other features work normally
- Note: This is a Wayland limitation, not a bug

## Debugging

If popup positioning doesn't work:

1. **Check if xdotool is installed**:
   ```bash
   which xdotool
   ```

2. **Test xdotool manually**:
   ```bash
   xdotool getmouselocation
   ```

3. **Check if you're on X11 or Wayland**:
   ```bash
   echo $XDG_SESSION_TYPE
   ```
   - If "x11": positioning should work
   - If "wayland": positioning won't work (expected)

4. **Check terminal output** when using the app:
   ```
   Positioned popup at (x, y)  # Success
   Window positioning not available (likely Wayland)  # Expected on Wayland
   Could not position window: [error]  # Check error message
   ```

## Alternative on Wayland

If you're on Wayland and want positioned popups, you can:

1. **Switch to X11 session**:
   - Log out
   - Click gear icon at login screen
   - Select "Ubuntu on Xorg" or "GNOME on Xorg"
   - Log back in

2. **Use the app anyway**:
   - Popup will still appear and work
   - Just won't be positioned near cursor
   - All other features work normally

## Known Limitations

1. **Wayland Positioning**: Not supported due to Wayland security model
2. **Multi-monitor**: Positioning might need adjustment on multi-monitor setups
3. **Window managers**: Some tiling window managers might override positioning

## Next Steps

Both issues are now fixed! You can:

1. Install xdotool (if not done):
   ```bash
   sudo apt install xdotool
   ```

2. Restart the application:
   ```bash
   ./run.sh
   ```

3. Test both fixes:
   - Select text and press Ctrl+Alt+T (popup positioning)
   - Click Settings button (settings dialog)

Enjoy your translator! 🎉
