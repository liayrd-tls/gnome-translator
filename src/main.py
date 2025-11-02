"""Main application entry point for GNOME Translator."""

import gi
import sys
import signal

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, Gio, GLib

from database import Database
from translator import TranslationService
from window import MainWindow
from popup import TranslationPopup
from hotkey_listener import HotkeyListener
from config import Config
from tray_icon import TrayIcon, is_appindicator_available


class TranslatorApp(Adw.Application):
    """Main application class."""

    def __init__(self):
        """Initialize the application."""
        super().__init__(
            application_id='com.github.gnome-translator',
            flags=Gio.ApplicationFlags.FLAGS_NONE
        )

        # Hold the application so it doesn't quit when all windows are closed
        self.hold()

        # Components
        self.config = None
        self.database = None
        self.translator = None
        self.main_window = None
        self.popup = None
        self.hotkey_listener = None
        self.tray_icon = None

        # Setup signal handlers for clean shutdown
        signal.signal(signal.SIGINT, lambda *args: self.quit())
        signal.signal(signal.SIGTERM, lambda *args: self.quit())

    def do_startup(self):
        """Called once on application startup."""
        Adw.Application.do_startup(self)

        # Initialize components
        self._init_components()

        # Setup actions
        self._setup_actions()

        # Start hotkey listener
        self._start_hotkey_listener()

        print("GNOME Translator started")
        print("Press Ctrl+Alt+T to translate selected text")

    def do_activate(self):
        """Called when application is activated."""
        if not self.main_window:
            self.main_window = MainWindow(self, self.database, self.translator, self.config)

        self.main_window.present()

    def _show_main_window(self):
        """Show the main window (called from tray icon)."""
        if self.main_window:
            self.main_window.present()
        else:
            self.activate()

    def _show_settings(self):
        """Show settings dialog (called from tray icon)."""
        # Make sure main window exists
        if not self.main_window:
            self.activate()

        # Trigger settings from main window
        if self.main_window:
            # Import here to avoid circular dependency
            from window import SettingsDialog
            dialog = SettingsDialog(self.translator, self.config)
            dialog.present(self.main_window)

    def _quit_application(self):
        """Quit the application properly."""
        print("Quitting application...")
        self.quit()

    def do_shutdown(self):
        """Called on application shutdown."""
        # Stop hotkey listener
        if self.hotkey_listener:
            self.hotkey_listener.stop()

        # Destroy tray icon
        if self.tray_icon:
            self.tray_icon.destroy()

        # Close database
        if self.database:
            self.database.close()

        Adw.Application.do_shutdown(self)
        print("\nGNOME Translator stopped")

    def _init_components(self):
        """Initialize application components."""
        # Initialize config
        self.config = Config()

        # Initialize database
        self.database = Database()

        # Initialize translator with saved settings
        target_lang = self.config.get_target_language()
        self.translator = TranslationService(default_target_lang=target_lang)
        print(f"Target language: {target_lang}")

        # Initialize popup
        self.popup = TranslationPopup(on_save_callback=self._on_save_translation)

        # Initialize tray icon if enabled and available
        if self.config.get('show_tray_icon', True) and is_appindicator_available():
            self.tray_icon = TrayIcon(
                self,
                on_show_window=self._show_main_window,
                on_settings=self._show_settings,
                on_quit=self._quit_application
            )
        else:
            if not is_appindicator_available():
                print("⚠ AppIndicator3 not available. Install with:")
                print("  sudo apt install gir1.2-appindicator3-0.1")

    def _setup_actions(self):
        """Setup application actions."""
        # Quit action
        quit_action = Gio.SimpleAction.new('quit', None)
        quit_action.connect('activate', lambda *args: self.quit())
        self.add_action(quit_action)
        self.set_accels_for_action('app.quit', ['<Control>q'])

        # About action
        about_action = Gio.SimpleAction.new('about', None)
        about_action.connect('activate', self._on_about)
        self.add_action(about_action)

        # Show window action
        show_action = Gio.SimpleAction.new('show-window', None)
        show_action.connect('activate', lambda *args: self.activate())
        self.add_action(show_action)

    def _start_hotkey_listener(self):
        """Start the global hotkey listener."""
        self.hotkey_listener = HotkeyListener(
            on_hotkey_callback=self._on_translation_requested
        )

        try:
            self.hotkey_listener.start()
        except Exception as e:
            print(f"Warning: Could not start hotkey listener: {e}")
            print("You can still use the main window to manage translations")

    def _on_translation_requested(self, text: str):
        """Handle translation request from hotkey.

        Args:
            text: Selected text to translate
        """
        if not text or not text.strip():
            print("No text selected")
            return

        text = text.strip()
        print(f"Translating: {text}")

        try:
            # Get mouse position for popup placement
            from utils import get_mouse_position
            mouse_x, mouse_y = get_mouse_position()

            # Perform translation
            result = self.translator.translate(text)

            # Show popup with result near cursor
            self.popup.show_translation(result, mouse_x, mouse_y)

        except Exception as e:
            print(f"Translation error: {e}")
            # TODO: Show error notification

    def _on_save_translation(self, translation: dict):
        """Handle saving a translation.

        Args:
            translation: Translation dictionary
        """
        try:
            # Check if already saved
            if self.database.word_exists(
                translation['original'],
                translation['translated']
            ):
                print(f"Translation already saved: {translation['original']}")
                return

            # Save to database
            word_id = self.database.save_word(
                original=translation['original'],
                translated=translation['translated'],
                source_lang=translation['source_lang'],
                target_lang=translation['target_lang']
            )

            print(f"Saved translation: {translation['original']} → {translation['translated']}")

            # Refresh main window if it's open
            if self.main_window:
                self.main_window.refresh_words()

        except Exception as e:
            print(f"Error saving translation: {e}")

    def _on_about(self, action, param):
        """Show about dialog."""
        about = Adw.AboutDialog()
        about.set_application_name('GNOME Translator')
        about.set_version('0.1.0')
        about.set_developer_name('Your Name')
        about.set_comments('A beautiful translation tool for GNOME')
        about.set_website('https://github.com/yourusername/gnome-translator')
        about.set_license_type(Gtk.License.MIT_X11)

        # Set application icon
        about.set_application_icon('preferences-desktop-locale-symbolic')

        about.present(self.main_window)


def main():
    """Main entry point."""
    app = TranslatorApp()

    # Allow Ctrl+C to work
    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGINT,
                         lambda: app.quit() or True)

    return app.run(sys.argv)


if __name__ == '__main__':
    sys.exit(main())
