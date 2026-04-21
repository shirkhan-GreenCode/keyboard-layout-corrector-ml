
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# core/hybrid_corrector.py

import pickle
import sys
from pathlib import Path

from core.converter import convert_word_fa_to_en_layout
from core.reverse_converter import convert_word_en_to_fa_layout
from core.detector import (
    contains_persian,
    normalize_english_word,
    ALL_ENGLISH_WORDS,
    is_english_only,
)


def get_base_path() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


BASE_DIR = get_base_path()
DEFAULT_MODEL_PATH = BASE_DIR / "ml" / "models" / "term_disjoint_logreg.pkl"


# حفاظت برای کلمات کوتاه فارسی رایج
PERSIAN_SHORT_WORD_PROTECTED = {
    "در", "از", "به", "با", "یا", "تو", "من", "ما", "او", "نه"
}

# حفاظت برای کلمات کوتاه انگلیسی رایج
ENGLISH_SHORT_WORD_PROTECTED = {
    "to", "in", "on", "at", "of", "is", "it", "do", "go", "be",
    "he", "we", "us", "me", "my", "by", "an", "as", "or", "if",
    "no", "so", "up"
}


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


def count_persian_chars(text: str) -> int:
    return sum(1 for ch in text if '\u0600' <= ch <= '\u06FF')


def count_ascii_letters(text: str) -> int:
    return sum(1 for ch in text if ('a' <= ch.lower() <= 'z'))


def safe_prefix(text: str, n: int) -> str:
    return text[:n] if len(text) >= n else text


def safe_suffix(text: str, n: int) -> str:
    return text[-n:] if len(text) >= n else text


def build_token_shape(text: str) -> str:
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
    if len(text) < 2:
        return text
    grams = [text[i:i + 2] for i in range(len(text) - 1)]
    return " ".join(grams)


def is_valid_english_candidate(word: str) -> bool:
    normalized = normalize_english_word(word)
    if not normalized:
        return False
    return normalized.lower() in ALL_ENGLISH_WORDS


def is_english_layout_candidate(text: str) -> bool:
    """
    English letters + punctuation keys that matter in Persian reverse mapping.
    Examples:
    sghl, lkhsf, o,f, sd'hv, n,sj
    """
    if not text:
        return False

    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ[]\\;',./")
    return all(ch in allowed for ch in text)


def rule_high_confidence_convert(token: str) -> bool:
    """
    Persian mistyped as English layout:
    e.g. سفشقف -> start

    For short Persian words, be conservative.
    """
    if not contains_persian(token):
        return False

    # حفاظت برای کلمات کوتاه فارسی رایج
    if token in PERSIAN_SHORT_WORD_PROTECTED:
        return False

    converted = convert_word_fa_to_en_layout(token)
    normalized = normalize_english_word(converted)

    # دوحرفی‌ها هم اجازه داشته باشند
    if len(normalized) < 2:
        return False

    if not normalized.isascii():
        return False

    return normalized.lower() in ALL_ENGLISH_WORDS


def rule_high_confidence_reverse_convert(token: str) -> bool:
    """
    English-layout mistyped Persian:
    e.g. sghl -> سلام
         lkhsf -> مناسب
         o,f -> خوب
         nv -> در

    Logic:
    - token must be a plausible keyboard-layout token
    - common short English words should be protected
    - longer valid English words should be protected
    - otherwise try EN->FA
    """
    if not is_english_layout_candidate(token):
        return False

    normalized = token.lower().strip()

    # حفاظت برای انگلیسی‌های کوتاه رایج
    if normalized in ENGLISH_SHORT_WORD_PROTECTED:
        return False

    # برای واژه‌های 3 حرفی و بیشتر، اگر انگلیسی معتبر است، دست نزن
    if len(normalized) >= 3 and normalized.isalpha() and normalized in ALL_ENGLISH_WORDS:
        return False

    converted = convert_word_en_to_fa_layout(token)

    if not contains_persian(converted):
        return False

    # دوحرفی‌ها هم مجاز باشند
    if len(token) < 2:
        return False

    return True


def tokenize_sentence(sentence: str) -> list[str]:
    return sentence.split()


def build_feature_dict_for_token(tokens: list[str], index: int) -> dict:
    token = tokens[index]
    prev_token = tokens[index - 1] if index > 0 else "<START>"
    next_token = tokens[index + 1] if index < len(tokens) - 1 else "<END>"

    converted = convert_word_fa_to_en_layout(token)
    normalized_converted = normalize_english_word(converted)

    return {
        "token": token,
        "prev_token": prev_token,
        "next_token": next_token,
        "converted": converted,
        "normalized_converted": normalized_converted,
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


def load_model(model_path: Path = DEFAULT_MODEL_PATH):
    with open(model_path, "rb") as f:
        return pickle.load(f)


def _get_ml_confidence(model, features: dict, predicted_label: str) -> float:
    if not hasattr(model, "predict_proba"):
        return 0.0

    probs = model.predict_proba([features])[0]
    classes = list(model.classes_)

    if predicted_label in classes:
        idx = classes.index(predicted_label)
        return float(probs[idx])

    return 0.0


def correct_sentence_hybrid(sentence: str, model) -> tuple[str, list[dict]]:
    tokens = tokenize_sentence(sentence)
    corrected_tokens = []
    analysis = []

    for idx, token in enumerate(tokens):

        # =========================
        # حالت 1: فارسی -> انگلیسی
        # =========================
        if contains_persian(token):
            converted = convert_word_fa_to_en_layout(token)

            if rule_high_confidence_convert(token):
                final_token = converted
                decision_source = "RULE_FA2EN"
                predicted_label = "CONVERT_FA_TO_EN"
                confidence = 1.0
            else:
                features = build_feature_dict_for_token(tokens, idx)
                predicted_label = model.predict([features])[0]
                confidence = _get_ml_confidence(model, features, predicted_label)

                if predicted_label == "CONVERT_FA_TO_EN":
                    final_token = converted
                else:
                    final_token = token

                decision_source = "ML_FA2EN"

        # =========================
        # حالت 2: انگلیسی-layout -> فارسی
        # =========================
        elif is_english_layout_candidate(token):
            converted = convert_word_en_to_fa_layout(token)

            if rule_high_confidence_reverse_convert(token):
                final_token = converted
                decision_source = "RULE_EN2FA"
                predicted_label = "CONVERT_EN_TO_FA"
                confidence = 1.0
            else:
                final_token = token
                decision_source = "KEEP_EN"
                predicted_label = "KEEP"
                confidence = 1.0

        # =========================
        # حالت 3: بقیه
        # =========================
        else:
            converted = token
            final_token = token
            decision_source = "KEEP_OTHER"
            predicted_label = "KEEP"
            confidence = 1.0

        corrected_tokens.append(final_token)

        analysis.append({
            "token": token,
            "converted": converted,
            "predicted_label": predicted_label,
            "final_token": final_token,
            "decision_source": decision_source,
            "confidence": round(confidence, 4)
        })

    corrected_sentence = " ".join(corrected_tokens)
    return corrected_sentence, analysis