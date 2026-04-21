
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# ml/features.py

import json
import re
from pathlib import Path

from core.converter import convert_word_fa_to_en_layout
from core.detector import contains_persian, normalize_english_word, ALL_ENGLISH_WORDS


def load_jsonl(filepath: Path) -> list[dict]:
    records = []

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))

    return records


def save_jsonl(records: list[dict], filepath: Path) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        for item in records:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")


def has_digit(text: str) -> bool:
    return any(ch.isdigit() for ch in text)


def is_persian_only(text: str) -> bool:
    if not text:
        return False

    has_persian = False
    for ch in text:
        if ch.isspace():
            continue
        if '\u0600' <= ch <= '\u06FF':
            has_persian = True
        else:
            return False

    return has_persian


def is_english_only(text: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z]+", text))


def is_valid_english_candidate(word: str) -> bool:
    normalized = normalize_english_word(word)
    if not normalized:
        return False
    return normalized.lower() in ALL_ENGLISH_WORDS


def count_persian_chars(text: str) -> int:
    return sum(1 for ch in text if '\u0600' <= ch <= '\u06FF')


def count_ascii_letters(text: str) -> int:
    return sum(1 for ch in text if ('a' <= ch.lower() <= 'z'))


def safe_prefix(text: str, n: int) -> str:
    return text[:n] if len(text) >= n else text


def safe_suffix(text: str, n: int) -> str:
    return text[-n:] if len(text) >= n else text


def build_token_shape(text: str) -> str:
    """
    Maps chars to a coarse shape:
    P = Persian
    E = English letter
    D = Digit
    O = Other
    """
    shape = []

    for ch in text:
        if '\u0600' <= ch <= '\u06FF':
            shape.append("P")
        elif ('a' <= ch.lower() <= 'z'):
            shape.append("E")
        elif ch.isdigit():
            shape.append("D")
        else:
            shape.append("O")

    return "".join(shape)


def count_vowel_like_chars(text: str) -> int:
    vowels = set("aeiou")
    return sum(1 for ch in text.lower() if ch in vowels)


def count_consonant_like_chars(text: str) -> int:
    return sum(1 for ch in text.lower() if ('a' <= ch <= 'z') and ch not in "aeiou")


def char_bigrams(text: str) -> str:
    """
    Returns space-separated bigrams so DictVectorizer can treat it as a categorical feature string.
    Example: 'python' -> 'py yt th ho on'
    """
    if len(text) < 2:
        return text
    grams = [text[i:i+2] for i in range(len(text) - 1)]
    return " ".join(grams)


def build_token_features(sentence_tokens: list[dict], index: int, sentence_text: str, sentence_id: int) -> dict:
    token_info = sentence_tokens[index]
    token = token_info["token"]
    label = token_info["label"]
    corrected = token_info["corrected"]

    prev_token = sentence_tokens[index - 1]["token"] if index > 0 else "<START>"
    next_token = sentence_tokens[index + 1]["token"] if index < len(sentence_tokens) - 1 else "<END>"

    converted = convert_word_fa_to_en_layout(token)
    normalized_converted = normalize_english_word(converted)

    features = {
        "sentence_id": sentence_id,
        "sentence_text": sentence_text,
        "token_index": index,
        "token": token,
        "prev_token": prev_token,
        "next_token": next_token,
        "converted": converted,
        "normalized_converted": normalized_converted,
        "label": label,
        "corrected": corrected,

        "token_length": len(token),
        "contains_persian": contains_persian(token),
        "has_digit": has_digit(token),
        "is_persian_only": is_persian_only(token),
        "is_english_only": is_english_only(token),
        "converted_is_valid_english": is_valid_english_candidate(converted),
        "converted_length": len(normalized_converted),

        "persian_char_count": count_persian_chars(token),
        "ascii_char_count": count_ascii_letters(token),
        "token_prefix_1": safe_prefix(token, 1),
        "token_prefix_2": safe_prefix(token, 2),
        "token_prefix_3": safe_prefix(token, 3),
        "token_suffix_1": safe_suffix(token, 1),
        "token_suffix_2": safe_suffix(token, 2),
        "token_suffix_3": safe_suffix(token, 3),
        "converted_prefix_1": safe_prefix(normalized_converted, 1),
        "converted_prefix_2": safe_prefix(normalized_converted, 2),
        "converted_prefix_3": safe_prefix(normalized_converted, 3),
        "converted_suffix_1": safe_suffix(normalized_converted, 1),
        "converted_suffix_2": safe_suffix(normalized_converted, 2),
        "converted_suffix_3": safe_suffix(normalized_converted, 3),
        "token_shape": build_token_shape(token),
        "converted_shape": build_token_shape(normalized_converted),
        "converted_vowel_like_count": count_vowel_like_chars(normalized_converted),
        "converted_consonant_like_count": count_consonant_like_chars(normalized_converted),
        "token_char_bigrams": char_bigrams(token),
        "converted_char_bigrams": char_bigrams(normalized_converted),
    }

    return features


def build_feature_dataset(records: list[dict]) -> list[dict]:
    rows = []

    for sentence_item in records:
        sentence_id = sentence_item["sentence_id"]
        sentence_text = sentence_item["input_sentence"]
        tokens = sentence_item["tokens"]

        for idx in range(len(tokens)):
            row = build_token_features(tokens, idx, sentence_text, sentence_id)
            rows.append(row)

    return rows


def generate_feature_file(input_path: Path, output_path: Path) -> None:
    records = load_jsonl(input_path)
    feature_rows = build_feature_dataset(records)
    save_jsonl(feature_rows, output_path)


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    input_path = base_dir / "data" / "processed" / "train.jsonl"
    output_path = base_dir / "data" / "processed" / "train_features.jsonl"

    generate_feature_file(input_path, output_path)
    print(f"Feature dataset saved to: {output_path}")


if __name__ == "__main__":
    main()