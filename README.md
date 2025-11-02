# GNOME Translator

A beautiful, native GNOME translation tool for Ubuntu that provides instant translations with a simple hotkey.

## Features

- **Global Hotkey**: Press `Ctrl+Alt+T` to translate selected text
- **Instant Pop-up**: See translations in a sleek, GNOME-styled popup window
- **Save Favorites**: Star translations to save them for later
- **Word Collection**: Browse and manage all saved translations
- **Native Look**: Built with GTK4 and LibAdwaita for perfect GNOME integration
- **Dark Mode**: Automatic support for light and dark themes

## Screenshots

[Screenshots will be added here]

## Installation

### System Requirements
- Ubuntu 22.04 or later (GNOME 42+)
- Python 3.10 or later
- GTK4 and LibAdwaita

### Install Dependencies

1. Install system packages:
```bash
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 xclip xdotool
```

2. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the application:
```bash
python src/main.py
```

2. The app will run in the background

3. Select any text in any application

4. Press `Ctrl+Alt+T` to see the translation

5. Click the star to save the translation

6. Open the main window to view saved translations

## Configuration

Settings can be accessed from the main window:
- Change target language
- Customize hotkey
- Choose translation service
- Manage saved words

## Development

See [PLAN.md](PLAN.md) for detailed implementation plan.

## License

MIT License

## Credits

Built with:
- GTK4 and LibAdwaita
- Google Translate API (via googletrans)
- pynput for hotkey detection
