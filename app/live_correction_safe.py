
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# app/live_correction_safe.py

import time
from pathlib import Path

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

SHIFTED_SCAN_CODE_TO_KEY = {
    2: "!", 3: "@", 4: "#", 5: "$", 6: "%", 7: "^", 8: "&", 9: "*", 10: "(", 11: ")",
    12: "_", 13: "+",
    16: "Q", 17: "W", 18: "E", 19: "R", 20: "T", 21: "Y", 22: "U", 23: "I", 24: "O", 25: "P",
    26: "{", 27: "}",
    30: "A", 31: "S", 32: "D", 33: "F", 34: "G", 35: "H", 36: "J", 37: "K", 38: "L",
    39: ":", 40: '"', 43: "|",
    44: "Z", 45: "X", 46: "C", 47: "V", 48: "B", 49: "N", 50: "M",
    51: "<", 52: ">", 53: "?",
}


import sys
from pathlib import Path


def get_runtime_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


BASE_DIR = get_runtime_base_dir()
OUTPUT_DIR = BASE_DIR / "output"
LOG_PATH = OUTPUT_DIR / "live_correction_log.txt"


class LiveCorrectorSafe:
    def __init__(self):
        self.engine = HybridCorrectionEngine()
        self.enabled = True
        self.injecting = False

        self.raw_buffer = ""
        self.visible_buffer = ""
        self.last_separator = None
        self.shift_pressed = False

        self.write_log("LiveCorrectorSafe initialized.")

    def write_log(self, text: str):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{timestamp}] {text}\n"

        print(text)

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        with open(LOG_PATH, "a", encoding="utf-8") as f:
             f.write(line)
    def toggle(self):
        self.enabled = not self.enabled
        self.write_log(f"Live correction {'ON' if self.enabled else 'OFF'}")

    def reset_buffers(self):
        self.raw_buffer = ""
        self.visible_buffer = ""
        self.last_separator = None

    def handle_key(self, event):
        if self.injecting:
            return

        key = event.name
        scan = event.scan_code

        # track shift
        if key in ("shift", "left shift", "right shift"):
            self.shift_pressed = (event.event_type == "down")
            return

        if event.event_type != "up":
            return

        if key == "f8":
            self.toggle()
            return

        if key == "f9":
            self.reset_buffers()
            self.write_log("Buffers manually reset.")
            return

        if not self.enabled:
            return

        if key == "backspace":
            self.raw_buffer = self.raw_buffer[:-1]
            self.visible_buffer = self.visible_buffer[:-1]
            return

        if key in RESET_KEYS:
            self.reset_buffers()
            return

        if key in SEPARATORS:
            self.last_separator = SEPARATORS[key]
            self.process_buffers_after_separator()
            return

        if len(key) == 1:
            self.visible_buffer += key

        if self.shift_pressed and scan in SHIFTED_SCAN_CODE_TO_KEY:
            self.raw_buffer += SHIFTED_SCAN_CODE_TO_KEY[scan]
        elif scan in SCAN_CODE_TO_KEY:
            self.raw_buffer += SCAN_CODE_TO_KEY[scan]

    def process_buffers_after_separator(self):
        raw_token = self.raw_buffer
        visible_token = self.visible_buffer
        separator = self.last_separator

        self.reset_buffers()

        if not raw_token.strip() and not visible_token.strip():
            return

        time.sleep(0.02)

        visible_result = self.engine.correct_text(visible_token) if visible_token else None
        visible_corrected = visible_result["corrected_text"] if visible_result else visible_token

        raw_result = self.engine.correct_text(raw_token) if raw_token else None
        raw_corrected = raw_result["corrected_text"] if raw_result else raw_token

        chosen_original = visible_token
        chosen_corrected = visible_token
        chosen_mode = "NONE"

        if visible_token and visible_corrected != visible_token:
            chosen_original = visible_token
            chosen_corrected = visible_corrected
            chosen_mode = "VISIBLE_FA2EN"
        elif raw_token and raw_corrected != raw_token:
            chosen_original = visible_token
            chosen_corrected = raw_corrected
            chosen_mode = "RAW_EN2FA"
        else:
            return

        self.write_log(
            f"token visible='{visible_token}' raw='{raw_token}' -> "
            f"corrected='{chosen_corrected}' via {chosen_mode}"
        )

        self.injecting = True
        old_clipboard = None

        try:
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

        finally:
            try:
                if old_clipboard is not None:
                    pyperclip.copy(old_clipboard)
            except Exception:
                pass

            time.sleep(0.05)
            self.injecting = False

    def run(self):
        self.write_log("Live correction safe mode started.")
        self.write_log("F8: toggle ON/OFF")
        self.write_log("F9: reset buffers")
        keyboard.hook(self.handle_key)
        keyboard.wait()


def main():
    lc = LiveCorrectorSafe()
    lc.run()


if __name__ == "__main__":
    main()