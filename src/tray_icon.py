"""System tray icon for GNOME Translator using AppIndicator."""

import gi

# Try to use AppIndicator3 for modern GNOME
try:
    gi.require_version('AppIndicator3', '0.1')
    from gi.repository import AppIndicator3
    HAS_APPINDICATOR = True
except (ValueError, ImportError):
    HAS_APPINDICATOR = False
    print("AppIndicator3 not available. Tray icon disabled.")

# Import GTK3 for AppIndicator menu (AppIndicator3 requires GTK3 menu)
try:
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk as Gtk3
    HAS_GTK3 = True
except (ValueError, ImportError):
    HAS_GTK3 = False
    print("GTK3 not available for tray menu.")


class TrayIcon:
    """System tray icon for the translator application."""

    def __init__(self, app, on_show_window=None, on_settings=None, on_quit=None):
        """Initialize tray icon.

        Args:
            app: The application instance
            on_show_window: Callback to show main window
            on_settings: Callback to show settings
            on_quit: Callback to quit application
        """
        self.app = app
        self.on_show_window = on_show_window
        self.on_settings = on_settings
        self.on_quit = on_quit
        self.indicator = None

        if HAS_APPINDICATOR and HAS_GTK3:
            self._create_indicator()
            print("✓ System tray icon created")
        else:
            if not HAS_APPINDICATOR:
                print("⚠ AppIndicator3 not available. Install with:")
                print("  sudo apt install gir1.2-appindicator3-0.1")
            if not HAS_GTK3:
                print("⚠ GTK3 not available. Install with:")
                print("  sudo apt install gir1.2-gtk-3.0")

    def _create_indicator(self):
        """Create AppIndicator3 indicator."""
        try:
            # Create indicator
            self.indicator = AppIndicator3.Indicator.new(
                "gnome-translator",
                "preferences-desktop-locale-symbolic",
                AppIndicator3.IndicatorCategory.APPLICATION_STATUS
            )

            self.indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
            self.indicator.set_title("GNOME Translator")

            # Create menu
            menu = self._create_menu()
            self.indicator.set_menu(menu)

            print("System tray icon created")

        except Exception as e:
            print(f"Could not create tray icon: {e}")
            self.indicator = None

    def _create_menu(self):
        """Create the tray icon menu.

        Returns:
            GTK3 Menu instance
        """
        if not HAS_GTK3:
            return None

        try:
            menu = Gtk3.Menu()

            # Open item
            open_item = Gtk3.MenuItem(label="Open")
            open_item.connect("activate", self._on_show_window_clicked)
            menu.append(open_item)

            # Settings item
            settings_item = Gtk3.MenuItem(label="Settings")
            settings_item.connect("activate", self._on_settings_clicked)
            menu.append(settings_item)

            # Separator
            separator = Gtk3.SeparatorMenuItem()
            menu.append(separator)

            # Quit item
            quit_item = Gtk3.MenuItem(label="Quit")
            quit_item.connect("activate", self._on_quit_clicked)
            menu.append(quit_item)

            menu.show_all()
            return menu

        except Exception as e:
            print(f"Error creating tray menu: {e}")
            return None

    def _on_show_window_clicked(self, widget):
        """Handle open/show window menu item."""
        if self.on_show_window:
            self.on_show_window()

    def _on_settings_clicked(self, widget):
        """Handle settings menu item."""
        if self.on_settings:
            self.on_settings()

    def _on_quit_clicked(self, widget):
        """Handle quit menu item."""
        if self.on_quit:
            self.on_quit()
        elif self.app:
            self.app.quit()

    def set_visible(self, visible: bool):
        """Set tray icon visibility.

        Args:
            visible: True to show icon, False to hide
        """
        if not self.indicator:
            return

        try:
            if visible:
                self.indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
            else:
                self.indicator.set_status(AppIndicator3.IndicatorStatus.PASSIVE)
        except Exception as e:
            print(f"Error setting tray icon visibility: {e}")

    def destroy(self):
        """Destroy the tray icon."""
        if self.indicator:
            try:
                self.indicator.set_status(AppIndicator3.IndicatorStatus.PASSIVE)
            except:
                pass
            self.indicator = None


def is_appindicator_available() -> bool:
    """Check if AppIndicator3 is available.

    Returns:
        True if AppIndicator3 is available
    """
    return HAS_APPINDICATOR
