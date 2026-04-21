
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# ml/generate_multi_term_dataset.py

import json
import itertools
from pathlib import Path

from core.reverse_converter import convert_word_en_to_fa_layout


BASE_DIR = Path(__file__).resolve().parent.parent

TERMS_PATH = BASE_DIR / "data" / "raw" / "seed_english_terms.txt"
TEMPLATES_PATH = BASE_DIR / "data" / "raw" / "multi_term_templates.txt"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "multi_term_sentences.jsonl"


def load_lines(filepath: Path) -> list[str]:
    lines = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                lines.append(line)
    return lines


def build_token_entries(sentence: str, wrong_to_correct: dict[str, str]) -> list[dict]:
    tokens = sentence.split()
    token_entries = []

    usage_counter = {key: 0 for key in wrong_to_correct.keys()}

    for token in tokens:
        if token in wrong_to_correct:
            token_entries.append({
                "token": token,
                "label": "CONVERT_FA_TO_EN",
                "corrected": wrong_to_correct[token]
            })
            usage_counter[token] += 1
        else:
            token_entries.append({
                "token": token,
                "label": "KEEP",
                "corrected": token
            })

    return token_entries


def generate_records(terms: list[str], templates: list[str], max_pairs: int | None = 80) -> list[dict]:
    records = []
    sentence_id = 3000

    term_pairs = list(itertools.combinations(terms, 2))

    if max_pairs is not None:
        term_pairs = term_pairs[:max_pairs]

    for term1, term2 in term_pairs:
        wrong1 = convert_word_en_to_fa_layout(term1)
        wrong2 = convert_word_en_to_fa_layout(term2)

        wrong_to_correct = {
            wrong1: term1,
            wrong2: term2
        }

        for template in templates:
            input_sentence = template.replace("TERM1", wrong1).replace("TERM2", wrong2)

            token_entries = build_token_entries(
                sentence=input_sentence,
                wrong_to_correct=wrong_to_correct
            )

            records.append({
                "sentence_id": sentence_id,
                "input_sentence": input_sentence,
                "tokens": token_entries
            })

            sentence_id += 1

    return records


def save_jsonl(records: list[dict], filepath: Path) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        for item in records:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")


def main() -> None:
    terms = load_lines(TERMS_PATH)
    templates = load_lines(TEMPLATES_PATH)

    records = generate_records(terms, templates, max_pairs=80)
    save_jsonl(records, OUTPUT_PATH)

    print(f"Multi-term dataset saved to: {OUTPUT_PATH}")
    print(f"Generated records: {len(records)}")


if __name__ == "__main__":
    main()