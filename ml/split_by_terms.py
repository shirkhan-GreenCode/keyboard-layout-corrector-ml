
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# ml/split_by_terms.py

import json
import random
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = BASE_DIR / "data" / "processed" / "combined_dataset.jsonl"

TRAIN_PATH = BASE_DIR / "data" / "processed" / "train_term_disjoint.jsonl"
VALID_PATH = BASE_DIR / "data" / "processed" / "valid_term_disjoint.jsonl"
TEST_PATH = BASE_DIR / "data" / "processed" / "test_term_disjoint.jsonl"

REPORT_PATH = BASE_DIR / "output" / "term_split_report.txt"

RANDOM_SEED = 42
TRAIN_RATIO = 0.7
VALID_RATIO = 0.15
TEST_RATIO = 0.15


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


def save_text(text: str, filepath: Path) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(text)


def extract_positive_terms(record: dict) -> set[str]:
    terms = set()

    for token_info in record["tokens"]:
        if token_info["label"] == "CONVERT_FA_TO_EN":
            terms.add(token_info["corrected"])

    return terms


def is_negative_record(record: dict) -> bool:
    return all(token_info["label"] == "KEEP" for token_info in record["tokens"])


def split_terms(all_terms: list[str]) -> tuple[set[str], set[str], set[str]]:
    random.seed(RANDOM_SEED)
    shuffled = all_terms[:]
    random.shuffle(shuffled)

    total = len(shuffled)
    train_end = int(total * TRAIN_RATIO)
    valid_end = train_end + int(total * VALID_RATIO)

    train_terms = set(shuffled[:train_end])
    valid_terms = set(shuffled[train_end:valid_end])
    test_terms = set(shuffled[valid_end:])

    return train_terms, valid_terms, test_terms


def assign_positive_record(record: dict, train_terms: set[str], valid_terms: set[str], test_terms: set[str]) -> str | None:
    terms = extract_positive_terms(record)

    if not terms:
        return None

    # فعلا چون هر رکورد synthetic فقط یک term مثبت دارد، این کافی است
    if terms.issubset(train_terms):
        return "train"
    if terms.issubset(valid_terms):
        return "valid"
    if terms.issubset(test_terms):
        return "test"

    return None


def main() -> None:
    records = load_jsonl(INPUT_PATH)

    positive_records = []
    negative_records = []

    all_positive_terms = set()

    for record in records:
        if is_negative_record(record):
            negative_records.append(record)
        else:
            positive_records.append(record)
            all_positive_terms.update(extract_positive_terms(record))

    all_positive_terms = sorted(all_positive_terms)
    train_terms, valid_terms, test_terms = split_terms(all_positive_terms)

    train_records = []
    valid_records = []
    test_records = []

    dropped_positive_records = []

    for record in positive_records:
        split_name = assign_positive_record(record, train_terms, valid_terms, test_terms)

        if split_name == "train":
            train_records.append(record)
        elif split_name == "valid":
            valid_records.append(record)
        elif split_name == "test":
            test_records.append(record)
        else:
            dropped_positive_records.append(record)

    # negativeها را تقریبا متناسب پخش می‌کنیم
    random.seed(RANDOM_SEED)
    shuffled_negatives = negative_records[:]
    random.shuffle(shuffled_negatives)

    total_neg = len(shuffled_negatives)
    train_neg_end = int(total_neg * TRAIN_RATIO)
    valid_neg_end = train_neg_end + int(total_neg * VALID_RATIO)

    train_records.extend(shuffled_negatives[:train_neg_end])
    valid_records.extend(shuffled_negatives[train_neg_end:valid_neg_end])
    test_records.extend(shuffled_negatives[valid_neg_end:])

    save_jsonl(train_records, TRAIN_PATH)
    save_jsonl(valid_records, VALID_PATH)
    save_jsonl(test_records, TEST_PATH)

    report_lines = []
    report_lines.append("Term-Disjoint Split Report")
    report_lines.append("=" * 60)
    report_lines.append(f"Total positive terms: {len(all_positive_terms)}")
    report_lines.append(f"Train terms: {len(train_terms)}")
    report_lines.append(f"Valid terms: {len(valid_terms)}")
    report_lines.append(f"Test terms: {len(test_terms)}")
    report_lines.append("")

    report_lines.append("Train term list:")
    report_lines.append(", ".join(sorted(train_terms)))
    report_lines.append("")

    report_lines.append("Valid term list:")
    report_lines.append(", ".join(sorted(valid_terms)))
    report_lines.append("")

    report_lines.append("Test term list:")
    report_lines.append(", ".join(sorted(test_terms)))
    report_lines.append("")

    report_lines.append(f"Positive records assigned to train: {sum(1 for r in train_records if not is_negative_record(r))}")
    report_lines.append(f"Positive records assigned to valid: {sum(1 for r in valid_records if not is_negative_record(r))}")
    report_lines.append(f"Positive records assigned to test: {sum(1 for r in test_records if not is_negative_record(r))}")
    report_lines.append("")

    report_lines.append(f"Total train records: {len(train_records)}")
    report_lines.append(f"Total valid records: {len(valid_records)}")
    report_lines.append(f"Total test records: {len(test_records)}")
    report_lines.append("")

    report_lines.append(f"Dropped positive records: {len(dropped_positive_records)}")

    save_text("\n".join(report_lines), REPORT_PATH)

    print(f"Train split saved to: {TRAIN_PATH}")
    print(f"Valid split saved to: {VALID_PATH}")
    print(f"Test split saved to: {TEST_PATH}")
    print(f"Split report saved to: {REPORT_PATH}")


if __name__ == "__main__":
    main()