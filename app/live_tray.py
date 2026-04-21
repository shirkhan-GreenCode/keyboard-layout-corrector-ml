
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# app/live_tray.py

import sys
import threading
from pathlib import Path

from PIL import Image
import pystray

from app.live_correction_safe import LiveCorrectorSafe


def get_base_path() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


BASE_DIR = get_base_path()
ICON_PATH = BASE_DIR / "assets" / "app.ico"


class TrayApp:
    def __init__(self):
        self.corrector = LiveCorrectorSafe()

    
        self.thread = threading.Thread(target=self.corrector.run, daemon=True)
        self.thread.start()

        self.icon = pystray.Icon(
            "LayoutCorrector",
            self.load_icon(),
            "Layout Corrector Live",
            self.create_menu()
        )

    def load_icon(self):
        try:
            return Image.open(ICON_PATH)
        except Exception:
            return Image.new("RGB", (64, 64), color="black")

    def create_menu(self):
        return pystray.Menu(
            pystray.MenuItem("Toggle (F8)", self.toggle),
            pystray.MenuItem("Reset Buffers (F9)", self.reset_buffers),
            pystray.MenuItem("Exit", self.exit_app),
        )

    def toggle(self, icon, item):
        self.corrector.toggle()

    def reset_buffers(self, icon, item):
        self.corrector.reset_buffers()
        self.corrector.write_log("Buffers reset from tray menu.")

    def exit_app(self, icon, item):
        self.corrector.write_log("Tray app exit requested.")
        icon.stop()

    def run(self):
        self.icon.run()


def main():
    app = TrayApp()
    app.run()


if __name__ == "__main__":
    main()