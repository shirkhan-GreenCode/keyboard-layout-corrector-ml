
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# core/layout_mapper.py

from layouts.persian_profile import PERSIAN_LAYOUT


CHAR_NORMALIZATION_MAP = {
    # Arabic/Persian variants
    "ي": "ی",
    "ى": "ی",
    "ك": "ک",
    "ة": "ه",
    "ۀ": "ه",
    "ؤ": "و",
    "أ": "ا",
    "إ": "ا",
    "ٱ": "ا",

    # invisible / spacing
    "\u200c": "",   # ZWNJ
    "\u200f": "",   # RTL mark
    "\u200e": "",   # LTR mark
}


# این‌ها را نمی‌خواهیم در reverse map وارد کنیم
# چون با کلیدهای واقعی تایپ فارسی تداخل ایجاد می‌کنند
REVERSE_EXCLUDED_FA_CHARS = {
    "،",
    "؛",
    "؟",
}


def normalize_layout_text(text: str) -> str:
    result = []
    for ch in text:
        result.append(CHAR_NORMALIZATION_MAP.get(ch, ch))
    return "".join(result)


class LayoutMapper:
    def __init__(self, profile: dict):
        self.profile = profile

        self.normal_map = profile.get("normal", {})
        self.shift_map = profile.get("shift", {})

        self.reverse_normal_map = self._build_reverse_map(self.normal_map)
        self.reverse_shift_map = self._build_reverse_map(self.shift_map)

    def _build_reverse_map(self, mapping: dict) -> dict:
        reverse = {}

        for fa_char, en_key in mapping.items():
            fa_char = CHAR_NORMALIZATION_MAP.get(fa_char, fa_char)

            # punctuationهای نمایشی را وارد reverse نکن
            if fa_char in REVERSE_EXCLUDED_FA_CHARS:
                continue

            # اگر قبلا چیزی ثبت شده، overwrite نکن
            # تا حروف اصلی اولویت داشته باشند
            if en_key not in reverse:
                reverse[en_key] = fa_char

        return reverse

    def fa_char_to_en_key(self, ch: str) -> str:
        ch = CHAR_NORMALIZATION_MAP.get(ch, ch)

        if ch in self.normal_map:
            return self.normal_map[ch]

        if ch in self.shift_map:
            return self.shift_map[ch]

        return ch

    def en_key_to_fa_char(self, ch: str) -> str:
        if ch in self.reverse_normal_map:
            return self.reverse_normal_map[ch]

        if ch in self.reverse_shift_map:
            return self.reverse_shift_map[ch]

        return ch

    def convert_fa_to_en_layout(self, text: str) -> str:
        text = normalize_layout_text(text)
        return "".join(self.fa_char_to_en_key(ch) for ch in text)

    def convert_en_to_fa_layout(self, text: str) -> str:
        result = []

        for ch in text:
            if ch in self.reverse_shift_map:
                result.append(self.reverse_shift_map[ch])
            else:
                lower_ch = ch.lower()
                if lower_ch in self.reverse_normal_map:
                    result.append(self.reverse_normal_map[lower_ch])
                elif lower_ch in self.reverse_shift_map:
                    result.append(self.reverse_shift_map[lower_ch])
                else:
                    result.append(ch)

        return "".join(result)


DEFAULT_LAYOUT_MAPPER = LayoutMapper(PERSIAN_LAYOUT)