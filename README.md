# 💳 AI Expense Tracker

A modern, minimalist personal expense tracker built with **Python** and **Streamlit**, powered by **Google Gemini AI**. Features a clean UI inspired by [shadcn/ui](https://ui.shadcn.com/).

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini_AI-Powered-4285F4?logo=google&logoColor=white)

---

## ✨ Features

| Feature | Description |
|---|---|
| **📊 Dashboard** | Total spending, transaction count, average per entry, top category — all at a glance |
| **📈 Charts** | Donut chart for category distribution + bar chart for spending trends |
| **🤖 Auto-Category** | Type "Uber" and it auto-suggests "Transport". Works for 100+ keywords |
| **🧠 AI Insights** | Gemini analyzes your data and gives spending patterns, tips, and savings goals |
| **💬 AI Chat** | Ask questions like "How much did I spend on food?" in plain English |
| **💾 Local Storage** | All data saved to a local CSV file — your data stays on your machine |

---

## 🚀 Quick Start (Windows / macOS / Linux)

### Prerequisites

- **Python 3.8+** — [Download here](https://www.python.org/downloads/)
  > ⚠️ **Windows users**: Check **"Add Python to PATH"** during installation!
- **Gemini API Key** (free, optional) — [Get one here](https://aistudio.google.com)

### Step 1: Download the Project

```bash
git clone https://github.com/YOUR_USERNAME/AI-Expense-Tracker.git
cd AI-Expense-Tracker
```

Or click the green **"Code"** button on this page → **"Download ZIP"** → extract it → open a terminal in that folder.

### Step 2: Install Dependencies

**On macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**On Windows (Command Prompt or PowerShell):**
```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3: Run the App

```bash
streamlit run app.py
```

Your browser will automatically open to **http://localhost:8501** 🎉

### Step 4 (Optional): Enable AI Features

1. Go to [aistudio.google.com](https://aistudio.google.com)
2. Click **"Get API Key"** and create one
3. Paste the key into the **sidebar** of the running app

---

## 📁 Project Structure

```
AI-Expense-Tracker/
├── .streamlit/
│   └── config.toml      # Forces light theme
├── app.py                # Main application (UI + logic + AI)
├── requirements.txt      # Python dependencies
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

> `expenses.csv` is auto-generated when you add your first expense.

---

## 🛠 Troubleshooting

| Problem | Solution |
|---|---|
| `python: command not found` | Use `python3` instead, or reinstall Python with PATH checked |
| `streamlit: command not found` | Make sure your virtual environment is activated (`source venv/bin/activate`) |
| `Execution of scripts is disabled` (Windows) | Run PowerShell as Admin: `Set-ExecutionPolicy Unrestricted -Force` |
| `429 RESOURCE_EXHAUSTED` | You've hit Gemini's free tier rate limit. Wait 60 seconds and try again |

---

## 🧰 Tech Stack

- **Frontend**: [Streamlit](https://streamlit.io/) with custom CSS (shadcn/ui inspired)
- **Charts**: [Plotly](https://plotly.com/python/)
- **AI**: [Google Gemini](https://ai.google.dev/) via `google-genai` SDK
- **Data**: Pandas + local CSV storage

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
