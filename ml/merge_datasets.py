
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# ml/merge_datasets.py

import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

MANUAL_PATH = BASE_DIR / "data" / "processed" / "all_sentences.jsonl"
SYNTHETIC_PATH = BASE_DIR / "data" / "processed" / "synthetic_sentences.jsonl"
NEGATIVE_PATH = BASE_DIR / "data" / "processed" / "negative_sentences.jsonl"
MULTI_TERM_PATH = BASE_DIR / "data" / "processed" / "multi_term_sentences.jsonl"
HARD_NEGATIVE_PATH = BASE_DIR / "data" / "processed" / "hard_negative_sentences.jsonl"

OUTPUT_PATH = BASE_DIR / "data" / "processed" / "combined_dataset.jsonl"


def load_jsonl(filepath: Path) -> list[dict]:
    records = []

    if not filepath.exists():
        return records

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


def main() -> None:
    manual_records = load_jsonl(MANUAL_PATH)
    synthetic_records = load_jsonl(SYNTHETIC_PATH)
    negative_records = load_jsonl(NEGATIVE_PATH)
    multi_term_records = load_jsonl(MULTI_TERM_PATH)
    hard_negative_records = load_jsonl(HARD_NEGATIVE_PATH)

    combined = (
        manual_records
        + synthetic_records
        + negative_records
        + multi_term_records
        + hard_negative_records
    )

    save_jsonl(combined, OUTPUT_PATH)

    print(f"Manual records: {len(manual_records)}")
    print(f"Synthetic positive records: {len(synthetic_records)}")
    print(f"Synthetic negative records: {len(negative_records)}")
    print(f"Multi-term positive records: {len(multi_term_records)}")
    print(f"Hard negative records: {len(hard_negative_records)}")
    print(f"Combined dataset saved to: {OUTPUT_PATH}")
    print(f"Total combined records: {len(combined)}")


if __name__ == "__main__":
    main()