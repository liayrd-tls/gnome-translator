"""Global hotkey listener for triggering translations."""

import threading
from typing import Callable, Optional
from pynput import keyboard
from pynput.keyboard import Key, KeyCode
import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
from gi.repository import Gtk, Gdk, GLib
import subprocess


class HotkeyListener:
    """Listens for global hotkey presses to trigger translations."""

    def __init__(self, on_hotkey_callback: Optional[Callable] = None):
        """Initialize hotkey listener.

        Args:
            on_hotkey_callback: Function to call when hotkey is pressed
        """
        self.on_hotkey_callback = on_hotkey_callback
        self.listener = None
        self.running = False

        # Default hotkey: Ctrl+Alt+T
        self.hotkey_combination = {Key.ctrl_l, Key.alt_l, KeyCode.from_char('t')}
        self.current_keys = set()

    def start(self):
        """Start listening for hotkey presses."""
        if self.running:
            return

        self.running = True

        # Create keyboard listener
        self.listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        )

        # Start listener in separate thread
        self.listener.start()
        print("Hotkey listener started (Ctrl+Alt+T)")

    def stop(self):
        """Stop listening for hotkey presses."""
        if not self.running:
            return

        self.running = False

        if self.listener:
            self.listener.stop()
            self.listener = None

        print("Hotkey listener stopped")

    def _normalize_key(self, key):
        """Normalize key to handle left/right modifiers.

        Args:
            key: Key from pynput

        Returns:
            Normalized key
        """
        # Treat left and right modifiers the same
        if key in (Key.ctrl_l, Key.ctrl_r):
            return Key.ctrl_l
        if key in (Key.alt_l, Key.alt_r):
            return Key.alt_l
        if key in (Key.shift_l, Key.shift_r):
            return Key.shift_l
        return key

    def _on_key_press(self, key):
        """Handle key press events.

        Args:
            key: Key that was pressed
        """
        normalized_key = self._normalize_key(key)
        self.current_keys.add(normalized_key)

        # Check if hotkey combination is pressed
        if self._is_hotkey_pressed():
            # Trigger the callback in the main GTK thread
            if self.on_hotkey_callback:
                GLib.idle_add(self._trigger_translation)

    def _on_key_release(self, key):
        """Handle key release events.

        Args:
            key: Key that was released
        """
        normalized_key = self._normalize_key(key)
        self.current_keys.discard(normalized_key)

    def _is_hotkey_pressed(self) -> bool:
        """Check if the hotkey combination is currently pressed.

        Returns:
            True if hotkey is pressed
        """
        # Check if all required keys are pressed
        for required_key in self.hotkey_combination:
            if required_key not in self.current_keys:
                return False
        return True

    def _trigger_translation(self):
        """Trigger translation callback."""
        # Get selected text
        selected_text = self._get_selected_text()

        if selected_text and self.on_hotkey_callback:
            self.on_hotkey_callback(selected_text)

        return False  # Don't repeat

    def _get_selected_text(self) -> Optional[str]:
        """Get currently selected text from PRIMARY clipboard.

        Returns:
            Selected text or None
        """
        try:
            # Try using xclip for X11 systems
            result = subprocess.run(
                ['xclip', '-o', '-selection', 'primary'],
                capture_output=True,
                text=True,
                timeout=1
            )

            if result.returncode == 0:
                text = result.stdout.strip()
                if text:
                    return text

        except (subprocess.TimeoutExpired, FileNotFoundError):
            # xclip not available or timed out
            pass

        # Fallback: Try wl-paste for Wayland
        try:
            result = subprocess.run(
                ['wl-paste', '-p'],
                capture_output=True,
                text=True,
                timeout=1
            )

            if result.returncode == 0:
                text = result.stdout.strip()
                if text:
                    return text

        except (subprocess.TimeoutExpired, FileNotFoundError):
            # wl-paste not available
            pass

        # Last resort: Try GTK clipboard (regular clipboard, not PRIMARY)
        try:
            display = Gdk.Display.get_default()
            clipboard = display.get_clipboard()

            # Note: GTK4's clipboard API is async, this is a simplified version
            # In production, you'd use read_text_async
            # For now, return None and handle this case separately

        except Exception as e:
            print(f"Error getting clipboard: {e}")

        return None

    def set_callback(self, callback: Callable):
        """Set the callback for when hotkey is pressed.

        Args:
            callback: Function to call with selected text
        """
        self.on_hotkey_callback = callback

    def set_hotkey(self, ctrl: bool = True, alt: bool = True,
                   shift: bool = False, key: str = 't'):
        """Configure the hotkey combination.

        Args:
            ctrl: Include Ctrl modifier
            alt: Include Alt modifier
            shift: Include Shift modifier
            key: Key character (single letter)
        """
        self.hotkey_combination = set()

        if ctrl:
            self.hotkey_combination.add(Key.ctrl_l)
        if alt:
            self.hotkey_combination.add(Key.alt_l)
        if shift:
            self.hotkey_combination.add(Key.shift_l)

        self.hotkey_combination.add(KeyCode.from_char(key.lower()))

        print(f"Hotkey set to: " +
              f"{'Ctrl+' if ctrl else ''}" +
              f"{'Alt+' if alt else ''}" +
              f"{'Shift+' if shift else ''}" +
              f"{key.upper()}")


class ClipboardMonitor:
    """Alternative approach: Monitor clipboard for changes."""

    def __init__(self, on_selection_callback: Optional[Callable] = None):
        """Initialize clipboard monitor.

        Args:
            on_selection_callback: Function to call when selection changes
        """
        self.on_selection_callback = on_selection_callback
        self.last_text = ""
        self.monitoring = False
        self.monitor_thread = None

    def start(self):
        """Start monitoring clipboard."""
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()

    def stop(self):
        """Stop monitoring clipboard."""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1)

    def _monitor_loop(self):
        """Monitor loop running in separate thread."""
        import time

        while self.monitoring:
            # Check clipboard every 500ms
            time.sleep(0.5)

            # Get current clipboard content
            # This would need to be implemented with actual clipboard access

    def set_callback(self, callback: Callable):
        """Set the selection callback.

        Args:
            callback: Function to call with selected text
        """
        self.on_selection_callback = callback


if __name__ == '__main__':
    # Test the hotkey listener
    def on_translation_requested(text):
        print(f"Translation requested for: '{text}'")

    listener = HotkeyListener(on_hotkey_callback=on_translation_requested)

    print("Starting hotkey listener test...")
    print("Press Ctrl+Alt+T after selecting some text")
    print("Press Ctrl+C to exit")

    try:
        listener.start()

        # Keep the main thread alive
        import time
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping...")
        listener.stop()
