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

Typing with the wrong keyboard layout is a common problem in bilingual environments (Persian ↔ English).

This project provides a **real-time correction system** that automatically detects layout mismatch and converts text to the intended language.

---

## 🎯 Features

- ⚡ Real-time correction (live typing)
- 🔁 Bidirectional mapping (FA → EN / EN → FA)
- 🧠 Hybrid ML + rule-based decision engine
- 🧪 GUI for testing and debugging
- 🖥️ Tray/background execution mode
- 📦 Windows executable support

---

## 🧠 Examples

| Input  | Output   |
|--------|----------|
| sghl   | salam    |
| lkhsf  | monaseb  |
| o,f    | khub     |
| nv     | dar      |
| to     | unchanged|

---

## 🏗️ Architecture

### Pipeline
![Pipeline](figures/pipeline_overview.png)

### Hybrid Decision Engine
![Architecture](figures/hybrid_architecture.png)

---

## ⚙️ How It Works

### 1. Layout Conversion
- Keyboard mapping (Persian ↔ English)
- Punctuation-aware conversion
- Shift-aware character handling

### 2. Decision Layer

Rule-Based:
- Dictionary validation
- Short-token protection
- Pattern rules

Machine Learning:
- Logistic Regression classifier
- Feature-based decision

### 3. Execution Layer
- Keystroke capture
- Token buffering
- Safe real-time replacement

---

## 📊 Dataset & Training

- Synthetic + curated bilingual dataset
- Term-disjoint splits (prevent leakage)
- Hard-negative samples

Model:
- Logistic Regression (fast and real-time friendly)

---

## 📁 Project Structure

```
keyboard-layout-corrector/
│
├── app/          # GUI + live correction
├── core/         # hybrid engine
├── layouts/      # keyboard mappings
├── lexicons/     # word lists
├── ml/           # model & training
├── figures/      # diagrams
├── paper/        # IEEE paper
│
├── README.md
├── LICENSE
├── requirements.txt
```

---

## 🛠️ Installation

```bash
git clone https://github.com/shirkhan-GreenCode/keyboard-layout-corrector-ml
cd keyboard-layout-corrector-ml
pip install -r requirements.txt
```

---

## ▶️ Usage

### GUI Mode
```bash
python -m app.gui
```

### Live Correction Mode
```bash
python -m app.live_correction_safe
```

### Tray Mode
```bash
python live_tray.py
```

---

## 📦 Build Executable

```bash
pyinstaller --onefile --windowed app/gui.py
```

---

## ⚠️ Limitations

- No context-aware correction
- Ambiguity in short tokens
- Best performance in plain text environments

---

## 🔮 Future Work

- Context-aware models (Transformers)
- Automatic language detection
- Browser integration
- Layout-free typing systems

---

## 📄 Paper

Available in:
```
paper/
```

---

## 👤 Author

Mohammad Reza Shirkhan  
M.Sc. Electrical Engineering (Telecommunications Systems)

---

## 📜 License

Apache License 2.0  
© 2026 Mohammad Reza Shirkhan

---

## ⭐ Support

If you find this project useful:
- Star ⭐ the repository
- Share it
- Contribute
