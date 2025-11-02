# Installation Guide

This guide will help you install and set up GNOME Translator on your Ubuntu system.

## System Requirements

- **OS**: Ubuntu 22.04 or later (or any GNOME 42+ distribution)
- **Python**: 3.10 or later
- **Desktop**: GNOME Shell
- **Display Server**: X11 or Wayland

## Prerequisites

### 1. Install System Dependencies

First, install the required system packages:

```bash
sudo apt update
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    python3-gi \
    python3-gi-cairo \
    gir1.2-gtk-4.0 \
    gir1.2-adw-1 \
    xclip \
    xdotool
```

**For Wayland users**, also install:
```bash
sudo apt install -y wl-clipboard
```

### 2. Verify GTK4 and LibAdwaita

Check if GTK4 and LibAdwaita are installed:

```bash
python3 -c "import gi; gi.require_version('Gtk', '4.0'); gi.require_version('Adw', '1')"
```

If this command runs without errors, you're good to go!

## Installation

### Option 1: Development Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd /home/liyard/projects/translator
   ```

2. **Create a virtual environment with system packages access**:
   ```bash
   python3 -m venv --system-site-packages venv
   ```

   Note: We use `--system-site-packages` to access system-installed GTK/PyGObject

3. **Install Python dependencies** (no need to activate venv):
   ```bash
   ./venv/bin/pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   ./venv/bin/python src/main.py
   # or use the launcher script
   ./run.sh
   ```

### Option 2: System Installation

1. **Install the package**:
   ```bash
   pip install --user .
   ```

2. **Run the application**:
   ```bash
   gnome-translator
   ```

## Configuration

### Setting Up Permissions

The application needs permission to:
- Listen for global keyboard shortcuts
- Access the clipboard (PRIMARY selection)

#### For Wayland Users

Some Wayland compositors restrict global hotkey access. You may need to:

1. **Use GNOME Shell Extensions** to set up custom keyboard shortcuts
2. **Configure your compositor** to allow the application

#### For X11 Users

No additional configuration needed. The application uses standard X11 APIs.

### Configuring the Hotkey

The default hotkey is **Ctrl+Alt+T**. You can change this in the Settings dialog within the application.

## First Run

1. **Start the application**:
   ```bash
   python src/main.py
   ```

2. **The main window will open**. You can minimize it to keep it running in the background.

3. **Select text** in any application (browser, text editor, etc.)

4. **Press Ctrl+Alt+T** to translate

5. **The translation popup** will appear near your cursor

6. **Click the star** to save the translation

## Troubleshooting

### Hotkey Not Working

**Problem**: Pressing Ctrl+Alt+T doesn't trigger translation

**Solutions**:
1. Check if another application is using the same hotkey
2. Make sure the application is running
3. Try selecting text again before pressing the hotkey
4. Check terminal output for error messages

For Wayland users:
```bash
# Install xdotool as alternative
sudo apt install xdotool
```

### Translation Fails

**Problem**: "Translation failed" error

**Solutions**:
1. Check your internet connection (Google Translate requires internet)
2. Try again in a few seconds (API rate limiting)
3. Check if the text is in a supported language

### No Text Captured

**Problem**: Nothing happens when pressing hotkey

**Solutions**:
1. Make sure xclip (X11) or wl-clipboard (Wayland) is installed
2. Verify text is actually selected (highlighted)
3. Check terminal for clipboard access errors

**For X11**:
```bash
# Test clipboard access
echo "test" | xclip -selection primary
xclip -o -selection primary
```

**For Wayland**:
```bash
# Test clipboard access
echo "test" | wl-copy --primary
wl-paste --primary
```

### GTK Warnings

**Problem**: Warning messages about GTK or LibAdwaita

**Solutions**:
1. Make sure you have the latest versions:
   ```bash
   sudo apt update && sudo apt upgrade
   ```

2. Verify your GNOME version:
   ```bash
   gnome-shell --version
   ```
   Should be 42 or higher.

### Application Won't Start

**Problem**: Application crashes on startup

**Solutions**:
1. Check Python version:
   ```bash
   python3 --version
   ```
   Should be 3.10 or higher.

2. Reinstall dependencies:
   ```bash
   pip install --force-reinstall -r requirements.txt
   ```

3. Check for missing system packages:
   ```bash
   python3 src/main.py
   ```
   Read error messages for missing packages.

## Running on Startup

To run the translator automatically when you log in:

1. **Create a desktop entry**:
   ```bash
   mkdir -p ~/.config/autostart
   ```

2. **Create the autostart file**:
   ```bash
   cat > ~/.config/autostart/gnome-translator.desktop <<EOF
   [Desktop Entry]
   Type=Application
   Name=GNOME Translator
   Exec=/home/liyard/projects/translator/venv/bin/python /home/liyard/projects/translator/src/main.py
   Hidden=false
   X-GNOME-Autostart-enabled=true
   EOF
   ```

3. **Make it executable**:
   ```bash
   chmod +x ~/.config/autostart/gnome-translator.desktop
   ```

## Uninstallation

To remove the application:

1. **Deactivate and remove virtual environment**:
   ```bash
   deactivate
   rm -rf venv
   ```

2. **Remove autostart entry** (if created):
   ```bash
   rm ~/.config/autostart/gnome-translator.desktop
   ```

3. **Remove application data** (including saved words):
   ```bash
   rm -rf ~/.local/share/gnome-translator
   rm -rf ~/.config/gnome-translator
   ```

## Getting Help

If you encounter issues:

1. Check the [PLAN.md](PLAN.md) for implementation details
2. Run with verbose output: `python src/main.py --verbose`
3. Check terminal output for error messages
4. File an issue on GitHub (if applicable)

## Next Steps

- Configure your preferred target language in Settings
- Customize the hotkey if needed
- Start translating!

Enjoy using GNOME Translator!
