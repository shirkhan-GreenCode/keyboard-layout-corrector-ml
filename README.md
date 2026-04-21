# 🔤 Hybrid Persian–English Keyboard Layout Corrector
**Real-time bilingual typing correction using a hybrid Rule-Based + Machine Learning approach**

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)]()
[![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)]()
[![Status](https://img.shields.io/badge/Status-Active-brightgreen)]()
[![ML](https://img.shields.io/badge/ML-Logistic%20Regression-orange)]()
[![Type](https://img.shields.io/badge/Type-Research%20%2B%20Application-purple)]()

---

## 🚀 Overview
Typing under the wrong keyboard layout is a common issue in bilingual environments (Persian ↔ English).  
This project provides a **real-time correction system** that automatically detects layout mismatch and converts tokens to the intended language.

The system combines:
- ⚙️ **Deterministic rule-based mapping**
- 🧠 **Machine Learning (Logistic Regression)**
- ⚡ **Real-time execution engine**

👉 Result: a **practical, low-latency desktop tool** for bilingual typing.

---

## 🎥 Demo (Highly Recommended)
> 📌 Add a GIF or video here

```text
Input:  sghl lkhsf
Output: salam monaseb
🧩 Features
⚡ Real-time correction (live typing)
🔁 Bidirectional mapping (FA → EN / EN → FA)
🧠 Hybrid ML + rule-based decision engine
🧪 GUI for testing and debugging
🖥️ Tray/background execution mode
📦 Windows executable support
🧠 Examples
Input	Output
sghl	salam
lkhsf	monaseb
o,f	khub
nv	dar
to	unchanged
🏗️ Architecture
🔹 Pipeline

🔹 Hybrid Decision Engine

##⚙️ How It Works
###1️⃣ Layout Conversion
Keyboard mapping (Persian ↔ English)
Punctuation-aware conversion
Shift-aware character handling
###2️⃣ Decision Layer
Rule-based logic
Dictionary validation
Short-token protection
Machine Learning
Logistic Regression classifier
Feature-based decision
###3️⃣ Execution Layer
Keystroke capture
Token buffering
Safe real-time replacement
📊 Dataset & Training
Synthetic + curated bilingual dataset
Term-disjoint splits (prevent leakage)
Hard-negative samples

##Model:

Logistic Regression (fast, interpretable, real-time friendly)
##📁 Project Structure
keyboard-layout-corrector/
│
├── app/                 # GUI + live correction
├── core/                # hybrid engine
├── models/              # trained ML model
├── data/                # dataset samples
├── figures/             # diagrams (pipeline, architecture)
├── paper/               # IEEE LaTeX + PDF
│
├── requirements.txt
├── README.md
└── LICENSE
##🛠️ Installation
git clone https://github.com/shirkhan_GreenCode/keyboard-layout-corrector-ml
cd keyboard-layout-corrector
pip install -r requirements.txt
##▶️ Usage
GUI Mode
python -m app.gui
Live Correction Mode
python -m app.live_correction_safe
Tray Mode
python live_tray.py
## Build Executable
pyinstaller --onefile --windowed app/gui.py
##⚠️ Limitations
No semantic/context-aware correction
Ambiguity in very short tokens
Best performance in plain-text environments (e.g., Notepad)
##🔮 Future Work
🌍 Towards Universal Keyboard Interfaces

A long-term goal is to build layout-free typing systems:

Automatic language detection
No manual keyboard switching
Context-aware sequence models

👉 This project is an initial step toward intelligent multilingual input systems

##📄 Paper

📘 IEEE-style paper available in:

paper/
##👤 Author

Mohammad Reza Shirkhan
M.Sc. Electrical Engineering (Telecommunications Systems)

##📜 License

This project is licensed under the Apache License 2.0.
© 2026 Mohammad Reza Shirkhan

##⭐ Support

If you find this project useful:

👉 Star ⭐ the repository
👉 Share it
👉 Contribute!
