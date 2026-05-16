# PromptForge: The Master-Level AI Prompt Optimizer

Transform rough, vague prompts into structured, platform-aware instructions that unlock the full potential of ChatGPT, Claude, Gemini, and more.

---

## ⚡ The Core Promise
**PromptForge** bridges the gap between human intent and machine execution. It doesn't just "improve" your text—it deconstructs your goals, diagnoses structural weaknesses, and develops a precision-crafted instruction hierarchy.

## ✨ Key Features
- **Intelligent Deconstruction:** Automatically identifies intent, entities, constraints, and missing context.
- **Platform-Aware Optimization:** Tailors output structure specifically for ChatGPT, Claude, or Gemini.
- **Dual Optimization Modes:** 
  - **BASIC:** Polished, ready-to-use responses.
  - **DETAIL:** Deep instruction hierarchies with process logic and rationale.
- **Score & Grade:** Get immediate feedback on prompt quality with a weighted scoring system.
- **Multi-Model Comparison:** View and compare how different AI models would interpret your optimized prompt.
- **Professional Export:** Download your results in Markdown or PDF formats.
- **Prompt History:** Securely store and revisit your optimization journey with local SQLite integration.

## 🛠️ Tech Stack
- **Frontend:** Streamlit (Modern Glassmorphism UI)
- **Engine:** Python-based Logic with Optional OpenAI GPT-4 API Integration
- **Database:** SQLite (Local-first persistence)
- **PDF Engine:** ReportLab

## 🚀 Getting Started

### 1. Installation
```bash
# Clone the repository
git clone https://github.com/shamanthwick/PromptForge.git
cd PromptForge

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration
Copy the example environment file and add your OpenAI key (optional for enhanced optimization).
```bash
copy .env.example .env
```

### 3. Run the App
```bash
streamlit run app.py
```

## 📂 Project Structure
```text
PromptForge/
├── app.py              # Main Entry Point
├── optimizer/          # Core Logic (Analyzers, Engine, Client)
├── ui/                 # Streamlit UI & Exporters
├── database/           # SQLite Storage & Schema
├── exports/            # Generated PDF/Markdown files
└── requirements.txt    # Dependencies
```

## 🤝 Contributing
Contributions are welcome! If you have ideas for new optimization strategies or UI improvements, feel free to open an issue or submit a pull request.

---
Created with ❤️ by **SHAMANTH R**
