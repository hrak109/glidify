"""
Glidify Windows Startup Registry Helper
Manages HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run for per-user autostart.
"""

import os
import sys

RUN_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_VALUE_NAME = "Glidify"


def get_launch_command() -> str:
    """Return the command string used to launch Glidify minimized at Windows login."""
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" --minimized'
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    launcher_py = os.path.join(base_dir, "launcher.py")
    return f'"{sys.executable}" "{launcher_py}" --minimized'


def is_windows_autostart_enabled() -> bool:
    """Return True if the Glidify Windows Run registry entry exists."""
    if sys.platform != "win32":
        return False
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, APP_VALUE_NAME)
            return True
    except OSError:
        return False


def set_windows_autostart(enabled: bool) -> bool:
    """Create or remove the Glidify Windows Run registry entry. Returns True on success."""
    if sys.platform != "win32":
        return False
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, APP_VALUE_NAME, 0, winreg.REG_SZ, get_launch_command())
            else:
                try:
                    winreg.DeleteValue(key, APP_VALUE_NAME)
                except FileNotFoundError:
                    pass
        return True
    except OSError as e:
        print(f"[Glidify] Failed to update Windows autostart registry: {e}")
        return False
