
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# ml/train_term_disjoint.py

import json
import pickle
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import Pipeline

from ml.features import generate_feature_file


BASE_DIR = Path(__file__).resolve().parent.parent

TRAIN_JSONL = BASE_DIR / "data" / "processed" / "train_term_disjoint.jsonl"
VALID_JSONL = BASE_DIR / "data" / "processed" / "valid_term_disjoint.jsonl"
TEST_JSONL = BASE_DIR / "data" / "processed" / "test_term_disjoint.jsonl"

TRAIN_FEATURES = BASE_DIR / "data" / "processed" / "train_term_disjoint_features.jsonl"
VALID_FEATURES = BASE_DIR / "data" / "processed" / "valid_term_disjoint_features.jsonl"
TEST_FEATURES = BASE_DIR / "data" / "processed" / "test_term_disjoint_features.jsonl"

MODEL_DIR = BASE_DIR / "ml" / "models"
MODEL_PATH = MODEL_DIR / "term_disjoint_logreg.pkl"

VALID_REPORT_PATH = BASE_DIR / "output" / "term_disjoint_valid_report.txt"
TEST_REPORT_PATH = BASE_DIR / "output" / "term_disjoint_test_report.txt"
TEST_ERRORS_PATH = BASE_DIR / "output" / "term_disjoint_test_errors.txt"


def load_jsonl(filepath: Path) -> list[dict]:
    records = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def build_dataframe(records: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(records)


def build_feature_dicts(df: pd.DataFrame) -> list[dict]:
    rows = []
    for _, row in df.iterrows():
        rows.append({
            "token": row["token"],
            "prev_token": row["prev_token"],
            "next_token": row["next_token"],
            "converted": row["converted"],
            "normalized_converted": row["normalized_converted"],
            "token_length": int(row["token_length"]),
            "contains_persian": bool(row["contains_persian"]),
            "has_digit": bool(row["has_digit"]),
            "is_persian_only": bool(row["is_persian_only"]),
            "is_english_only": bool(row["is_english_only"]),
            "converted_is_valid_english": bool(row["converted_is_valid_english"]),
            "converted_length": int(row["converted_length"]),
        })
    return rows


def save_text(text: str, path: Path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def evaluate_split(model, df: pd.DataFrame, split_name: str) -> tuple[float, str, list[str]]:
    X = build_feature_dicts(df)
    y = df["label"].tolist()
    preds = model.predict(X)

    acc = accuracy_score(y, preds)
    report = classification_report(y, preds, digits=4)

    error_lines = []
    error_lines.append(f"{split_name} Errors")
    error_lines.append("=" * 50)

    error_count = 0
    for i, (_, row) in enumerate(df.iterrows()):
        if preds[i] != row["label"]:
            error_count += 1
            error_lines.append(f"Sentence ID: {row['sentence_id']}")
            error_lines.append(f"Sentence: {row['sentence_text']}")
            error_lines.append(f"Token index: {row['token_index']}")
            error_lines.append(f"Token: {row['token']}")
            error_lines.append(f"Converted: {row['converted']}")
            error_lines.append(f"Normalized converted: {row['normalized_converted']}")
            error_lines.append(f"True label: {row['label']}")
            error_lines.append(f"Predicted: {preds[i]}")
            error_lines.append("-" * 50)

    if error_count == 0:
        error_lines.append("No errors found on this split.")

    return acc, report, error_lines


def main() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    generate_feature_file(TRAIN_JSONL, TRAIN_FEATURES)
    generate_feature_file(VALID_JSONL, VALID_FEATURES)
    generate_feature_file(TEST_JSONL, TEST_FEATURES)

    train_df = build_dataframe(load_jsonl(TRAIN_FEATURES))
    valid_df = build_dataframe(load_jsonl(VALID_FEATURES))
    test_df = build_dataframe(load_jsonl(TEST_FEATURES))

    X_train = build_feature_dicts(train_df)
    y_train = train_df["label"].tolist()

    model = Pipeline([
        ("vectorizer", DictVectorizer(sparse=True)),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced"))
    ])

    model.fit(X_train, y_train)

    valid_acc, valid_report, _ = evaluate_split(model, valid_df, "VALID")
    test_acc, test_report, test_error_lines = evaluate_split(model, test_df, "TEST")

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

    valid_text = "\n".join([
        "Term-Disjoint Validation Report",
        "=" * 50,
        f"Train samples: {len(train_df)}",
        f"Valid samples: {len(valid_df)}",
        f"Validation accuracy: {valid_acc:.4f}",
        "",
        "Classification report:",
        valid_report
    ])
    save_text(valid_text, VALID_REPORT_PATH)

    test_text = "\n".join([
        "Term-Disjoint Test Report",
        "=" * 50,
        f"Test samples: {len(test_df)}",
        f"Test accuracy: {test_acc:.4f}",
        "",
        "Classification report:",
        test_report
    ])
    save_text(test_text, TEST_REPORT_PATH)

    save_text("\n".join(test_error_lines), TEST_ERRORS_PATH)

    print(f"Model saved to: {MODEL_PATH}")
    print(f"Validation report saved to: {VALID_REPORT_PATH}")
    print(f"Test report saved to: {TEST_REPORT_PATH}")
    print(f"Test errors saved to: {TEST_ERRORS_PATH}")


if __name__ == "__main__":
    main()