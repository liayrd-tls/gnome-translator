"""Main application window with saved words and settings."""

import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, Gio, GLib

from typing import Optional, Callable
from database import Database
from translator import TranslationService


class SavedWordRow(Gtk.Box):
    """A row displaying a saved translation."""

    def __init__(self, word_data: dict, on_delete: Optional[Callable] = None):
        """Initialize saved word row.

        Args:
            word_data: Dictionary containing word data from database
            on_delete: Callback when delete button is clicked
        """
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=8)

        self.word_data = word_data
        self.on_delete = on_delete

        self.set_margin_start(12)
        self.set_margin_end(12)
        self.set_margin_top(8)
        self.set_margin_bottom(8)

        self._build_ui()

    def _build_ui(self):
        """Build the row UI."""
        # Main horizontal box
        hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)

        # Content box (vertical)
        content_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        content_box.set_hexpand(True)

        # Translation text
        translation_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)

        original_label = Gtk.Label(label=self.word_data['original_text'])
        original_label.set_halign(Gtk.Align.START)
        original_label.add_css_class('title-4')
        translation_box.append(original_label)

        arrow_label = Gtk.Label(label="→")
        arrow_label.add_css_class('dim-label')
        translation_box.append(arrow_label)

        translated_label = Gtk.Label(label=self.word_data['translated_text'])
        translated_label.set_halign(Gtk.Align.START)
        translated_label.add_css_class('title-4')
        translated_label.set_selectable(True)
        translation_box.append(translated_label)

        content_box.append(translation_box)

        # Metadata (language and date)
        meta_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)

        # Language indicator
        if self.word_data.get('source_lang') and self.word_data.get('target_lang'):
            lang_text = f"{self.word_data['source_lang']} → {self.word_data['target_lang']}"
            lang_label = Gtk.Label(label=lang_text)
            lang_label.add_css_class('caption')
            lang_label.add_css_class('dim-label')
            meta_box.append(lang_label)

            # Separator
            sep = Gtk.Label(label="•")
            sep.add_css_class('dim-label')
            meta_box.append(sep)

        # Date
        from utils import format_timestamp
        date_label = Gtk.Label(label=format_timestamp(self.word_data['created_at']))
        date_label.add_css_class('caption')
        date_label.add_css_class('dim-label')
        meta_box.append(date_label)

        content_box.append(meta_box)

        hbox.append(content_box)

        # Action buttons
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        button_box.set_valign(Gtk.Align.CENTER)

        # Star icon (always filled for saved words)
        star_button = Gtk.Button()
        star_button.set_icon_name('starred-filled-symbolic')
        star_button.add_css_class('flat')
        star_button.add_css_class('circular')
        star_button.set_sensitive(False)  # Decorative
        button_box.append(star_button)

        # Delete button
        delete_button = Gtk.Button()
        delete_button.set_icon_name('user-trash-symbolic')
        delete_button.add_css_class('flat')
        delete_button.add_css_class('circular')
        delete_button.set_tooltip_text('Delete')
        delete_button.connect('clicked', self._on_delete_clicked)
        button_box.append(delete_button)

        hbox.append(button_box)

        self.append(hbox)

    def _on_delete_clicked(self, button):
        """Handle delete button click."""
        if self.on_delete:
            self.on_delete(self.word_data['id'])


