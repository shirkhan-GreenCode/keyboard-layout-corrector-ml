
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# ml/build_large_lexicon.py

from pathlib import Path
from wordfreq import top_n_list


BASE_DIR = Path(__file__).resolve().parent.parent
LEXICON_DIR = BASE_DIR / "lexicons"

GENERAL_PATH = LEXICON_DIR / "english_words_large.txt"
TECHNICAL_SOURCE_PATH = LEXICON_DIR / "technical_words.txt"
COMBINED_PATH = LEXICON_DIR / "english_words_combined.txt"

TOP_N = 50000  # می‌تونی بعدا 100000 هم بگذاری


def normalize_words(words: list[str]) -> list[str]:
    cleaned = []

    for word in words:
        word = word.strip().lower()

        if not word:
            continue

        # فقط واژه‌های الفبایی ساده
        if word.isascii() and word.replace("-", "").isalpha():
            cleaned.append(word)

    return cleaned


def load_text_wordlist(path: Path) -> set[str]:
    if not path.exists():
        return set()

    words = set()
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            word = line.strip().lower()
            if word:
                words.add(word)

    return words


def save_wordlist(words: set[str], path: Path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for word in sorted(words):
            f.write(word + "\n")


def main() -> None:
    LEXICON_DIR.mkdir(parents=True, exist_ok=True)

    print("Building large general English lexicon from wordfreq...")
    general_words = set(normalize_words(top_n_list("en", TOP_N)))

    print(f"General words collected: {len(general_words)}")
    save_wordlist(general_words, GENERAL_PATH)

    technical_words = load_text_wordlist(TECHNICAL_SOURCE_PATH)
    print(f"Technical words loaded: {len(technical_words)}")

    combined_words = general_words | technical_words
    print(f"Combined words total: {len(combined_words)}")

    save_wordlist(combined_words, COMBINED_PATH)

    print(f"Saved general lexicon to: {GENERAL_PATH}")
    print(f"Saved combined lexicon to: {COMBINED_PATH}")


if __name__ == "__main__":
    main()