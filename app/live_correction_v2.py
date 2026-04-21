
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# app/live_correction_v2.py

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

# US physical key map from scan_code -> key text
# این map برای MVP کافی است
SCAN_CODE_TO_KEY = {
    2: "1", 3: "2", 4: "3", 5: "4", 6: "5", 7: "6", 8: "7", 9: "8", 10: "9", 11: "0",
    12: "-", 13: "=",
    16: "q", 17: "w", 18: "e", 19: "r", 20: "t", 21: "y", 22: "u", 23: "i", 24: "o", 25: "p",
    26: "[", 27: "]",
    30: "a", 31: "s", 32: "d", 33: "f", 34: "g", 35: "h", 36: "j", 37: "k", 38: "l",
    39: ";", 40: "'", 43: "\\",
    44: "z", 45: "x", 46: "c", 47: "v", 48: "b", 49: "n", 50: "m",
    51: ",", 52: ".", 53: "/",
}


class LiveCorrectorV2:
    def __init__(self):
        self.engine = HybridCorrectionEngine()
        self.enabled = True
        self.injecting = False

        # دو بافر:
        # 1) raw physical keys for EN->FA
        # 2) visible text buffer for FA->EN
        self.raw_buffer = ""
        self.visible_buffer = ""
        self.last_separator = None

    def toggle(self):
        self.enabled = not self.enabled
        print(f"[LiveCorrectionV2] {'ON' if self.enabled else 'OFF'}")

    def reset_buffers(self):
        self.raw_buffer = ""
        self.visible_buffer = ""
        self.last_separator = None

    def handle_key(self, event):
        if event.event_type != "up":
            return

        if self.injecting:
            return

        key = event.name
        scan = event.scan_code

        if key == "f8":
            self.toggle()
            return

        if not self.enabled:
            return

        if key == "backspace":
            self.raw_buffer = self.raw_buffer[:-1]
            self.visible_buffer = self.visible_buffer[:-1]
            print(f"[DEBUG] backspace -> raw='{self.raw_buffer}' visible='{self.visible_buffer}'")
            return

        if key in RESET_KEYS:
            print(f"[DEBUG] reset key '{key}'")
            self.reset_buffers()
            return

        if key in SEPARATORS:
            self.last_separator = SEPARATORS[key]
            print(f"[DEBUG] separator='{key}' raw='{self.raw_buffer}' visible='{self.visible_buffer}'")
            self.process_buffers_after_separator()
            return

        # visible buffer = چیزی که keyboard می‌گوید
        if len(key) == 1:
            self.visible_buffer += key

        # raw buffer = based on scan code US map
        if scan in SCAN_CODE_TO_KEY:
            self.raw_buffer += SCAN_CODE_TO_KEY[scan]

        print(f"[DEBUG] key='{key}' scan={scan} -> raw='{self.raw_buffer}' visible='{self.visible_buffer}'")

    def process_buffers_after_separator(self):
        raw_token = self.raw_buffer
        visible_token = self.visible_buffer
        separator = self.last_separator

        self.reset_buffers()

        if not raw_token.strip() and not visible_token.strip():
            print("[DEBUG] empty token(s), skipping")
            return

        time.sleep(0.02)

        # دو فرضیه:
        # hypothesis 1: visible token is real visible text (good for FA->EN)
        visible_result = self.engine.correct_text(visible_token) if visible_token else None
        visible_corrected = visible_result["corrected_text"] if visible_result else visible_token

        # hypothesis 2: raw token is what user physically typed (good for EN->FA)
        raw_result = self.engine.correct_text(raw_token) if raw_token else None
        raw_corrected = raw_result["corrected_text"] if raw_result else raw_token

        print(f"[DEBUG] visible input='{visible_token}' -> '{visible_corrected}'")
        print(f"[DEBUG] raw input='{raw_token}' -> '{raw_corrected}'")

        # تصمیم:
        # اگر visible تغییر کرده، یعنی FA->EN
        # اگر raw تغییر کرده و visible تغییری نکرده، یعنی EN->FA
        chosen_original = visible_token
        chosen_corrected = visible_token

        if visible_token and visible_corrected != visible_token:
            chosen_original = visible_token
            chosen_corrected = visible_corrected
            print("[DEBUG] chosen path = visible (FA->EN)")
        elif raw_token and raw_corrected != raw_token:
            chosen_original = visible_token
            chosen_corrected = raw_corrected
            print("[DEBUG] chosen path = raw (EN->FA)")
        else:
            print("[DEBUG] no change, skipping replacement")
            return

        self.injecting = True
        old_clipboard = None

        try:
            # token visible on screen + separator را پاک می‌کنیم
            for _ in range(len(chosen_original) + 1):
                keyboard.send("backspace")

            try:
                old_clipboard = pyperclip.paste()
            except Exception:
                old_clipboard = None

            pyperclip.copy(chosen_corrected)
            time.sleep(0.03)
            keyboard.send("ctrl+v")
            time.sleep(0.03)

            if separator == " ":
                keyboard.write(" ")
            elif separator == "\n":
                keyboard.send("enter")
            elif separator == "\t":
                keyboard.send("tab")

            print(f"[DEBUG] replacement done -> '{chosen_corrected}'")

        finally:
            try:
                if old_clipboard is not None:
                    pyperclip.copy(old_clipboard)
            except Exception:
                pass

            time.sleep(0.05)
            self.injecting = False


def main():
    print("Live correction V2 started.")
    print("Press F8 to toggle ON/OFF.")
    print("Recommended first test: Notepad")

    lc = LiveCorrectorV2()
    keyboard.hook(lc.handle_key)
    keyboard.wait()


if __name__ == "__main__":
    main()