class MainWindow(Adw.ApplicationWindow):
    """Main application window."""

    def __init__(self, app, database: Database, translator: TranslationService, config):
        """Initialize main window.

        Args:
            app: Adw.Application instance
            database: Database instance
            translator: TranslationService instance
            config: Config instance
        """
        super().__init__(application=app)

        self.database = database
        self.translator = translator
        self.config = config

        self.set_title("Translator")
        self.set_default_size(800, 600)

        # Handle window close button
        self.connect('close-request', self._on_close_request)

        self._build_ui()
        self._load_saved_words()

    def _build_ui(self):
        """Build the user interface."""
        # Main vertical box
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)

        # Header bar
        header = Adw.HeaderBar()

        # Menu button
        menu_button = Gtk.MenuButton()
        menu_button.set_icon_name('open-menu-symbolic')

        # Create menu
        menu = Gio.Menu()
        menu.append('About', 'app.about')
        menu.append('Quit', 'app.quit')
        menu_button.set_menu_model(menu)

        header.pack_end(menu_button)

        main_box.append(header)

        # Content area with toolbar view
        toolbar_view = Adw.ToolbarView()

        # Create content stack
        content_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        content_box.set_margin_start(12)
        content_box.set_margin_end(12)
        content_box.set_margin_top(12)
        content_box.set_margin_bottom(12)

        # Search bar
        search_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        search_entry = Gtk.SearchEntry()
        search_entry.set_placeholder_text('Search saved words...')
        search_entry.set_hexpand(True)
        search_entry.connect('search-changed', self._on_search_changed)
        search_box.append(search_entry)
        content_box.append(search_box)

        # Scrolled window for saved words
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        # List box for saved words
        self.words_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        scrolled.set_child(self.words_list)

        content_box.append(scrolled)

        # Button box at bottom
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        button_box.set_halign(Gtk.Align.CENTER)
        button_box.set_margin_top(8)

        # Export button
        export_button = Gtk.Button(label='Export')
        export_button.add_css_class('pill')
        export_button.connect('clicked', self._on_export_clicked)
        button_box.append(export_button)

        # Settings button
        settings_button = Gtk.Button(label='Settings')
        settings_button.add_css_class('pill')
        settings_button.connect('clicked', self._on_settings_clicked)
        button_box.append(settings_button)

        content_box.append(button_box)

        toolbar_view.set_content(content_box)
        main_box.append(toolbar_view)

        self.set_content(main_box)

    def _load_saved_words(self):
        """Load saved words from database and display them."""
        # Clear existing words
        child = self.words_list.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.words_list.remove(child)
            child = next_child

        # Load words from database
        words = self.database.get_all_words()

        if not words:
            # Show empty state
            empty_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
            empty_box.set_valign(Gtk.Align.CENTER)
            empty_box.set_margin_top(48)
            empty_box.set_margin_bottom(48)

            icon = Gtk.Image.new_from_icon_name('starred-symbolic')
            icon.set_pixel_size(64)
            icon.add_css_class('dim-label')
            empty_box.append(icon)

            label = Gtk.Label(label='No saved translations yet')
            label.add_css_class('title-2')
            label.add_css_class('dim-label')
            empty_box.append(label)

            hint_label = Gtk.Label(label='Select text and press Ctrl+Alt+T to translate')
            hint_label.add_css_class('dim-label')
            empty_box.append(hint_label)

            self.words_list.append(empty_box)
        else:
            # Add word rows
            for word in words:
                row = SavedWordRow(word, on_delete=self._on_delete_word)

                # Add separator between rows
                if self.words_list.get_first_child():
                    separator = Gtk.Separator()
                    self.words_list.append(separator)

                self.words_list.append(row)

    def _on_search_changed(self, entry):
        """Handle search entry changes."""
        search_text = entry.get_text()

        # Clear existing words
        child = self.words_list.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.words_list.remove(child)
            child = next_child

        # Search or show all
        if search_text.strip():
            words = self.database.search_words(search_text)
        else:
            words = self.database.get_all_words()

        # Display results
        for word in words:
            row = SavedWordRow(word, on_delete=self._on_delete_word)

            if self.words_list.get_first_child():
                separator = Gtk.Separator()
                self.words_list.append(separator)

            self.words_list.append(row)

    def _on_delete_word(self, word_id: int):
        """Handle word deletion.

        Args:
            word_id: ID of word to delete
        """
        # Delete from database
        self.database.delete_word(word_id)

        # Reload words
        self._load_saved_words()

    def _on_export_clicked(self, button):
        """Show export dialog."""
        # Create file chooser dialog
        dialog = Gtk.FileDialog()
        dialog.set_title("Export Translations")

        # Set initial name
        from datetime import datetime
        default_name = f"translations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        dialog.set_initial_name(default_name)

        # Create filters
        csv_filter = Gtk.FileFilter()
        csv_filter.set_name("CSV files")
        csv_filter.add_pattern("*.csv")

        json_filter = Gtk.FileFilter()
        json_filter.set_name("JSON files")
        json_filter.add_pattern("*.json")

        all_filter = Gtk.FileFilter()
        all_filter.set_name("All files")
        all_filter.add_pattern("*")

        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(csv_filter)
        filters.append(json_filter)
        filters.append(all_filter)
        dialog.set_filters(filters)
        dialog.set_default_filter(csv_filter)

        # Show dialog
        dialog.save(self, None, self._on_export_save_response)

    def _on_export_save_response(self, dialog, result):
        """Handle file save response.

        Args:
            dialog: The file dialog
            result: The async result
        """
        try:
            file = dialog.save_finish(result)
            if file:
                file_path = file.get_path()

                # Determine format from extension
                if file_path.endswith('.json'):
                    success = self.database.export_to_json(file_path)
                else:
                    # Default to CSV
                    if not file_path.endswith('.csv'):
                        file_path += '.csv'
                    success = self.database.export_to_csv(file_path)

                if success:
                    print(f"Successfully exported to {file_path}")
                    # TODO: Show success toast notification
                else:
                    print(f"Failed to export to {file_path}")
                    # TODO: Show error dialog

        except Exception as e:
            if 'dismissed' not in str(e).lower():
                print(f"Export error: {e}")

    def _on_settings_clicked(self, button):
        """Show settings dialog."""
        dialog = SettingsDialog(self.translator, self.config)
        dialog.present(self)

    def refresh_words(self):
        """Refresh the saved words list."""
        self._load_saved_words()

    def _on_close_request(self):
        """Handle window close request.

        Returns:
            True to prevent closing (hide instead), False to allow closing
        """
        # Check if we should run in background
        run_in_bg = self.config.get('run_in_background', True)
        print(f"Close requested. Run in background: {run_in_bg}")

        if run_in_bg:
            # Hide window instead of closing
            self.hide()
            print("✓ Window hidden. Application running in background.")
            print("  - Press Ctrl+Alt+T to translate")
            print("  - Right-click tray icon → Open to show window")
            print("  - Right-click tray icon → Quit to exit")
            return True  # Prevent actual close
        else:
            # Allow normal close (will quit the app)
            print("Background mode disabled. Application will quit.")
            return False


