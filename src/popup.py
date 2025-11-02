"""Translation popup window."""

import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, Gdk, GLib

from typing import Callable, Optional, Dict


class TranslationPopup(Gtk.Window):
    """Floating popup window to display translation results."""

    def __init__(self, on_save_callback: Optional[Callable] = None):
        """Initialize the translation popup.

        Args:
            on_save_callback: Function to call when user saves a translation
        """
        super().__init__()

        self.on_save_callback = on_save_callback
        self.current_translation = None

        self._setup_window()
        self._build_ui()
        self._setup_styling()

    def _setup_window(self):
        """Configure window properties."""
        self.set_title("Translation")
        self.set_decorated(False)  # No title bar
        self.set_resizable(False)
        self.set_default_size(350, -1)

        # Make window float above others
        # Note: This might need additional platform-specific setup
        self.set_modal(False)

        # Add CSS class for styling
        self.add_css_class('popup-window')

    def _build_ui(self):
        """Build the user interface."""
        # Main container
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        main_box.set_margin_start(16)
        main_box.set_margin_end(16)
        main_box.set_margin_top(16)
        main_box.set_margin_bottom(16)

        # Header with original text and buttons
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)

        # Original text label
        self.original_label = Gtk.Label()
        self.original_label.set_halign(Gtk.Align.START)
        self.original_label.set_wrap(True)
        self.original_label.set_max_width_chars(40)
        self.original_label.add_css_class('title-3')
        header_box.append(self.original_label)

        # Spacer
        spacer = Gtk.Box()
        spacer.set_hexpand(True)
        header_box.append(spacer)

        # Star button
        self.star_button = Gtk.Button()
        self.star_button.set_icon_name('starred-symbolic')
        self.star_button.set_tooltip_text('Save translation')
        self.star_button.add_css_class('flat')
        self.star_button.add_css_class('circular')
        self.star_button.connect('clicked', self._on_star_clicked)
        header_box.append(self.star_button)

        # Close button
        close_button = Gtk.Button()
        close_button.set_icon_name('window-close-symbolic')
        close_button.set_tooltip_text('Close')
        close_button.add_css_class('flat')
        close_button.add_css_class('circular')
        close_button.connect('clicked', lambda btn: self.hide())
        header_box.append(close_button)

        main_box.append(header_box)

        # Separator
        separator = Gtk.Separator()
        separator.set_margin_top(12)
        separator.set_margin_bottom(12)
        main_box.append(separator)

        # Translated text
        self.translation_label = Gtk.Label()
        self.translation_label.set_halign(Gtk.Align.START)
        self.translation_label.set_wrap(True)
        self.translation_label.set_max_width_chars(40)
        self.translation_label.set_selectable(True)
        self.translation_label.add_css_class('title-2')
        main_box.append(self.translation_label)

        # Language indicator
        self.language_label = Gtk.Label()
        self.language_label.set_halign(Gtk.Align.START)
        self.language_label.set_margin_top(8)
        self.language_label.add_css_class('dim-label')
        self.language_label.add_css_class('caption')
        main_box.append(self.language_label)

        self.set_child(main_box)

    def _setup_styling(self):
        """Set up CSS styling."""
        css_provider = Gtk.CssProvider()
        css = """
        .popup-window {
            background-color: @window_bg_color;
            border: 1px solid @borders;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
        }
        """
        css_provider.load_from_string(css)

        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def show_translation(self, translation: Dict, x: int = -1, y: int = -1):
        """Display a translation in the popup.

        Args:
            translation: Translation dictionary from TranslationService
            x: X coordinate to position popup (-1 for auto)
            y: Y coordinate to position popup (-1 for auto)
        """
        self.current_translation = translation

        # Set labels
        self.original_label.set_text(translation['original'])
        self.translation_label.set_text(translation['translated'])

        # Format language indicator
        lang_text = f"{translation['source_lang']} → {translation['target_lang']}"
        self.language_label.set_text(lang_text)

        # Show the window first
        self.present()

        # Try to position window near cursor (X11 only)
        if x >= 0 and y >= 0:
            # Add offset so popup doesn't cover cursor
            offset_x = x + 20
            offset_y = y + 20

            # Try to position using X11 (will be ignored on Wayland)
            GLib.idle_add(self._position_window, offset_x, offset_y)

        # Auto-hide after 10 seconds
        GLib.timeout_add_seconds(10, self._auto_hide)

    def _position_window(self, x: int, y: int) -> bool:
        """Position window at coordinates (X11 only).

        Args:
            x: X coordinate
            y: Y coordinate

        Returns:
            False to stop idle callback
        """
        import subprocess
        import time

        try:
            # Small delay to ensure window is realized
            time.sleep(0.05)

            # Try using xdotool for X11 window positioning
            # Get the window title to find our window
            window_title = self.get_title()

            # Use xdotool to position the window
            try:
                # Search for window by title and move it
                result = subprocess.run(
                    ['xdotool', 'search', '--name', window_title,
                     'windowmove', '--sync', str(x), str(y)],
                    capture_output=True,
                    timeout=0.5
                )
                if result.returncode == 0:
                    print(f"Positioned popup at ({x}, {y})")
            except (subprocess.TimeoutExpired, FileNotFoundError):
                # xdotool not available or Wayland
                # Try python-xlib approach
                try:
                    from Xlib import display as xdisplay
                    from Xlib.error import DisplayError

                    d = xdisplay.Display()
                    root = d.screen().root

                    # Find our window by title
                    def find_window_by_title(window, title):
                        if window.get_wm_name() == title:
                            return window
                        for child in window.query_tree().children:
                            result = find_window_by_title(child, title)
                            if result:
                                return result
                        return None

                    our_window = find_window_by_title(root, window_title)
                    if our_window:
                        our_window.configure(x=x, y=y)
                        d.sync()
                        print(f"Positioned popup at ({x}, {y}) via Xlib")

                except (ImportError, DisplayError):
                    # Not on X11 or python-xlib not available
                    print("Window positioning not available (likely Wayland)")

        except Exception as e:
            print(f"Could not position window: {e}")

        return False

    def _auto_hide(self) -> bool:
        """Auto-hide the popup after timeout.

        Returns:
            False to stop the timeout
        """
        # Only hide if window is still visible and not being interacted with
        if self.is_visible():
            self.hide()
        return False

    def _on_star_clicked(self, button):
        """Handle star button click to save translation."""
        if self.current_translation and self.on_save_callback:
            self.on_save_callback(self.current_translation)

            # Visual feedback
            self.star_button.set_icon_name('starred-filled-symbolic')
            self.star_button.set_sensitive(False)

            # Show a subtle notification
            self._show_saved_feedback()

    def _show_saved_feedback(self):
        """Show visual feedback that translation was saved."""
        # Could add a small toast notification here
        # For now, just disable the star button
        GLib.timeout_add_seconds(2, self._reset_star_button)

    def _reset_star_button(self) -> bool:
        """Reset star button state.

        Returns:
            False to stop the timeout
        """
        self.star_button.set_icon_name('starred-symbolic')
        self.star_button.set_sensitive(True)
        return False

    def set_save_callback(self, callback: Callable):
        """Set the callback for when translation is saved.

        Args:
            callback: Function to call with translation dict
        """
        self.on_save_callback = callback


