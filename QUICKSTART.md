# Quick Start Guide

Get GNOME Translator up and running in 5 minutes!

## Installation

### 1. Install System Dependencies

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv python3-gi \
    python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 xclip xdotool
```

### 2. Set Up the Application

```bash
# Navigate to project directory
cd /home/liyard/projects/translator

# Create virtual environment (with system packages)
python3 -m venv --system-site-packages venv

# Install dependencies (no activation needed)
./venv/bin/pip install -r requirements.txt
```

### 3. Run the Application

```bash
# Option 1: Using launcher script (recommended)
./run.sh

# Option 2: Direct Python
./venv/bin/python src/main.py
```

## Usage

### Basic Workflow

1. **Keep the app running** (minimize the main window)

2. **Select text** in any application
   - Highlight the text you want to translate

3. **Press Ctrl+Alt+T**
   - The translation popup will appear

4. **Save translations** (optional)
   - Click the ⭐ star button to save

5. **View saved words**
   - Open the main window to see all saved translations

### Example

1. Open a web browser and select the word "hello"
2. Press `Ctrl+Alt+T`
3. See the translation appear in a popup
4. Click ⭐ to save it
5. Open the main window to view your saved words

## Features

### Translation Popup

- Shows original and translated text
- Displays language pair (e.g., "en → ru")
- Star button to save translation
- Auto-hides after 10 seconds

### Main Window

- List of all saved translations
- Search functionality
- Delete unwanted translations
- Settings panel

### Settings

- Change target language
- View hotkey configuration (customization coming soon)

## Tips

### Selecting Text

- **Double-click** to select a word
- **Triple-click** to select a sentence
- **Click and drag** to select any text

### Best Practices

1. **Keep it running**: Minimize the window to system tray
2. **Quick translations**: No need to open the main window
3. **Build vocabulary**: Star useful translations
4. **Stay organized**: Search saved words when needed

### Keyboard Shortcuts

- `Ctrl+Alt+T` - Translate selected text
- `Ctrl+Q` - Quit application (when main window is focused)

## Supported Languages

The application supports 100+ languages via Google Translate, including:

- English (en)
- Russian (ru)
- Spanish (es)
- French (fr)
- German (de)
- Chinese (zh-cn)
- Japanese (ja)
- Korean (ko)
- Arabic (ar)
- And many more!

Change the target language in Settings.

## Troubleshooting

### Hotkey doesn't work

1. Make sure the app is running
2. Check if text is selected
3. Try the hotkey again

### No translation appears

1. Check internet connection
2. Verify xclip is installed: `which xclip`
3. Select text again

### Application won't start

```bash
# Check Python version (need 3.10+)
python3 --version

# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Check for errors
python src/main.py
```

## Configuration Files

The application stores data in:

- **Database**: `~/.local/share/gnome-translator/translations.db`
- **Config**: `~/.config/gnome-translator/` (future)

## What's Next?

- Explore the Settings panel
- Try different languages
- Build your translation collection
- Customize hotkeys (coming soon)

## Getting Help

For detailed installation and troubleshooting, see [INSTALL.md](INSTALL.md).

For implementation details, see [PLAN.md](PLAN.md).

---

Happy translating! 🌍