class SettingsDialog(Adw.PreferencesDialog):
    """Settings dialog."""

    def __init__(self, translator: TranslationService, config):
        """Initialize settings dialog.

        Args:
            translator: TranslationService instance
            config: Config instance
        """
        super().__init__()

        self.translator = translator
        self.config = config
        self.lang_codes = []  # Will be populated in _build_ui

        self._build_ui()

    def _build_ui(self):
        """Build settings UI."""
        # General settings page
        page = Adw.PreferencesPage()
        page.set_title('General')
        page.set_icon_name('preferences-system-symbolic')

        # Translation group
        trans_group = Adw.PreferencesGroup()
        trans_group.set_title('Translation')

        # Target language row
        lang_row = Adw.ComboRow()
        lang_row.set_title('Target Language')
        lang_row.set_subtitle('Default language for translations')

        # Get supported languages
        languages = self.translator.get_supported_languages()

        # Create string list with language names
        string_list = Gtk.StringList()
        self.lang_codes = []

        for code, name in sorted(languages.items(), key=lambda x: x[1]):
            string_list.append(f"{name.capitalize()} ({code})")
            self.lang_codes.append(code)

        lang_row.set_model(string_list)

        # Set current selection
        current_lang = self.translator.default_target_lang
        if current_lang in self.lang_codes:
            lang_row.set_selected(self.lang_codes.index(current_lang))

        # Connect to selection change
        lang_row.connect('notify::selected', self._on_language_changed)

        trans_group.add(lang_row)

        page.add(trans_group)

        # Hotkey group
        hotkey_group = Adw.PreferencesGroup()
        hotkey_group.set_title('Hotkey')

        # Hotkey display row
        hotkey_row = Adw.ActionRow()
        hotkey_row.set_title('Global Hotkey')
        hotkey_row.set_subtitle('Ctrl+Alt+T')

        hotkey_group.add(hotkey_row)

        page.add(hotkey_group)

        # Application group
        app_group = Adw.PreferencesGroup()
        app_group.set_title('Application')

        # Autostart row
        autostart_row = Adw.ActionRow()
        autostart_row.set_title('Start on Login')
        autostart_row.set_subtitle('Launch automatically when you log in')

        autostart_switch = Gtk.Switch()
        autostart_switch.set_valign(Gtk.Align.CENTER)
        autostart_switch.set_active(self.config.get_autostart())
        autostart_switch.connect('notify::active', self._on_autostart_toggled)
        autostart_row.add_suffix(autostart_switch)
        autostart_row.set_activatable_widget(autostart_switch)

        app_group.add(autostart_row)

        # Run in background row
        background_row = Adw.ActionRow()
        background_row.set_title('Run in Background')
        background_row.set_subtitle('Keep running when main window is closed')

        background_switch = Gtk.Switch()
        background_switch.set_valign(Gtk.Align.CENTER)
        background_switch.set_active(self.config.get('run_in_background', True))
        background_switch.connect('notify::active', self._on_background_toggled)
        background_row.add_suffix(background_switch)
        background_row.set_activatable_widget(background_switch)

        app_group.add(background_row)

        page.add(app_group)

        self.add(page)

    def _on_language_changed(self, combo_row, param):
        """Handle language selection change.

        Args:
            combo_row: The ComboRow widget
            param: The parameter (unused)
        """
        selected_index = combo_row.get_selected()
        if selected_index >= 0 and selected_index < len(self.lang_codes):
            new_lang = self.lang_codes[selected_index]

            # Update translator
            self.translator.set_default_target_language(new_lang)

            # Save to config
            self.config.set_target_language(new_lang)

            print(f"Target language changed to: {new_lang}")

    def _on_autostart_toggled(self, switch, param):
        """Handle autostart toggle.

        Args:
            switch: The switch widget
            param: The parameter (unused)
        """
        enabled = switch.get_active()
        self.config.set_autostart(enabled)
        print(f"Autostart {'enabled' if enabled else 'disabled'}")

    def _on_background_toggled(self, switch, param):
        """Handle background running toggle.

        Args:
            switch: The switch widget
            param: The parameter (unused)
        """
        enabled = switch.get_active()
        self.config.set('run_in_background', enabled)
        print(f"Run in background {'enabled' if enabled else 'disabled'}")


if __name__ == '__main__':
    # Test the main window
    import sys

    class TestApp(Adw.Application):
        def __init__(self):
            super().__init__(application_id='com.example.TranslatorTest')

        def do_activate(self):
            db = Database(':memory:')

            # Add test data
            db.save_word('hello', 'привет', 'en', 'ru')
            db.save_word('goodbye', 'до свидания', 'en', 'ru')
            db.save_word('thank you', 'спасибо', 'en', 'ru')

            translator = TranslationService(default_target_lang='ru')

            win = MainWindow(self, db, translator)
            win.present()

    app = TestApp()
    app.run(sys.argv)
