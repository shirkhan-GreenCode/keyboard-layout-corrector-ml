# core/pipeline.py

from core.converter import convert_word_fa_to_en_layout
from core.detector import correct_word, should_convert_word


def tokenize_sentence(sentence: str) -> list[str]:
    return sentence.split()


def correct_sentence(sentence: str) -> str:
    tokens = tokenize_sentence(sentence)
    corrected_tokens = [correct_word(token) for token in tokens]
    return " ".join(corrected_tokens)


def analyze_sentence(sentence: str) -> list[dict]:
    tokens = tokenize_sentence(sentence)
    analysis = []

    for token in tokens:
        converted = convert_word_fa_to_en_layout(token)
        should_convert = should_convert_word(token)
        corrected = correct_word(token)

        analysis.append({
            "token": token,
            "converted": converted,
            "should_convert": should_convert,
            "corrected": corrected
        })

    return analysis