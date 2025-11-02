# GNOME Translation Tool - Implementation Plan

## Project Overview
A GNOME-style translation tool for Ubuntu that allows users to select text, press a hotkey, and see translations in a pop-up. Users can save words to a collection accessible from the main window.

## Technology Stack

### Core Technologies
- **Language**: Python 3.10+
- **GUI Framework**: GTK4 with LibAdwaita (GNOME 42+ style)
- **Global Hotkeys**: pynput (cross-platform keyboard/mouse control)
- **Translation API**: googletrans (free Google Translate API wrapper) or LibreTranslate
- **Database**: SQLite3
- **Clipboard Access**: GTK4 Gdk.Clipboard

### Dependencies
```
PyGObject (gi)
pynput
googletrans==4.0.0rc1
```

## Architecture

### Components

#### 1. Database Layer (`src/database.py`)
- SQLite database for storing saved words
- Schema:
  ```sql
  CREATE TABLE words (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      original_text TEXT NOT NULL,
      translated_text TEXT NOT NULL,
      source_lang TEXT,
      target_lang TEXT,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      notes TEXT
  );
  ```
- Methods: `save_word()`, `get_all_words()`, `delete_word()`, `search_words()`

#### 2. Translation Service (`src/translator.py`)
- Wrapper around translation API
- Auto-detect source language
- Configurable target language
- Cache recent translations
- Methods: `translate(text, target_lang)`, `detect_language(text)`

#### 3. Hotkey Listener (`src/hotkey_listener.py`)
- Global hotkey detection (default: Ctrl+Alt+T)
- Runs as background thread
- Triggers translation when hotkey pressed
- Gets selected text from PRIMARY clipboard

#### 4. Translation Pop-up (`src/popup.py`)
- GTK4 Window (undecorated, floating)
- Positioned near mouse cursor
- Components:
  - Original text display
  - Translated text display
  - Star button to save word
  - Close button
  - Language indicator
- Auto-dismiss on focus loss or after timeout
- Styled with LibAdwaita widgets

#### 5. Main Window (`src/window.py`)
- LibAdwaita.ApplicationWindow
- Header bar with app menu
- Two main views:
  - **Saved Words View**:
    - ListView/ColumnView showing saved translations
    - Search functionality
    - Delete/edit options
    - Export capability
  - **Settings View**:
    - Target language selection
    - Hotkey configuration
    - Translation service selection
    - Theme preferences

#### 6. Main Application (`src/main.py`)
- GTK4 Application entry point
- Manages application lifecycle
- Coordinates between components
- System tray integration (optional)

## Implementation Phases

### Phase 1: Foundation (MVP)
- [x] Project structure setup
- [ ] Database layer implementation
- [ ] Basic translation service
- [ ] Simple popup window (no styling)
- [ ] Hotkey detection
- [ ] Text selection capture

### Phase 2: Core Features
- [ ] Main window with saved words list
- [ ] Star/save functionality
- [ ] Settings page (basic)
- [ ] Search in saved words

### Phase 3: GNOME Integration
- [ ] LibAdwaita styling
- [ ] GNOME HIG compliance
- [ ] Proper animations
- [ ] Dark mode support
- [ ] Keyboard navigation

### Phase 4: Polish
- [ ] Error handling
- [ ] Offline mode
- [ ] Multiple translation services
- [ ] Export saved words (CSV/JSON)
- [ ] Desktop file and icons
- [ ] Meson build system

## UI Design (GNOME Style)

### Pop-up Window
```
┌─────────────────────────────────┐
│ hello                      ⭐ ✕ │
│ ─────────────────────────────── │
│ привет                          │
│ en → ru                         │
└─────────────────────────────────┘
```

### Main Window
```
┌──────────────────────────────────────┐
│ ≡ Translator          ⋮       - □ ✕ │
├──────────────────────────────────────┤
│                                      │
│ 🔍 Search saved words...             │
│                                      │
│ ┌──────────────────────────────────┐ │
│ │ hello → привет            ⭐ 🗑  │ │
│ │ January 15, 2025                 │ │
│ ├──────────────────────────────────┤ │
│ │ goodbye → до свидания     ⭐ 🗑  │ │
│ │ January 14, 2025                 │ │
│ └──────────────────────────────────┘ │
│                                      │
│              [ Settings ]            │
└──────────────────────────────────────┘
```

## File Structure
```
translator/
├── PLAN.md
├── README.md
├── requirements.txt
├── setup.py
├── src/
│   ├── __init__.py
│   ├── main.py              # Application entry point
│   ├── window.py            # Main GTK window
│   ├── popup.py             # Translation popup
│   ├── hotkey_listener.py   # Global hotkey detection
│   ├── translator.py        # Translation API wrapper
│   ├── database.py          # SQLite operations
│   └── utils.py             # Helper functions
├── data/
│   ├── ui/
│   │   ├── window.ui        # GTK Builder UI definition
│   │   ├── popup.ui
│   │   └── preferences.ui
│   ├── style.css            # Custom GTK CSS
│   └── icons/
├── tests/
└── .claude                  # Claude Code project config
```

## Key Challenges & Solutions

### Challenge 1: Getting Selected Text
**Problem**: Need to capture text selected in any application
**Solution**:
- Use X11 PRIMARY selection on X11
- Use wl-clipboard for Wayland
- Fallback to regular clipboard

### Challenge 2: Global Hotkeys
**Problem**: Detecting hotkeys system-wide
**Solution**:
- Use pynput for cross-platform support
- Add accessibility permissions instructions for users

### Challenge 3: Pop-up Positioning
**Problem**: Show popup near selected text
**Solution**:
- Get mouse cursor position
- Position window with offset
- Ensure window stays on screen

### Challenge 4: GNOME Integration
**Problem**: Looking native in GNOME environment
**Solution**:
- Use LibAdwaita widgets exclusively
- Follow GNOME HIG
- Support both light/dark themes
- Use system fonts and spacing

## Development Workflow

1. Set up Python virtual environment
2. Install dependencies
3. Create database schema
4. Implement core translation functionality
5. Build popup window (test standalone first)
6. Add hotkey detection
7. Integrate clipboard access
8. Build main window
9. Connect all components
10. Polish and test

## Testing Plan

- Manual testing on Ubuntu 22.04/24.04
- Test with different GNOME versions
- Test on both X11 and Wayland
- Test with various applications (browsers, text editors, etc.)
- Test hotkey conflicts
- Test with different languages

## Future Enhancements

- Pronunciation audio
- Word history (beyond saved)
- Flashcard mode for learning
- Multiple translation services
- Offline dictionary support
- Context menu integration
- Browser extension companion
- Mobile sync
