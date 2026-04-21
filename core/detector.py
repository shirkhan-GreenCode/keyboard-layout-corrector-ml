
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# core/detector.py

import sys
from pathlib import Path


def get_base_path() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent

import re
from pathlib import Path
from core.converter import convert_word_fa_to_en_layout


BASE_DIR = get_base_path()
LEXICON_DIR = BASE_DIR / "lexicons"


def load_wordlist(filepath: Path) -> set[str]:
    words = set()

    if not filepath.exists():
        return words

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            word = line.strip().lower()
            if word:
                words.add(word)

    return words


ENGLISH_WORDS = load_wordlist(LEXICON_DIR / "english_words_combined.txt")
TECHNICAL_WORDS = load_wordlist(LEXICON_DIR / "technical_words.txt")
ALL_ENGLISH_WORDS = ENGLISH_WORDS | TECHNICAL_WORDS


def contains_persian(text: str) -> bool:
    return any('\u0600' <= ch <= '\u06FF' for ch in text)

def is_english_only(text: str) -> bool:
    return text.isascii() and text.isalpha()


def normalize_english_word(word: str) -> str:
    return re.sub(r"^[^a-zA-Z]+|[^a-zA-Z]+$", "", word)


def is_valid_english_word(word: str) -> bool:
    if not word:
        return False
    return word.lower() in ALL_ENGLISH_WORDS


def should_convert_word(word: str) -> bool:
    if not contains_persian(word):
        return False

    converted = convert_word_fa_to_en_layout(word)
    normalized = normalize_english_word(converted)

    return is_valid_english_word(normalized)


def correct_word(word: str) -> str:
    if should_convert_word(word):
        return convert_word_fa_to_en_layout(word)
    return word

def is_english_only(text: str) -> bool:
    return text.isascii() and text.isalpha()


def is_english_layout_candidate(text: str) -> bool:
    """
    Accepts English letters plus punctuation keys that are meaningful
    in Persian keyboard reverse mapping.
    """
    if not text:
        return False

    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ[]\\;',./")

    return all(ch in allowed for ch in text)