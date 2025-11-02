"""Configuration management for the translator application."""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class Config:
    """Handles application configuration and settings."""

    def __init__(self, config_file: Optional[str] = None):
        """Initialize configuration.

        Args:
            config_file: Path to config file. If None, uses default location.
        """
        if config_file is None:
            # Use XDG_CONFIG_HOME or fallback to ~/.config
            config_home = os.environ.get('XDG_CONFIG_HOME',
                                        os.path.join(Path.home(), '.config'))
            app_dir = os.path.join(config_home, 'gnome-translator')
            os.makedirs(app_dir, exist_ok=True)
            config_file = os.path.join(app_dir, 'config.json')

        self.config_file = config_file
        self.settings = self._load_defaults()
        self._load()

    def _load_defaults(self) -> Dict[str, Any]:
        """Load default settings.

        Returns:
            Dictionary with default settings
        """
        return {
            'target_language': 'ru',
            'source_language': 'auto',
            'autostart': False,
            'run_in_background': True,
            'show_tray_icon': True,
            'hotkey': {
                'ctrl': True,
                'alt': True,
                'shift': False,
                'key': 't'
            },
            'popup': {
                'auto_hide_delay': 10,
                'show_pronunciation': True
            },
            'ui': {
                'window_width': 800,
                'window_height': 600,
                'theme': 'auto'
            }
        }

    def _load(self):
        """Load settings from config file."""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    loaded_settings = json.load(f)
                    # Merge with defaults (in case new settings were added)
                    self.settings.update(loaded_settings)
                    print(f"Loaded config from {self.config_file}")
        except Exception as e:
            print(f"Warning: Could not load config: {e}")
            # Use defaults

    def save(self):
        """Save settings to config file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
            print(f"Saved config to {self.config_file}")
        except Exception as e:
            print(f"Error saving config: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a setting value.

        Args:
            key: Setting key (supports dot notation, e.g., 'popup.auto_hide_delay')
            default: Default value if key not found

        Returns:
            Setting value or default
        """
        keys = key.split('.')
        value = self.settings

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any):
        """Set a setting value.

        Args:
            key: Setting key (supports dot notation)
            value: Value to set
        """
        keys = key.split('.')
        settings = self.settings

        # Navigate to the nested dictionary
        for k in keys[:-1]:
            if k not in settings:
                settings[k] = {}
            settings = settings[k]

        # Set the value
        settings[keys[-1]] = value

        # Auto-save
        self.save()

    def get_target_language(self) -> str:
        """Get target language setting.

        Returns:
            Target language code
        """
        return self.get('target_language', 'ru')

    def set_target_language(self, lang_code: str):
        """Set target language setting.

        Args:
            lang_code: Language code (e.g., 'en', 'ru')
        """
        self.set('target_language', lang_code)

    def get_hotkey(self) -> Dict[str, Any]:
        """Get hotkey configuration.

        Returns:
            Dictionary with hotkey settings
        """
        return self.get('hotkey', {
            'ctrl': True,
            'alt': True,
            'shift': False,
            'key': 't'
        })

    def set_hotkey(self, ctrl: bool, alt: bool, shift: bool, key: str):
        """Set hotkey configuration.

        Args:
            ctrl: Include Ctrl modifier
            alt: Include Alt modifier
            shift: Include Shift modifier
            key: Key character
        """
        self.set('hotkey', {
            'ctrl': ctrl,
            'alt': alt,
            'shift': shift,
            'key': key
        })

    def get_autostart(self) -> bool:
        """Get autostart setting.

        Returns:
            True if autostart is enabled
        """
        return self.get('autostart', False)

    def set_autostart(self, enabled: bool):
        """Set autostart setting and update autostart file.

        Args:
            enabled: True to enable autostart
        """
        self.set('autostart', enabled)
        self._update_autostart_file(enabled)

    def _update_autostart_file(self, enabled: bool):
        """Update autostart desktop file.

        Args:
            enabled: True to create autostart file, False to remove
        """
        autostart_dir = os.path.join(
            os.environ.get('XDG_CONFIG_HOME', os.path.join(Path.home(), '.config')),
            'autostart'
        )
        autostart_file = os.path.join(autostart_dir, 'gnome-translator.desktop')

        if enabled:
            # Create autostart directory
            os.makedirs(autostart_dir, exist_ok=True)

            # Get the launcher path
            launcher_path = os.path.join(Path.home(), '.local', 'bin', 'gnome-translator')

            # Create desktop entry
            desktop_content = f"""[Desktop Entry]
Version=1.0
Type=Application
Name=GNOME Translator
GenericName=Translation Tool
Comment=Translate selected text with a hotkey
Icon=preferences-desktop-locale-symbolic
Exec={launcher_path}
Terminal=false
Categories=Utility;Office;Translation;
Keywords=translate;translation;language;dictionary;
StartupNotify=false
X-GNOME-Autostart-enabled=true
X-GNOME-Autostart-Delay=5
"""
            with open(autostart_file, 'w') as f:
                f.write(desktop_content)

            print(f"Autostart enabled: {autostart_file}")
        else:
            # Remove autostart file
            if os.path.exists(autostart_file):
                os.remove(autostart_file)
                print(f"Autostart disabled")

    def reset_to_defaults(self):
        """Reset all settings to defaults."""
        self.settings = self._load_defaults()
        self.save()


if __name__ == '__main__':
    # Test the config
    config = Config()

    print("Default target language:", config.get_target_language())

    config.set_target_language('es')
    print("Changed to:", config.get_target_language())

    config.set('popup.auto_hide_delay', 15)
    print("Auto hide delay:", config.get('popup.auto_hide_delay'))

    print("\nAll settings:")
    print(json.dumps(config.settings, indent=2))
