
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# core/reverse_converter.py

from core.layout_mapper import DEFAULT_LAYOUT_MAPPER


def convert_word_en_to_fa_layout(word: str) -> str:
    return DEFAULT_LAYOUT_MAPPER.convert_en_to_fa_layout(word)