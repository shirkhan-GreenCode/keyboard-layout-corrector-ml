
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# core/converter.py

from core.layout_mapper import DEFAULT_LAYOUT_MAPPER


def convert_word_fa_to_en_layout(word: str) -> str:
    return DEFAULT_LAYOUT_MAPPER.convert_fa_to_en_layout(word)