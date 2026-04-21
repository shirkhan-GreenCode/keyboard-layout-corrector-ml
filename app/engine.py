# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0
# # app/engine.py
import sys
from pathlib import Path


def get_base_path() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


from pathlib import Path

from core.hybrid_corrector import load_model, correct_sentence_hybrid


BASE_DIR = get_base_path()
DEFAULT_OUTPUT_PATH = BASE_DIR / "output" / "app_last_result.txt"


class HybridCorrectionEngine:
    def __init__(self):
        self.model = load_model()

    def correct_text(self, text: str) -> dict:
        corrected_text, analysis = correct_sentence_hybrid(text, self.model)

        rule_count = sum(1 for item in analysis if "RULE" in item["decision_source"])
        ml_count = sum(1 for item in analysis if "ML" in item["decision_source"])

        return {
            "input_text": text,
            "corrected_text": corrected_text,
            "analysis": analysis,
            "rule_count": rule_count,
            "ml_count": ml_count
        }

    def save_result(self, result: dict, output_path: Path = DEFAULT_OUTPUT_PATH) -> None:
        lines = []
        lines.append("Hybrid App Result")
        lines.append("=" * 60)
        lines.append("Input text:")
        lines.append(result["input_text"])
        lines.append("")
        lines.append("Corrected text:")
        lines.append(result["corrected_text"])
        lines.append("")
        lines.append(f"RULE decisions: {result['rule_count']}")
        lines.append(f"ML decisions: {result['ml_count']}")
        lines.append("")
        lines.append("Token analysis:")
        lines.append("-" * 60)

        for item in result["analysis"]:
            lines.append(
                f"token={item['token']} | converted={item['converted']} | "
                f"label={item['predicted_label']} | source={item['decision_source']} | "
                f"confidence={item['confidence']} | final={item['final_token']}"
            )

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))