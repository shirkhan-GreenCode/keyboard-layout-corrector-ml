
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# app/live_correction.py

import time
import keyboard
import pyperclip

from app.engine import HybridCorrectionEngine


SEPARATORS = {
    "space": " ",
    "enter": "\n",
    "tab": "\t",
}

RESET_KEYS = {
    "esc", "left", "right", "up", "down",
    "home", "end", "page up", "page down"
}


class LiveCorrector:
    def __init__(self):
        self.engine = HybridCorrectionEngine()
        self.enabled = True
        self.buffer = ""
        self.injecting = False
        self.last_separator = None

    def toggle(self):
        self.enabled = not self.enabled
        print(f"[LiveCorrection] {'ON' if self.enabled else 'OFF'}")

    def reset_buffer(self):
        self.buffer = ""
        self.last_separator = None

    def handle_key(self, event):
        if event.event_type != "up":
            return

        if self.injecting:
            return

        key = event.name

        if key == "f8":
            self.toggle()
            return

        if not self.enabled:
            return

        if key == "backspace":
            self.buffer = self.buffer[:-1]
            return

        if key in RESET_KEYS:
            self.reset_buffer()
            return

        if key in SEPARATORS:
            self.last_separator = SEPARATORS[key]
            self.process_buffer_after_separator()
            return

        # فقط keyهای تایپی تک‌کاراکتری
        if len(key) == 1:
            self.buffer += key
            return

    def process_buffer_after_separator(self):
        token = self.buffer
        separator = self.last_separator

        self.buffer = ""
        self.last_separator = None

        if not token.strip():
            return

        time.sleep(0.02)

        result = self.engine.correct_text(token)
        corrected = result["corrected_text"]

        if corrected == token:
            return

        self.injecting = True
        old_clipboard = None

        try:
            # token + separator را پاک می‌کنیم
            for _ in range(len(token) + 1):
                keyboard.send("backspace")

            # clipboard قبلی را ذخیره کن
            try:
                old_clipboard = pyperclip.paste()
            except Exception:
                old_clipboard = None

            # متن اصلاح‌شده را paste کن
            pyperclip.copy(corrected)
            time.sleep(0.02)
            keyboard.send("ctrl+v")
            time.sleep(0.02)

            # separator را برگردان
            if separator == " ":
                keyboard.write(" ")
            elif separator == "\n":
                keyboard.send("enter")
            elif separator == "\t":
                keyboard.send("tab")

        finally:
            # clipboard قبلی را restore کن
            try:
                if old_clipboard is not None:
                    pyperclip.copy(old_clipboard)
            except Exception:
                pass

            time.sleep(0.05)
            self.injecting = False


def main():
    print("Live correction started.")
    print("Press F8 to toggle ON/OFF.")
    print("Recommended first test: Notepad")

    lc = LiveCorrector()
    keyboard.hook(lc.handle_key)
    keyboard.wait()


if __name__ == "__main__":
    main()