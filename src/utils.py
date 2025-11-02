"""Utility functions for the translator application."""

import os
from typing import Tuple, Optional
import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
from gi.repository import Gtk, Gdk


def get_selected_text() -> Optional[str]:
    """Get currently selected text from PRIMARY clipboard.

    Returns:
        Selected text or None if clipboard is empty
    """
    try:
        display = Gdk.Display.get_default()
        clipboard = display.get_primary_clipboard()

        if clipboard:
            # This is a simplified version - in practice, you'd need to
            # handle this asynchronously with clipboard.read_text_async()
            # For now, we'll use a synchronous approach
            return None  # Placeholder - needs async implementation

        return None
    except Exception as e:
        print(f"Error getting selected text: {e}")
        return None


def get_mouse_position() -> Tuple[int, int]:
    """Get current mouse cursor position.

    Returns:
        Tuple of (x, y) coordinates
    """
    import subprocess

    # Try xdotool first (works on X11)
    try:
        result = subprocess.run(
            ['xdotool', 'getmouselocation', '--shell'],
            capture_output=True,
            text=True,
            timeout=0.5
        )

        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            x, y = 0, 0
            for line in lines:
                if line.startswith('X='):
                    x = int(line.split('=')[1])
                elif line.startswith('Y='):
                    y = int(line.split('=')[1])
            return (x, y)
    except (subprocess.TimeoutExpired, FileNotFoundError, ValueError):
        pass

    # Try python-xlib (X11)
    try:
        from Xlib import display
        d = display.Display()
        root = d.screen().root
        pointer = root.query_pointer()
        return (pointer.root_x, pointer.root_y)
    except:
        pass

    # Fallback: return screen center
    return (960, 540)


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to a maximum length.

    Args:
        text: Text to truncate
        max_length: Maximum length

    Returns:
        Truncated text with ellipsis if needed
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def format_timestamp(timestamp: str) -> str:
    """Format a timestamp for display.

    Args:
        timestamp: ISO format timestamp string

    Returns:
        Human-readable date string
    """
    from datetime import datetime

    try:
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        now = datetime.now()

        # If today, show time
        if dt.date() == now.date():
            return dt.strftime('%H:%M')

        # If this year, show month and day
        if dt.year == now.year:
            return dt.strftime('%B %d')

        # Otherwise show full date
        return dt.strftime('%B %d, %Y')
    except:
        return timestamp


def ensure_directory(path: str):
    """Ensure a directory exists, creating it if necessary.

    Args:
        path: Directory path
    """
    os.makedirs(path, exist_ok=True)


def get_config_dir() -> str:
    """Get the application configuration directory.

    Returns:
        Path to config directory
    """
    config_home = os.environ.get('XDG_CONFIG_HOME',
                                 os.path.join(os.path.expanduser('~'), '.config'))
    config_dir = os.path.join(config_home, 'gnome-translator')
    ensure_directory(config_dir)
    return config_dir


def get_data_dir() -> str:
    """Get the application data directory.

    Returns:
        Path to data directory
    """
    data_home = os.environ.get('XDG_DATA_HOME',
                               os.path.join(os.path.expanduser('~'), '.local', 'share'))
    data_dir = os.path.join(data_home, 'gnome-translator')
    ensure_directory(data_dir)
    return data_dir


def sanitize_text(text: str) -> str:
    """Sanitize text for display (remove extra whitespace, etc.).

    Args:
        text: Text to sanitize

    Returns:
        Sanitized text
    """
    # Remove leading/trailing whitespace
    text = text.strip()

    # Replace multiple spaces with single space
    import re
    text = re.sub(r'\s+', ' ', text)

    return text
