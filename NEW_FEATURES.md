# New Features Added

## ✅ 1. Settings Persistence

**Problem**: Target language selection in Settings was not being saved.

**Solution**: Implemented a complete configuration system.

### What Was Added

**New File**: `src/config.py`
- Configuration management using JSON storage
- Location: `~/.config/gnome-translator/config.json`
- Automatically saves settings when changed

**Modified Files**:
- `src/main.py` - Loads config on startup
- `src/window.py` - Settings dialog now saves language changes
- `src/translator.py` - Uses saved target language

### How It Works

1. **On First Run**: Creates default config with Russian (ru) as target language
2. **Changing Language**:
   - Open main window → Click "Settings"
   - Select new target language from dropdown
   - Automatically saved to config file
3. **On Next Run**: Loads your saved language preference

### Available Settings

The config system supports:
- Target language (currently saved)
- Source language (default: auto-detect)
- Hotkey configuration (prepared for future)
- UI preferences (prepared for future)

### Config File Location

```
~/.config/gnome-translator/config.json
```

Example config:
```json
{
  "target_language": "es",
  "source_language": "auto",
  "hotkey": {
    "ctrl": true,
    "alt": true,
    "shift": false,
    "key": "t"
  }
}
```

### Testing

1. Run the app: `./run.sh`
2. Click "Settings"
3. Change target language to Spanish (or any other)
4. Close and restart the app
5. Check terminal output: `Target language: es`
6. New translations will use Spanish

---

## ✅ 2. Export Functionality

**Problem**: No way to export saved translations.

**Solution**: Added CSV and JSON export with file chooser dialog.

### What Was Added

**Modified Files**:
- `src/database.py` - Added `export_to_csv()` and `export_to_json()` methods
- `src/window.py` - Added Export button and file chooser dialog

### Features

1. **Two Export Formats**:
   - **CSV**: Spreadsheet-compatible format (Excel, LibreOffice, Google Sheets)
   - **JSON**: Structured data format (for developers, data analysis)

2. **File Chooser Dialog**:
   - Native GNOME file picker
   - Auto-suggests filename with timestamp
   - Filter by file type
   - Preview before saving

3. **Auto-format Detection**:
   - Saves as CSV by default
   - Detects `.json` extension and uses JSON format
   - Adds `.csv` extension if none provided

### CSV Export Format

```csv
Original,Translation,Source Lang,Target Lang,Date,Notes
hello,привет,en,ru,2025-01-15 10:30:00,
goodbye,до свидания,en,ru,2025-01-15 10:31:00,
```

**Features**:
- UTF-8 encoding (supports all languages)
- Header row included
- Empty fields handled gracefully
- Compatible with Excel, LibreOffice, Google Sheets

### JSON Export Format

```json
{
  "exported_at": "2025-01-15T10:30:00",
  "total_words": 2,
  "words": [
    {
      "id": 1,
      "original_text": "hello",
      "translated_text": "привет",
      "source_lang": "en",
      "target_lang": "ru",
      "created_at": "2025-01-15 10:30:00",
      "notes": null
    }
  ]
}
```

**Features**:
- Includes metadata (export date, count)
- All database fields included
- Pretty-printed (indented)
- UTF-8 with Unicode support

### How to Use

1. **Save Some Translations**:
   - Select text, press Ctrl+Alt+T
   - Click ⭐ to save translations

2. **Export Them**:
   - Open main window
   - Click "Export" button
   - Choose location and format
   - Click "Save"

3. **Default Filename**:
   - Format: `translations_YYYYMMDD_HHMMSS.csv`
   - Example: `translations_20250115_103045.csv`

### Use Cases

**CSV Export** - Best for:
- Opening in spreadsheet applications
- Printing vocabulary lists
- Creating study materials
- Sharing with non-technical users

**JSON Export** - Best for:
- Backup and restore
- Data analysis
- Integration with other tools
- Programming/scripting

---

## Files Modified Summary

### New Files
- `src/config.py` - Configuration management

### Modified Files
1. `src/main.py` - Config integration
2. `src/window.py` - Settings persistence + Export UI
3. `src/database.py` - Export methods

---

## Testing Instructions

### Test Settings Persistence

```bash
# Run the app
./run.sh

# Test 1: Change language
1. Click "Settings"
2. Select "Spanish (es)" or another language
3. Close settings dialog
4. Check terminal: "Target language changed to: es"

# Test 2: Verify persistence
1. Close the app completely (Ctrl+Q)
2. Run again: ./run.sh
3. Check terminal: "Target language: es"
4. Click Settings - Spanish should be selected

# Test 3: Test translation
1. Select English text
2. Press Ctrl+Alt+T
3. Should translate to Spanish (or your chosen language)
```

### Test Export Functionality

```bash
# Run the app
./run.sh

# Test 1: Export CSV
1. Make sure you have saved words (translate and click ⭐)
2. Click "Export" button
3. Choose a location
4. Select "CSV files" filter
5. Click "Save"
6. Open the file in text editor or spreadsheet

# Test 2: Export JSON
1. Click "Export" button
2. Change filename to end with .json
3. Select "JSON files" filter
4. Click "Save"
5. Open the file in text editor

# Test 3: Verify content
cat ~/Downloads/translations_*.csv
# or
cat ~/Downloads/translations_*.json
```

---

## Configuration Tips

### Change Default Target Language

Edit config file directly:
```bash
nano ~/.config/gnome-translator/config.json
```

Change `target_language` to any language code:
```json
{
  "target_language": "fr",  // French
  "target_language": "de",  // German
  "target_language": "ja",  // Japanese
  "target_language": "zh-cn", // Chinese (Simplified)
}
```

### Reset to Defaults

Delete config file:
```bash
rm ~/.config/gnome-translator/config.json
```

App will recreate with defaults on next run.

---

## Troubleshooting

### Settings Not Saving

**Check config file exists**:
```bash
ls ~/.config/gnome-translator/
cat ~/.config/gnome-translator/config.json
```

**Check permissions**:
```bash
ls -la ~/.config/gnome-translator/
```

Should be readable/writable by your user.

### Export Not Working

**Check you have saved words**:
```bash
sqlite3 ~/.local/share/gnome-translator/translations.db "SELECT COUNT(*) FROM words;"
```

**Check file permissions**:
- Make sure you have write permission to export location
- Try exporting to ~/Documents or ~/Downloads

**Check terminal output**:
- Look for error messages when clicking Export
- Check for "Exported X words to..." success message

---

## What's Next?

Future enhancements could include:

1. **Import functionality** (import from CSV/JSON)
2. **Backup/restore** (full database backup)
3. **Export filters** (export only recent, or by language)
4. **Auto-backup** (scheduled exports)
5. **Cloud sync** (sync saved words across devices)

---

## Summary

✅ **Settings Persistence**: Your language preference is now saved
✅ **CSV Export**: Export to spreadsheet format
✅ **JSON Export**: Export as structured data
✅ **GNOME Integration**: Native file picker dialog
✅ **Auto-detection**: Smart format selection

Both features are fully implemented and ready to use!

Run `./run.sh` to try them out! 🎉
