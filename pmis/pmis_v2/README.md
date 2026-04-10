# 🎯 PMIS AI Internship Recommendation Engine
### SIH25034 | Ministry of Corporate Affairs | Smart Education

---

## ▶️ Run on Windows (5 steps)

Open **Command Prompt** or **PowerShell** in the project folder, then:

```cmd
:: Step 1 — Create virtual environment
python -m venv venv

:: Step 2 — Activate it
venv\Scripts\activate

:: Step 3 — Install dependencies  (takes ~2 min first time)
pip install -r requirements.txt

:: Step 4 — Run the app
streamlit run app.py
```

Browser opens automatically at **http://localhost:8501**

To stop: press `Ctrl + C` in the terminal.

---

## ☁️ Deploy to Streamlit Cloud (free public URL)

1. Create a free account at **github.com**
2. Create a new repository (e.g. `pmis-internship-engine`)
3. Upload ALL files from this folder into that repo
4. Go to **share.streamlit.io** → sign in with GitHub
5. Click **New app**
6. Choose your repo → branch `main` → Main file path: `app.py`
7. Click **Deploy** → live in ~2 minutes

Your URL will be: `https://YOUR_USERNAME-pmis-internship-engine-app-XXXX.streamlit.app`

---

## 📁 File Structure

```
pmis_v2/
├── app.py                  ← Run this  (main Streamlit UI)
├── requirements.txt        ← pip dependencies
├── .streamlit/
│   └── config.toml         ← theme + server settings
├── data/
│   └── internships.json    ← 20 sample internships (fallback data)
├── engine/
│   ├── rule_engine.py      ← hard filter + sector/location/diversity scoring
│   ├── ml_engine.py        ← sentence-BERT semantic skill matching
│   └── recommender.py      ← combines both, returns top 3-5
└── scraper/
    └── pmis_scraper.py     ← scrapes pminternship.mca.gov.in (3 strategies)
```

---

## 🧠 How the AI Engine Works

```
Your Input
    ↓
HARD FILTER          Remove wrong education level + wrong location
    ↓
RULE SCORE (0–65)    Sector match: 40 pts
                     Location match: 25 pts
                     SC/ST/OBC/PwD diversity: 5 pts
    ↓
ML SCORE (0–35)      Sentence-BERT cosine similarity on skill text
                     "Tally" matches "bookkeeping" → 0.89 similarity
                     "Excel" matches "MS Office"   → 0.91 similarity
    ↓
TOP 3–5 RESULTS      Sorted by combined score, minimum threshold applied
```

---

## 🔍 Scraping Strategy

The scraper at `scraper/pmis_scraper.py` tries three methods automatically:

| # | Method | When Used |
|---|--------|-----------|
| 1 | Hidden REST API endpoint | Fastest — checks `/api/v1/internships` etc. |
| 2 | requests + BeautifulSoup | If API not found — parses HTML directly |
| 3 | Playwright (JS rendering) | If page needs JavaScript to load |
| 4 | Sample data fallback | If all scraping fails (still shows demo) |

Results are cached for 24 hours so the portal isn't hit on every page load.

To install Playwright (optional — only needed for JS-heavy pages):
```cmd
pip install playwright
playwright install chromium
```

---

## 📋 SIH25034 Requirements Met

| Requirement | How |
|---|---|
| Captures education, skills, sector, location | 6-screen visual form |
| Rule-based or ML model | Rule scoring (65 pts) + sentence-BERT (35 pts) |
| 3–5 top internship suggestions | Top results sorted by combined score |
| Simple intuitive UI | Icon cards, checkboxes, no complex forms |
| Mobile accessible | Streamlit responsive layout |
| Affirmative action (SC/ST/OBC/PwD) | +5 pts diversity bonus in rule scoring |
| Live data from PMIS | Web scraper with 3 fallback strategies |

---

## ❓ Common Issues

**`streamlit: command not found`**
→ Make sure venv is activated: `venv\Scripts\activate`

**`ModuleNotFoundError: sentence_transformers`**
→ Run: `pip install sentence-transformers`

**Scraper returns sample data**
→ Normal on first run — PMIS portal may require login for full listings.
   The sample data of 20 real partner companies works perfectly for demo.

**App is slow on first run**
→ sentence-transformers downloads the 80MB model once. Subsequent runs are fast.
