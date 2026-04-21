
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# ml/evaluate_hybrid.py

import json
from pathlib import Path

from core.hybrid_corrector import load_model, correct_sentence_hybrid


BASE_DIR = Path(__file__).resolve().parent.parent

TEST_JSONL = BASE_DIR / "data" / "processed" / "test_term_disjoint.jsonl"
REPORT_PATH = BASE_DIR / "output" / "hybrid_test_report.txt"
DETAILS_PATH = BASE_DIR / "output" / "hybrid_test_details.txt"


def load_jsonl(filepath: Path) -> list[dict]:
    records = []

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))

    return records


def build_expected_sentence(record: dict) -> str:
    return " ".join(token_info["corrected"] for token_info in record["tokens"])


def save_text(text: str, path: Path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main() -> None:
    model = load_model()
    records = load_jsonl(TEST_JSONL)

    total = 0
    exact_match = 0
    rule_used = 0
    ml_used = 0

    detail_lines = []
    detail_lines.append("Hybrid Evaluation Details")
    detail_lines.append("=" * 60)
    detail_lines.append("")

    for record in records:
        input_sentence = record["input_sentence"]
        expected_sentence = build_expected_sentence(record)

        predicted_sentence, analysis = correct_sentence_hybrid(input_sentence, model)

        total += 1
        if predicted_sentence == expected_sentence:
            exact_match += 1

        for item in analysis:
            if item["decision_source"] == "RULE":
                rule_used += 1
            else:
                ml_used += 1

        detail_lines.append(f"Sentence ID: {record['sentence_id']}")
        detail_lines.append(f"Input: {input_sentence}")
        detail_lines.append(f"Expected: {expected_sentence}")
        detail_lines.append(f"Predicted: {predicted_sentence}")
        detail_lines.append(f"Exact match: {predicted_sentence == expected_sentence}")
        detail_lines.append("Token analysis:")

        for item in analysis:
            detail_lines.append(
                f"  token={item['token']} | converted={item['converted']} | "
                f"label={item['predicted_label']} | source={item['decision_source']} | "
                f"final={item['final_token']}"
            )

        detail_lines.append("-" * 60)

    sentence_accuracy = exact_match / total if total > 0 else 0.0

    report_lines = []
    report_lines.append("Hybrid Test Report")
    report_lines.append("=" * 60)
    report_lines.append(f"Total sentences: {total}")
    report_lines.append(f"Exact match count: {exact_match}")
    report_lines.append(f"Sentence accuracy: {sentence_accuracy:.4f}")
    report_lines.append(f"RULE decisions used: {rule_used}")
    report_lines.append(f"ML decisions used: {ml_used}")

    save_text("\n".join(report_lines), REPORT_PATH)
    save_text("\n".join(detail_lines), DETAILS_PATH)

    print(f"Hybrid report saved to: {REPORT_PATH}")
    print(f"Hybrid details saved to: {DETAILS_PATH}")


if __name__ == "__main__":
    main()