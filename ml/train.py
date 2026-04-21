
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# ml/train.py

import json
import pickle
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
from sklearn.pipeline import Pipeline


BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_PATH = BASE_DIR / "data" / "processed" / "train_features.jsonl"
MODEL_DIR = BASE_DIR / "ml" / "models"
MODEL_PATH = MODEL_DIR / "baseline_logreg.pkl"
REPORT_PATH = BASE_DIR / "output" / "ml_train_report.txt"
PREDICTIONS_PATH = BASE_DIR / "output" / "ml_train_predictions.txt"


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
    feature_rows = []

    for _, row in df.iterrows():
        feature_rows.append({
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

    return feature_rows


def save_text(text: str, path: Path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    records = load_jsonl(INPUT_PATH)
    df = build_dataframe(records)

    X = build_feature_dicts(df)
    y = df["label"].tolist()

    model = Pipeline([
        ("vectorizer", DictVectorizer(sparse=True)),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced"))
    ])

    model.fit(X, y)
    predictions = model.predict(X)

    accuracy = accuracy_score(y, predictions)
    report = classification_report(y, predictions, digits=4)

    report_text = []
    report_text.append("ML Training Report")
    report_text.append("=" * 40)
    report_text.append(f"Training samples: {len(df)}")
    report_text.append(f"Training accuracy: {accuracy:.4f}")
    report_text.append("")
    report_text.append("Classification report:")
    report_text.append(report)

    save_text("\n".join(report_text), REPORT_PATH)

    preview_lines = []
    preview_lines.append("Sample Predictions")
    preview_lines.append("=" * 40)

    for i, (_, row) in enumerate(df.iterrows()):
        preview_lines.append(f"Sentence ID: {row['sentence_id']}")
        preview_lines.append(f"Token: {row['token']}")
        preview_lines.append(f"Converted: {row['converted']}")
        preview_lines.append(f"True label: {row['label']}")
        preview_lines.append(f"Predicted: {predictions[i]}")
        preview_lines.append("-" * 40)

    save_text("\n".join(preview_lines), PREDICTIONS_PATH)

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

    print(f"Model saved to: {MODEL_PATH}")
    print(f"Training report saved to: {REPORT_PATH}")
    print(f"Predictions saved to: {PREDICTIONS_PATH}")


if __name__ == "__main__":
    main()