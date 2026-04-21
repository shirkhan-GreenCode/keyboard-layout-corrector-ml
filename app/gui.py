
# Copyright 2026 Mohammad Reza Shirkhan
# Licensed under the Apache License 2.0

# app/gui.py

import tkinter as tk
from tkinter import messagebox
from pathlib import Path

from app.engine import HybridCorrectionEngine


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = BASE_DIR / "output" / "app_last_result.txt"


class HybridCorrectorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Persian-English Layout Corrector")
        self.root.geometry("980x720")

        self.engine = HybridCorrectionEngine()
        self.last_result = None

        self.build_ui()

    def build_ui(self):
        title_label = tk.Label(
            self.root,
            text="Hybrid Persian-English Keyboard Layout Corrector",
            font=("Arial", 15, "bold")
        )
        title_label.pack(pady=10)

        self.summary_var = tk.StringVar()
        self.summary_var.set("Ready")

        summary_label = tk.Label(
            self.root,
            textvariable=self.summary_var,
            font=("Arial", 11),
            fg="blue"
        )
        summary_label.pack(pady=4)

        input_label = tk.Label(self.root, text="Input Text:")
        input_label.pack(anchor="w", padx=10)

        self.input_text = tk.Text(self.root, height=8, wrap="word", font=("Arial", 12))
        self.input_text.pack(fill="both", expand=False, padx=10, pady=5)

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=8)

        correct_button = tk.Button(
            button_frame,
            text="Correct Text",
            width=16,
            command=self.correct_text
        )
        correct_button.pack(side="left", padx=5)

        clear_button = tk.Button(
            button_frame,
            text="Clear",
            width=10,
            command=self.clear_all
        )
        clear_button.pack(side="left", padx=5)

        save_button = tk.Button(
            button_frame,
            text="Save Analysis",
            width=14,
            command=self.save_analysis
        )
        save_button.pack(side="left", padx=5)

        copy_button = tk.Button(
            button_frame,
            text="Copy Output",
            width=12,
            command=self.copy_output
        )
        copy_button.pack(side="left", padx=5)

        output_label = tk.Label(self.root, text="Corrected Text:")
        output_label.pack(anchor="w", padx=10)

        self.output_text = tk.Text(self.root, height=8, wrap="word", font=("Arial", 12))
        self.output_text.pack(fill="both", expand=False, padx=10, pady=5)

        analysis_label = tk.Label(self.root, text="Token Analysis:")
        analysis_label.pack(anchor="w", padx=10)

        self.analysis_text = tk.Text(self.root, height=18, wrap="word", font=("Consolas", 10))
        self.analysis_text.pack(fill="both", expand=True, padx=10, pady=5)

        self.analysis_text.tag_config("rule", foreground="green")
        self.analysis_text.tag_config("ml", foreground="purple")
        self.analysis_text.tag_config("lowconf", foreground="red")

    def correct_text(self):
        input_content = self.input_text.get("1.0", "end").strip()

        if not input_content:
            messagebox.showwarning("Warning", "Please enter some text.")
            return

        result = self.engine.correct_text(input_content)
        self.last_result = result

        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", result["corrected_text"])

        self.analysis_text.delete("1.0", "end")

        for item in result["analysis"]:
            line = (
                f"token={item['token']} | converted={item['converted']} | "
                f"label={item['predicted_label']} | source={item['decision_source']} | "
                f"confidence={item['confidence']} | final={item['final_token']}\n"
            )

            if item["decision_source"] == "RULE":
                tag = "rule"
            elif item["confidence"] < 0.75:
                tag = "lowconf"
            else:
                tag = "ml"

            self.analysis_text.insert("end", line, tag)

        self.summary_var.set(
            f"Done | RULE: {result['rule_count']} | ML: {result['ml_count']} | "
            f"Tokens: {len(result['analysis'])}"
        )

    def clear_all(self):
        self.input_text.delete("1.0", "end")
        self.output_text.delete("1.0", "end")
        self.analysis_text.delete("1.0", "end")
        self.summary_var.set("Ready")
        self.last_result = None

    def save_analysis(self):
        if self.last_result is None:
            messagebox.showinfo("Info", "No result to save yet.")
            return

        self.engine.save_result(self.last_result, OUTPUT_PATH)
        messagebox.showinfo("Saved", f"Analysis saved to:\n{OUTPUT_PATH}")

    def copy_output(self):
        output_content = self.output_text.get("1.0", "end").strip()

        if not output_content:
            messagebox.showinfo("Info", "No corrected output to copy.")
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(output_content)
        messagebox.showinfo("Copied", "Corrected text copied to clipboard.")

def main():
    root = tk.Tk()
    app = HybridCorrectorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()