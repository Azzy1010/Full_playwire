import os
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from Playwire import *

if __name__ == "__main__":
    # On Windows, the taskbar identifies/groups running apps by an "AppUserModelID",
    # not by the window icon. Without setting one explicitly, Windows treats this
    # process as plain python.exe/pythonw.exe and shows the Python interpreter's
    # icon in the taskbar - even though setWindowIcon() correctly sets the title
    # bar icon. This must be set BEFORE the QApplication is created.
    if sys.platform == "win32":
        import ctypes
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "TestRunner.GUI.App.1"
            )
        except Exception:
            pass

    app = QApplication(sys.argv)

    # Also set the icon on the QApplication itself (not just the window). This
    # is what the taskbar/Alt+Tab switcher actually reads on Windows; the
    # per-window icon set inside TestRunner._update_logo_icon() covers the
    # title bar but isn't always picked up by the taskbar on its own.
    app_icon_path = TestRunner._resolve_asset_path("logo_dark.png")
    if os.path.exists(app_icon_path):
        app.setWindowIcon(QIcon(app_icon_path))

    # ── locate the Playwire.io logo for the splash ───────────────────────────
    # Priority: splashscreen.png (full logo+text), then icon-only variants.
    _script_dir = os.path.dirname(os.path.abspath(__file__))
    _logo_candidates = [
        os.path.join(_script_dir,   "icons", "splashscreen.png"),
        os.path.join(os.getcwd(),   "icons", "splashscreen.png"),
        os.path.join(_script_dir,   "icons", "logo_dark.png"),
        os.path.join(os.getcwd(),   "icons", "logo_dark.png"),
        os.path.join(_script_dir,   "icons", "logo_light.png"),
        os.path.join(os.getcwd(),   "icons", "logo_light.png"),
    ]
    _splash_logo = next((p for p in _logo_candidates if os.path.exists(p)), None)

    # ── keep a reference so the window isn't GC'd before it shows ────────────
    _main_window = None

    def _launch_main():
        global _main_window
        _main_window = TestRunner()
        _main_window.show()

    splash = SplashScreen(on_finished=_launch_main, logo_path=_splash_logo)
    splash.show()

    sys.exit(app.exec())