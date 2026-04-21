
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# ml/generate_negative_dataset.py

import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

TERMS_PATH = BASE_DIR / "data" / "raw" / "persian_technical_terms.txt"
TEMPLATES_PATH = BASE_DIR / "data" / "raw" / "negative_sentence_templates.txt"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "negative_sentences.jsonl"


def load_lines(filepath: Path) -> list[str]:
    lines = []

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                lines.append(line)

    return lines


def build_token_entries(sentence: str) -> list[dict]:
    tokens = sentence.split()
    token_entries = []

    for token in tokens:
        token_entries.append({
            "token": token,
            "label": "KEEP",
            "corrected": token
        })

    return token_entries


def generate_records(terms: list[str], templates: list[str]) -> list[dict]:
    records = []
    sentence_id = 2000

    for term in terms:
        for template in templates:
            input_sentence = template.replace("TERM", term)
            token_entries = build_token_entries(input_sentence)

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

    records = generate_records(terms, templates)
    save_jsonl(records, OUTPUT_PATH)

    print(f"Negative dataset saved to: {OUTPUT_PATH}")
    print(f"Generated records: {len(records)}")


if __name__ == "__main__":
    main()