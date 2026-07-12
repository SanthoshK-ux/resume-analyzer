# 🧠 AI Resume Analyzer

A full-stack AI-powered resume analysis tool that scores your resume, matches it against job descriptions, extracts skills, generates interview questions, and provides detailed AI feedback — all in one place.

---

## ✨ Features

- **ATS Score** — Rule-based scoring across 6 criteria (contact info, sections, keywords, formatting, action verbs, achievements)
- **Job Description Matching** — Semantic similarity using `sentence-transformers` (TF-IDF fallback)
- **Skill Gap Analysis** — Matched vs missing skills with learning recommendations
- **AI Feedback** — Structured feedback via Google Gemini / OpenAI (rule-based fallback)
- **Interview Questions** — AI-generated questions tailored to your resume
- **PDF Report** — Download a full analysis report as PDF
- **Analysis History** — View past analyses from the dashboard
- **Charts** — Doughnut, bar, and radar charts for visual breakdown

---

## 🖥️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Flask, Flask-JWT-Extended, SQLAlchemy |
| Database | MySQL (XAMPP) |
| AI/ML | Google Gemini API, sentence-transformers, scikit-learn |
| PDF Parsing | PyMuPDF (PDF), python-docx (DOCX) |
| PDF Reports | ReportLab |
| Frontend | Vanilla HTML/CSS/JS, Chart.js |

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/your-username/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer
```

### 2. Set up MySQL database

- Start XAMPP and ensure MySQL is running
- Create a database named `resume`
- Import the schema:

```bash
# In phpMyAdmin → SQL tab, paste and run:
database/schema.sql
```

### 3. Create virtual environment & install dependencies

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `backend/.env` with your values:

```env
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here

MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DB=resume

AI_PROVIDER=gemini          # or 'openai'
GEMINI_API_KEY=your-gemini-api-key
OPENAI_API_KEY=              # optional
```

> **Get a free Gemini API key:** https://aistudio.google.com/app/apikey

### 5. Run the server

```bash
cd backend
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 📁 Project Structure

```
AI-Resume-Analyzer/
├── backend/
│   ├── app.py              # Flask entry point
│   ├── config.py           # App configuration
│   ├── extensions.py       # SQLAlchemy, JWT init
│   ├── .env.example        # Environment template
│   ├── requirements.txt
│   ├── models/             # SQLAlchemy models
│   ├── routes/             # API blueprints
│   ├── services/           # Core AI/ML logic
│   └── utils/              # Helpers, PDF generator
├── frontend/
│   ├── index.html          # Landing page
│   ├── login.html          # Auth page
│   ├── dashboard.html      # Main dashboard
│   ├── css/
│   └── js/
├── database/
│   └── schema.sql          # MySQL schema
├── uploads/                # Resume uploads (gitignored)
├── reports/                # Generated PDFs (gitignored)
└── ai_models/              # Model cache (gitignored)
```

---

## 🔑 Environment Variables

| Variable | Description | Default |
|---|---|---|
| `SECRET_KEY` | Flask secret key | — |
| `JWT_SECRET_KEY` | JWT signing key | — |
| `MYSQL_HOST` | MySQL host | `localhost` |
| `MYSQL_PORT` | MySQL port | `3306` |
| `MYSQL_USER` | MySQL username | `root` |
| `MYSQL_PASSWORD` | MySQL password | *(empty)* |
| `MYSQL_DB` | Database name | `resume` |
| `AI_PROVIDER` | `gemini` or `openai` | `gemini` |
| `GEMINI_API_KEY` | Google Gemini API key | — |
| `OPENAI_API_KEY` | OpenAI API key (optional) | — |
| `SENTENCE_MODEL` | Sentence transformer model | `all-MiniLM-L6-v2` |

---

## 📸 Screenshots

> Landing page, dashboard, and analysis results

*(Add screenshots here)*

---

## 📄 License

MIT License — free to use, modify, and distribute.
