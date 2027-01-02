"""
Glidify Windows 11 — Native Desktop Launcher
Starts the low-level mouse hook, system tray, and native Tkinter GUI.
"""

import sys
import os
import time
import threading
from PIL import Image

# Dynamic path resolution for PyInstaller
if getattr(sys, "frozen", False):
    bundle_dir = sys._MEIPASS
    current_dir = os.path.dirname(sys.executable)
else:
    bundle_dir = os.path.dirname(os.path.abspath(__file__))
    current_dir = bundle_dir

sys.path.insert(0, bundle_dir)

from core.hook import hook_manager
from gui import launch_gui

def get_tray_icon_image():
    icon_path = os.path.join(bundle_dir, "assets", "icons", "32x32.png")
    if os.path.exists(icon_path):
        try:
            return Image.open(icon_path)
        except Exception:
            pass
    return Image.new("RGBA", (32, 32), (56, 189, 248, 255))

def setup_system_tray(gui_app, root):
    try:
        import pystray
        from pystray import MenuItem as item

        def on_open_settings(icon, item):
            root.after(0, gui_app.show_from_tray)

        def on_toggle(icon, item):
            def _do_toggle():
                gui_app._toggle_power()
                status = "Active" if hook_manager.is_enabled else "Paused"
                icon.title = f"Glidify ({status})"
            root.after(0, _do_toggle)

        def on_exit(icon, item):
            hook_manager.stop()

            def _force_exit():
                time.sleep(2.0)
                os._exit(0)

            threading.Thread(target=_force_exit, daemon=True).start()
            root.after(0, root.quit)
            icon.stop()

        menu = (
            item("Settings & Tuning", on_open_settings, default=True),
            item("Toggle Active", on_toggle),
            item("Exit Glidify", on_exit)
        )

        tray_icon = pystray.Icon("Glidify", get_tray_icon_image(), "Glidify (Active)", menu)
        tray_thread = threading.Thread(target=tray_icon.run, daemon=True)
        tray_thread.start()
    except Exception as e:
        print(f"[Glidify Tray] System tray fallback: {e}")

def _enable_dpi_awareness() -> None:
    """Enable DPI awareness on Windows 11 so Tkinter renders sharply on scaled displays."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            import ctypes

            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def _set_app_user_model_id(app_id: str = "Haistellar.Glidify.App") -> None:
    """Assign an explicit AppUserModelID so Windows 11 taskbar uses Glidify's icon cleanly."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
    except Exception:
        pass


_MUTEX_HANDLE = None


def _acquire_single_instance_mutex(name: str = "Local\\HaistellarGlidifySingleInstance") -> bool:
    """Return True if this is the only running Glidify instance; otherwise focus existing window."""
    global _MUTEX_HANDLE
    if sys.platform != "win32":
        return True
    try:
        import ctypes
        from ctypes import wintypes

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
        kernel32.CreateMutexW.restype = wintypes.HANDLE
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL
        user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
        user32.FindWindowW.restype = wintypes.HWND
        user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.ShowWindow.restype = wintypes.BOOL
        user32.SetForegroundWindow.argtypes = [wintypes.HWND]
        user32.SetForegroundWindow.restype = wintypes.BOOL

        handle = kernel32.CreateMutexW(None, False, name)
        if not handle:
            return True
        last_err = ctypes.get_last_error()
        if last_err == 183:  # ERROR_ALREADY_EXISTS
            hwnd = user32.FindWindowW(None, "Glidify — Windows 11")
            if hwnd:
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE
                user32.SetForegroundWindow(hwnd)
            kernel32.CloseHandle(handle)
            return False
        _MUTEX_HANDLE = handle
    except Exception:
        return True
    return True


def main():
    _enable_dpi_awareness()
    _set_app_user_model_id()
    if not _acquire_single_instance_mutex():
        sys.exit(0)

    print("[Glidify] Starting background input hook...")
    hook_manager.start()

    print("[Glidify] Launching native Windows 11 GUI...")
    root, gui_app = launch_gui()

    # System Tray Integration
    setup_system_tray(gui_app, root)

    # Check start minimized argument or setting
    start_minimized = hook_manager.settings.start_minimized or ("--minimized" in sys.argv)
    if start_minimized:
        root.withdraw()
    else:
        root.deiconify()

    # Run native desktop GUI main loop with guaranteed clean teardown
    try:
        root.mainloop()
    finally:
        hook_manager.stop()
        try:
            root.destroy()
        except Exception:
            pass

if __name__ == "__main__":
    main()