class PopupManager:
    """Manages the translation popup lifecycle."""

    def __init__(self):
        """Initialize popup manager."""
        self.popup = None

    def show_translation(self, translation: Dict, x: int = -1, y: int = -1):
        """Show translation popup.

        Args:
            translation: Translation dictionary
            x: X coordinate
            y: Y coordinate
        """
        if self.popup is None:
            self.popup = TranslationPopup()

        self.popup.show_translation(translation, x, y)

    def set_save_callback(self, callback: Callable):
        """Set the save translation callback.

        Args:
            callback: Function to call when saving
        """
        if self.popup:
            self.popup.set_save_callback(callback)

    def hide(self):
        """Hide the popup."""
        if self.popup:
            self.popup.hide()


if __name__ == '__main__':
    # Test the popup window
    import sys

    def on_save(translation):
        print(f"Saved: {translation['original']} → {translation['translated']}")

    class TestApp(Adw.Application):
        def __init__(self):
            super().__init__(application_id='com.example.TranslatorPopupTest')
            self.popup = None

        def do_activate(self):
            self.popup = TranslationPopup(on_save_callback=on_save)

            # Test translation
            test_translation = {
                'original': 'Hello',
                'translated': 'Привет',
                'source_lang': 'en',
                'target_lang': 'ru',
                'pronunciation': None
            }

            self.popup.show_translation(test_translation)

    app = TestApp()
    app.run(sys.argv)
