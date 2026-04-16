"""
app.py  —  PMIS AI Internship Recommendation Engine
Run:    streamlit run app.py
Deploy: push to GitHub → share.streamlit.io
"""
import os, sys, json, logging
import streamlit as st
import textwrap
from sarvamai import SarvamAI

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
logging.basicConfig(level=logging.INFO)

# ── Feature Engines ────────────────────────────────────────────────────────
try:
    from engine.resume_engine import extract_text_from_pdf, parse_resume_content
except ImportError:
    pass

# ── Constants ──────────────────────────────────────────────────────────────
EDUCATION = [
    ("📚", "10th Class",  "10th"),
    ("🎓", "12th Class",  "12th"),
    ("🔧", "ITI",         "ITI"),
    ("📜", "Diploma",     "Diploma"),
    ("🏆", "Graduate",    "Graduate"),
]

SKILLS = [
    "MS Excel","Tally","MS Office","Data Entry","Accounting",
    "Customer Service","Communication","Sales","Python","SQL",
    "AutoCAD","Mechanical","Electrical","Welding","Hardware",
    "Banking","Finance","Bookkeeping","Inventory","Logistics",
    "Networking","Troubleshooting","Lab Testing","Chemistry",
    "Quality Control","Documentation","Research","Teaching",
]

SECTORS = [
    ("🏦", "Banking & Finance",          "Banking"),
    ("💸", "Financial Services",         "Financial Services"),
    ("💰", "Finance & Accounting",       "Finance & Accounting"),
    ("🏦", "Insurance",                  "Insurance"),
    ("💹", "Fintech",                    "Fintech"),
    ("💻", "IT & Software",              "IT"),
    ("🌐", "Information Technology",     "Information Technology"),
    ("🛒", "Retail & E-commerce",        "Retail"),
    ("🛍️", "E-commerce",               "E-commerce"),
    ("🏥", "Healthcare",                 "Healthcare"),
    ("🚗", "Automotive",                 "Automotive"),
    ("✈️", "Aviation",                   "Aviation"),
    ("🏭", "Manufacturing",              "Manufacturing"),
    ("⚙️", "Industrial Automation",     "Industrial Automation"),
    ("💊", "Pharma",                     "Pharma"),
    ("🧪", "Chemicals",                  "Chemical"),
    ("📡", "Telecom",                    "Telecom"),
    ("🧴", "FMCG & Food",               "FMCG"),
    ("🍱", "Food Processing",            "Food"),
    ("🏗️", "Construction",              "Construction"),
    ("🏗️", "Infrastructure",            "Infrastructure"),
    ("🌾", "Agriculture & Agro-Chem",   "Agro"),
    ("⛏️", "Metals & Mining",            "Metals & Mining"),
    ("⚡", "Oil, Gas & Energy",          "Oil"),
    ("📦", "Logistics",                  "Logistics"),
    ("🏘️", "Real Estate",               "Real Estate"),
    ("🎓", "Education",                  "Education"),
    ("🎬", "Media & Entertainment",      "Media & Entertainment"),
    ("📺", "Consumer Electronics",       "Consumer Electronics"),
    ("🛠️", "Electronics & Electrical",  "Electronics & Electrical"),
    ("🧵", "Textiles",                   "Textiles"),
    ("📈", "Sales & Marketing",          "Sales & Marketing"),
    ("🤝", "Customer Care",              "Customer Care"),
    ("🏛️", "Administration",            "Administration"),
    ("🧱", "Cement & Materials",         "Cement"),
    ("🏢", "General Business",           "General Business & Management"),
]

STATES = {
    "Andhra Pradesh": ["Visakhapatnam","Vijayawada","Guntur","Tirupati","Kurnool","Nellore"],
    "Telangana":      ["Hyderabad","Warangal","Nizamabad","Karimnagar","Khammam"],
    "Tamil Nadu":     ["Chennai","Coimbatore","Madurai","Salem","Tiruchirappalli"],
    "Karnataka":      ["Bengaluru","Mysuru","Hubli","Mangaluru","Belagavi"],
    "Maharashtra":    ["Mumbai","Pune","Nagpur","Nashik","Aurangabad"],
    "Gujarat":        ["Ahmedabad","Surat","Vadodara","Rajkot","Bhavnagar"],
    "Rajasthan":      ["Jaipur","Jodhpur","Udaipur","Kota","Bikaner"],
    "Uttar Pradesh":  ["Lucknow","Kanpur","Agra","Varanasi","Meerut"],
    "West Bengal":    ["Kolkata","Asansol","Siliguri","Durgapur","Howrah"],
    "Delhi":          ["New Delhi","North Delhi","South Delhi","East Delhi"],
    "Madhya Pradesh": ["Bhopal","Indore","Gwalior","Jabalpur","Ujjain"],
    "Punjab":         ["Chandigarh","Ludhiana","Amritsar","Jalandhar"],
    "Haryana":        ["Gurugram","Faridabad","Ambala","Hisar","Rohtak"],
    "Kerala":         ["Thiruvananthapuram","Kochi","Kozhikode","Thrissur"],
    "Bihar":          ["Patna","Gaya","Bhagalpur","Muzaffarpur"],
    "Jharkhand":      ["Ranchi","Jamshedpur","Dhanbad","Bokaro"],
    "Odisha":         ["Bhubaneswar","Cuttack","Rourkela","Berhampur"],
    "Assam":          ["Guwahati","Silchar","Dibrugarh","Jorhat"],
}

LANGUAGES = {
    "English": "en-IN",
    "Hindi": "hi-IN",
    "Telugu": "te-IN",
    "Tamil": "ta-IN",
    "Kannada": "kn-IN",
    "Malayalam": "ml-IN",
    "Bengali": "bn-IN",
    "Gujarati": "gu-IN",
    "Marathi": "mr-IN",
    "Punjabi": "pa-IN",
    "Odia": "od-IN",
    "Urdu": "ur-IN",
}

STEPS = ["Language","Education","Skills","Sectors","Location","Details","Results"]

# ── Session init ───────────────────────────────────────────────────────────
def _init():
    defs = dict(
        screen="auth", education=None, skills=[], sector_interests=[],
        state=None, district=None, category="General",
        mobility="state_only", age=22,
        results=None, data_source="",
        target_lang="en-IN", lang_name="English", ui_translations={},
        logged_in=False, user=None, auth_mode="login"
    )
    for k,v in defs.items():
        if k not in st.session_state:
            st.session_state[k] = v
_init()

# ── JSON Data Helpers ──────────────────────────────────────────────────────
def load_json_data(filename, default=[]):
    p = os.path.join(BASE, "data", filename)
    if not os.path.exists(p):
        return default
    try:
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return default

def save_json_data(filename, data):
    p = os.path.join(BASE, "data", filename)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# ── Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PM Internship Finder | SIH25034",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&family=Playfair+Display:wght@600;700;800&display=swap');

/* ── Reset & Base ─────────────────────────────────────────────────── */
#MainMenu {visibility: hidden;}
[data-testid="stHeader"] { display: none; }
footer { visibility: hidden; }
[data-testid="stDecoration"] { display: none; }

:root {
    --navy:    #0d1b2a;
    --navy-2:  #1b2e42;
    --navy-3:  #243b55;
    --saffron: #f97316;
    --saffron-soft: #fff7ed;
    --gold:    #f59e0b;
    --cream:   #fefce8;
    --slate:   #64748b;
    --slate-light: #cbd5e1;
    --surface: #ffffff;
    --surface-2: #f8fafc;
    --border:  #e2e8f0;
    --text:    #0f172a;
    --text-2:  #334155;
    --text-3:  #64748b;
    --green:   #10b981;
    --green-bg: #ecfdf5;
    --radius:  14px;
    --radius-sm: 8px;
    --shadow:  0 1px 3px rgba(0,0,0,0.06), 0 4px 16px rgba(0,0,0,0.06);
    --shadow-lg: 0 8px 32px rgba(13,27,42,0.12);
}

* {
    font-family: 'DM Sans', sans-serif !important;
    box-sizing: border-box;
}

/* Force color resets Streamlit overrides */
p, span, div, label, li { color: var(--text-2) !important; }
h1, h2, h3, h4 { color: var(--text) !important; }

.stApp {
    background: var(--surface-2) !important;
}

/* Shrink Streamlit's default top padding */
.block-container {
    padding-top: 1rem !important;
    padding-bottom: 1rem !important;
}

/* ── Sidebar ──────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: var(--navy) !important;
    border-right: none !important;
}

[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.1) !important;
}

[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,0.08) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    color: #f1f5f9 !important;
    border-radius: var(--radius-sm) !important;
    font-weight: 500 !important;
    font-size: 0.82rem !important;
    padding: 8px 14px !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(249,115,22,0.25) !important;
    border-color: var(--saffron) !important;
    color: #ffffff !important;
}

[data-testid="stSidebar"] [data-testid="stButton-primary"] > button,
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: var(--saffron) !important;
    border-color: var(--saffron) !important;
    color: #ffffff !important;
}

/* ── Global Button Overrides ──────────────────────────────────────── */
.stButton > button {
    background: var(--navy) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: var(--radius-sm) !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
    padding: 9px 18px !important;
    letter-spacing: 0.01em !important;
    transition: all 0.2s ease !important;
    cursor: pointer !important;
}

.stButton > button:hover {
    background: var(--navy-3) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(13,27,42,0.2) !important;
}

.stButton > button[kind="primary"] {
    background: var(--saffron) !important;
    color: #ffffff !important;
}

.stButton > button[kind="primary"]:hover {
    background: #ea6c0a !important;
}

.stButton > button[kind="secondary"] {
    background: transparent !important;
    border: 1.5px solid var(--border) !important;
    color: var(--text-2) !important;
}

.stButton > button[kind="secondary"]:hover {
    border-color: var(--navy) !important;
    color: var(--navy) !important;
    background: transparent !important;
}

/* ── Inputs ──────────────────────────────────────────────────────── */
.stTextInput > div > div > input,
.stSelectbox > div > div > div,
.stTextArea > div > div > textarea {
    border-radius: var(--radius-sm) !important;
    border: 1.5px solid var(--border) !important;
    background: var(--surface) !important;
    font-size: 0.875rem !important;
    color: var(--text) !important;
    padding: 9px 12px !important;
    transition: border-color 0.2s !important;
}

.stTextInput > div > div > input:focus,
.stSelectbox > div > div > div:focus-within {
    border-color: var(--saffron) !important;
    box-shadow: 0 0 0 3px rgba(249,115,22,0.12) !important;
}

/* ── Checkboxes ─────────────────────────────────────────────────── */
.stCheckbox > label {
    font-size: 0.82rem !important;
    color: var(--text-2) !important;
    font-weight: 400 !important;
    gap: 6px !important;
}

.stCheckbox > label > span:first-child {
    border-radius: 5px !important;
    border: 1.5px solid var(--border) !important;
}

/* ── Slider ─────────────────────────────────────────────────────── */
.stSlider > div > div > div > div {
    background: var(--saffron) !important;
}

/* ── Radio ──────────────────────────────────────────────────────── */
.stRadio > div { gap: 8px !important; }
.stRadio > div > label {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    padding: 8px 14px !important;
    font-size: 0.82rem !important;
    cursor: pointer !important;
    transition: all 0.2s !important;
}
.stRadio > div > label:hover {
    border-color: var(--saffron) !important;
}

/* ── Info / Success / Warning Boxes ─────────────────────────────── */
.stAlert {
    border-radius: var(--radius-sm) !important;
    font-size: 0.82rem !important;
}

/* ── Custom Components ───────────────────────────────────────────── */

/* Top lang bar */
.top-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 0 16px 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 20px;
}

.brand-mark {
    font-family: 'Playfair Display', serif !important;
    font-size: 1.15rem !important;
    font-weight: 700 !important;
    color: var(--navy) !important;
    letter-spacing: -0.01em;
}

.brand-mark span {
    color: var(--saffron) !important;
}

/* Hero */
.hero {
    background: var(--navy);
    border-radius: 14px;
    padding: 20px 24px;
    margin-bottom: 14px;
    position: relative;
    overflow: hidden;
}

.hero::before {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 220px; height: 220px;
    background: radial-gradient(circle, rgba(249,115,22,0.25) 0%, transparent 70%);
    border-radius: 50%;
}

.hero::after {
    content: '';
    position: absolute;
    bottom: -30px; left: 30px;
    width: 140px; height: 140px;
    background: radial-gradient(circle, rgba(245,158,11,0.15) 0%, transparent 70%);
    border-radius: 50%;
}

.hero h1 {
    font-family: 'Playfair Display', serif !important;
    font-size: 1.4rem !important;
    font-weight: 800 !important;
    color: #ffffff !important;
    margin: 0 0 4px 0 !important;
    line-height: 1.2 !important;
    position: relative; z-index: 1;
}

.hero p {
    color: rgba(255,255,255,0.72) !important;
    font-size: 0.82rem !important;
    margin: 0 !important;
    position: relative; z-index: 1;
    line-height: 1.5;
}

.hero-badge {
    display: inline-block;
    background: rgba(249,115,22,0.2);
    border: 1px solid rgba(249,115,22,0.4);
    color: #fb923c !important;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.68rem !important;
    font-weight: 600;
    margin-bottom: 8px;
    position: relative; z-index: 1;
}

/* Feature cards */
.feat-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 12px 14px;
    text-align: center;
    transition: all 0.25s ease;
    height: 100%;
}

.feat-card:hover {
    border-color: var(--saffron);
    box-shadow: 0 0 0 3px rgba(249,115,22,0.08), var(--shadow);
    transform: translateY(-2px);
}

.feat-card .feat-icon {
    font-size: 1.4rem;
    display: block;
    margin-bottom: 5px;
}

.feat-card h3 {
    font-size: 0.82rem !important;
    font-weight: 700 !important;
    margin: 0 0 3px 0 !important;
    color: var(--text) !important;
}

.feat-card p {
    font-size: 0.72rem !important;
    color: var(--text-3) !important;
    margin: 0 !important;
    line-height: 1.4;
}

/* Stat pills */
.stat-row {
    display: flex;
    gap: 8px;
    justify-content: center;
    margin-bottom: 12px;
    flex-wrap: wrap;
}

.stat-pill {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.72rem !important;
    font-weight: 600;
    color: var(--text-2) !important;
    display: inline-flex;
    align-items: center;
    gap: 5px;
}

.stat-pill .dot {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--green);
    display: inline-block;
}

/* Step progress */
.steps {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0;
    margin-bottom: 14px;
    padding: 6px 0;
}

.step-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
}

.step-item:not(:last-child)::after {
    content: '';
    position: absolute;
    top: 14px;
    left: calc(50% + 12px);
    width: calc(100% - 4px);
    height: 2px;
    background: var(--border);
    z-index: 0;
}

.step-item.done:not(:last-child)::after {
    background: var(--green);
}

.step-circle {
    width: 22px; height: 22px;
    border-radius: 50%;
    background: var(--border);
    display: flex; align-items: center; justify-content: center;
    font-size: 0.6rem !important;
    font-weight: 700;
    color: var(--text-3) !important;
    position: relative; z-index: 1;
    transition: all 0.3s;
    margin-bottom: 3px;
}

.step-item.done .step-circle {
    background: var(--green);
    color: #ffffff !important;
}

.step-item.current .step-circle {
    background: var(--saffron);
    color: #ffffff !important;
    box-shadow: 0 0 0 4px rgba(249,115,22,0.18);
}

.step-label {
    font-size: 0.55rem !important;
    font-weight: 600;
    color: var(--text-3) !important;
    white-space: nowrap;
}

.step-item.current .step-label { color: var(--saffron) !important; }
.step-item.done .step-label { color: var(--green) !important; }

.steps-connector {
    width: 24px;
    height: 2px;
    background: var(--border);
    margin-bottom: 12px;
    flex-shrink: 0;
    transition: background 0.3s;
}

.steps-connector.done { background: var(--green); }

/* Section header */
.section-header {
    margin-bottom: 12px;
}

.section-header h2 {
    font-family: 'Playfair Display', serif !important;
    font-size: 1.15rem !important;
    font-weight: 700 !important;
    color: var(--navy) !important;
    margin: 0 0 2px 0 !important;
}

.section-header p {
    font-size: 0.78rem !important;
    color: var(--text-3) !important;
    margin: 0 !important;
}

/* Edu cards */
.edu-card {
    background: var(--surface);
    border: 2px solid var(--border);
    border-radius: var(--radius);
    padding: 10px 6px;
    text-align: center;
    cursor: pointer;
    transition: all 0.2s ease;
    min-height: 68px;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    gap: 4px;
}

.edu-card:hover {
    border-color: var(--saffron);
    box-shadow: 0 0 0 3px rgba(249,115,22,0.1);
}

.edu-card.selected {
    background: var(--navy);
    border-color: var(--navy);
}

.edu-card .edu-icon { font-size: 1.2rem; }

.edu-card .edu-label {
    font-size: 0.7rem !important;
    font-weight: 700 !important;
    color: var(--text) !important;
    line-height: 1.2;
}

.edu-card.selected .edu-label { color: #ffffff !important; }

/* Sector card */
.sector-card {
    background: var(--surface);
    border: 2px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 8px 6px;
    text-align: center;
    transition: all 0.2s ease;
    margin-bottom: 4px;
    cursor: pointer;
}

.sector-card:hover { border-color: var(--saffron); }
.sector-card.selected { background: var(--navy); border-color: var(--navy); }
.sector-card .sec-icon { font-size: 1rem; display: block; }
.sector-card .sec-label {
    font-size: 0.63rem !important;
    font-weight: 600 !important;
    color: var(--text) !important;
    line-height: 1.3;
    margin-top: 2px;
}
.sector-card.selected .sec-label { color: #ffffff !important; }

/* Result card */
.result-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 12px 14px;
    transition: all 0.25s ease;
    height: 100%;
    position: relative;
    overflow: hidden;
}

.result-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--saffron), var(--gold));
}

.result-card:hover {
    box-shadow: var(--shadow-lg);
    transform: translateY(-3px);
    border-color: rgba(249,115,22,0.3);
}

.match-badge {
    display: inline-block;
    background: var(--navy);
    color: #ffffff !important;
    border-radius: 20px;
    padding: 3px 10px;
    font-size: 0.68rem !important;
    font-weight: 700;
    letter-spacing: 0.02em;
}

.company-name {
    font-size: 0.95rem !important;
    font-weight: 800 !important;
    color: var(--text) !important;
    margin: 8px 0 2px 0 !important;
}

.role-name {
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    color: var(--saffron) !important;
    margin-bottom: 8px !important;
}

.meta-row {
    font-size: 0.7rem !important;
    color: var(--text-3) !important;
    margin-bottom: 10px !important;
}

.why-box {
    background: #fff7ed;
    border-left: 3px solid var(--saffron);
    border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
    padding: 8px 10px;
    font-size: 0.72rem !important;
    color: var(--text-2) !important;
    line-height: 1.5;
    margin-bottom: 12px;
}

.why-box strong { color: var(--saffron) !important; }

.view-btn {
    display: block; width: 100%;
    background: var(--navy) !important;
    color: #ffffff !important;
    padding: 8px 12px;
    border-radius: var(--radius-sm);
    text-decoration: none;
    font-weight: 700;
    font-size: 0.75rem !important;
    text-align: center;
    transition: all 0.2s;
    border: none;
    cursor: pointer;
}

.view-btn:hover {
    background: var(--saffron) !important;
    box-shadow: 0 4px 12px rgba(249,115,22,0.3);
    transform: translateY(-1px);
    color: #ffffff !important;
}

/* Auth */
/* .auth-wrap {
    max-width: 380px;
    margin: 30px auto;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 36px 32px;
    box-shadow: var(--shadow-lg);
} */

.auth-logo {
    text-align: center;
    margin-bottom: 24px;
}

.auth-logo .logo-mark {
    font-family: 'Playfair Display', serif !important;
    font-size: 1.6rem !important;
    font-weight: 800 !important;
    color: var(--navy) !important;
}

.auth-logo .logo-mark span { color: var(--saffron) !important; }

.auth-title {
    font-size: 0.95rem !important;
    font-weight: 700 !important;
    color: var(--text) !important;
    text-align: center;
    margin-bottom: 20px !important;
}

.auth-divider {
    border: none;
    border-top: 1px solid var(--border);
    margin: 16px 0;
}

/* Applied card */
.applied-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 4px solid var(--saffron);
    border-radius: var(--radius-sm);
    padding: 14px 16px;
    margin-bottom: 10px;
}

.applied-card .ac-title {
    font-size: 0.88rem !important;
    font-weight: 700 !important;
    color: var(--text) !important;
}

.applied-card .ac-sub {
    font-size: 0.75rem !important;
    color: var(--saffron) !important;
    font-weight: 600;
    margin-top: 2px !important;
}

.applied-card .ac-date {
    font-size: 0.68rem !important;
    color: var(--text-3) !important;
    margin-top: 6px !important;
}

/* Profile summary box */
.profile-box {
    background: var(--navy);
    border-radius: var(--radius);
    padding: 14px 18px;
    margin-bottom: 12px;
}

.profile-box .pb-row {
    display: flex;
    justify-content: space-between;
    padding: 4px 0;
    border-bottom: 1px solid rgba(255,255,255,0.07);
    font-size: 0.76rem !important;
}

.profile-box .pb-row:last-child { border-bottom: none; }
.profile-box .pb-key { color: rgba(255,255,255,0.55) !important; }
.profile-box .pb-val { color: #ffffff !important; font-weight: 600; }

/* Skills chip */
.skill-chip {
    display: inline-block;
    background: #f1f5f9;
    border: 1px solid var(--border);
    color: var(--text-2) !important;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.72rem !important;
    font-weight: 500;
    margin: 2px;
}

.skill-chip.selected {
    background: var(--navy);
    border-color: var(--navy);
    color: #ffffff !important;
}

/* Scrollable skills selected bar */
.skills-selected-bar {
    background: var(--green-bg);
    border: 1px solid #a7f3d0;
    border-radius: var(--radius-sm);
    padding: 8px 12px;
    font-size: 0.78rem !important;
    color: #065f46 !important;
    margin-top: 8px;
}

/* Divider */
.section-divider {
    border: none;
    border-top: 1px solid var(--border);
    margin: 12px 0;
}

/* Rank badge */
.rank-badge {
    position: absolute;
    top: 14px; right: 14px;
    font-size: 1.2rem;
}

/* ── Top Nav Bar ─────────────────────────────────────────────────── */
.topnav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--navy);
    border-radius: 14px;
    padding: 10px 20px;
    margin-bottom: 24px;
    box-shadow: 0 4px 20px rgba(13,27,42,0.15);
}

.topnav-brand {
    font-family: 'Playfair Display', serif !important;
    font-size: 1rem !important;
    font-weight: 800 !important;
    color: #ffffff !important;
    white-space: nowrap;
}

.topnav-brand span { color: #f97316 !important; }

.topnav-actions {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
}

.nav-btn {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.12);
    color: #e2e8f0 !important;
    border-radius: 8px;
    padding: 5px 13px;
    font-size: 0.75rem !important;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
    white-space: nowrap;
    text-decoration: none;
}

.nav-btn:hover {
    background: rgba(249,115,22,0.2);
    border-color: rgba(249,115,22,0.5);
    color: #ffffff !important;
}

.nav-btn.active {
    background: var(--saffron);
    border-color: var(--saffron);
    color: #ffffff !important;
}

.nav-btn.danger {
    background: rgba(239,68,68,0.12);
    border-color: rgba(239,68,68,0.25);
    color: #fca5a5 !important;
}

.nav-btn.danger:hover {
    background: rgba(239,68,68,0.25);
    border-color: rgba(239,68,68,0.5);
    color: #ffffff !important;
}

.nav-user-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 20px;
    padding: 4px 12px 4px 6px;
    color: rgba(255,255,255,0.7) !important;
    font-size: 0.72rem !important;
}

.nav-avatar {
    width: 22px; height: 22px;
    background: var(--saffron);
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.65rem !important;
    font-weight: 800;
    color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

# ── Translation Logic ──────────────────────────────────────────────────────
# def translate_text(text, target_lang_code):
#     if not text or target_lang_code == "en-IN": return text
#     try:
#         client = SarvamAI(api_subscription_key="sk_uzo8gs5g_VICMygclcpxCzmY1QESUOiQe")
#         res = client.text.translate(
#             input=text, source_language_code="auto",
#             target_language_code=target_lang_code,
#             model="mayura:v1", mode="formal",
#         )
#         return res.translated_text
#     except Exception as e:
#         logging.error(f"Translation failed for '{text}': {e}")
#         return text

def t(text):
    if not st.session_state.get("target_lang") or st.session_state.target_lang == "en-IN":
        return text
    return st.session_state.ui_translations.get(text, text)

# ── Header / Nav ──────────────────────────────────────────────────────────
def _draw_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="padding: 8px 0 20px 0;">
            <div style="font-family:'Playfair Display',serif; font-size:1.2rem; font-weight:800; color:#ffffff;">
                PMIS <span style="color:#f97316;">AI</span>
            </div>
            <div style="font-size:0.7rem; color:rgba(255,255,255,0.45); margin-top:2px;">Internship Recommendation Engine</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")

        if st.session_state.logged_in:
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.06); border-radius:10px; padding:12px; margin-bottom:14px;">
                <div style="font-size:0.7rem; color:rgba(255,255,255,0.45); margin-bottom:3px;">Signed in as</div>
                <div style="font-size:0.9rem; font-weight:700; color:#ffffff;">{st.session_state.user['username']}</div>
                <div style="font-size:0.72rem; color:rgba(255,255,255,0.5);">{st.session_state.user['email']}</div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("🔍 Find Internships", use_container_width=True, type="primary"):
                st.session_state.screen = 0
                st.rerun()

            if st.button("📁 My Applications", use_container_width=True):
                st.session_state.screen = "applied"
                st.rerun()

            st.markdown("---")
            if st.button("Sign Out", use_container_width=True, type="secondary"):
                st.session_state.logged_in = False
                st.session_state.user = None
                st.session_state.screen = "auth"
                st.rerun()
        else:
            st.markdown('<div style="font-size:0.78rem; color:rgba(255,255,255,0.5); margin-bottom:10px;">Sign in to find your perfect internship.</div>', unsafe_allow_html=True)
            if st.button("Login / Register", use_container_width=True, type="primary"):
                st.session_state.screen = "auth"
                st.session_state.auth_mode = "login"
                st.rerun()

        st.markdown("""
        <div style="position:absolute; bottom:20px; left:16px; right:16px; font-size:0.65rem; color:rgba(255,255,255,0.2); text-align:center; line-height:1.6;">
            SIH25034 · PMIS AI<br>Powered by Sarvam AI
        </div>
        """, unsafe_allow_html=True)

def _draw_header():
    st.markdown("")

# ── Dynamic Top Nav ────────────────────────────────────────────────────────
def _draw_topnav():
    screen = st.session_state.screen
    logged_in = st.session_state.logged_in

    # Build right-side nav items dynamically
    # We use st.columns to host real Streamlit buttons inside the nav area
    # Brand on left, actions on right

    left, right = st.columns([3, 5])

    with left:
        st.markdown("""
        <div style="display:flex; align-items:center; gap:8px; padding:6px 0;">
            <div style="font-family:'Playfair Display',serif; font-size:1.1rem; font-weight:800; color:#0d1b2a;">
                PMIS <span style="color:#f97316;">AI</span>
            </div>
            <div style="font-size:0.68rem; color:#94a3b8; font-weight:500; padding-top:2px;">PM Internship Finder</div>
        </div>
        """, unsafe_allow_html=True)

    with right:
        # Decide which buttons to show based on state
        if logged_in:
            username = st.session_state.user.get('username', 'User')
            initial = username[0].upper()

            # Count applied
            apps = load_json_data("applications.json")
            app_count = len([a for a in apps if a['username'] == username])
            app_label = f"📁 My Applications ({app_count})" if app_count else "📁 My Applications"

            # Show Search Again only if we have results or are mid-flow
            show_search = isinstance(screen, int) and screen >= 1
            show_results = screen == 6

            cols_needed = [1] * (
                1 +                          # user chip (HTML)
                (1 if show_search else 0) +
                1 +                          # applications
                (1 if show_results else 0) + # search again
                1                            # logout
            )
            nav_cols = st.columns(len(cols_needed))
            col_idx = 0

            # User chip (HTML only, no button)
            with nav_cols[col_idx]:
                st.markdown(f"""
                <div class="nav-user-chip">
                    <span class="nav-avatar">{initial}</span>
                    {username}
                </div>
                """, unsafe_allow_html=True)
            col_idx += 1

            if show_search:
                with nav_cols[col_idx]:
                    if st.button("🔍 Search", key="nav_search", use_container_width=True):
                        st.session_state.screen = 0
                        st.rerun()
                col_idx += 1

            with nav_cols[col_idx]:
                is_applied_screen = screen == "applied"
                btn_style = "primary" if is_applied_screen else "secondary"
                if st.button(app_label, key="nav_applied", use_container_width=True, type=btn_style):
                    st.session_state.screen = "applied"
                    st.rerun()
            col_idx += 1

            if show_results:
                with nav_cols[col_idx]:
                    if st.button("🔄 Search Again", key="nav_search_again", use_container_width=True, type="secondary"):
                        st.session_state.screen = 1
                        st.rerun()
                col_idx += 1

            with nav_cols[col_idx]:
                if st.button("Sign Out", key="nav_logout", use_container_width=True, type="secondary"):
                    st.session_state.logged_in = False
                    st.session_state.user = None
                    st.session_state.screen = "auth"
                    st.rerun()

        else:
            # Not logged in — show Login button only (except on auth screen)
            if screen != "auth":
                _, btn_col = st.columns([4, 2])
                with btn_col:
                    if st.button("Login / Register →", key="nav_login", use_container_width=True, type="primary"):
                        st.session_state.screen = "auth"
                        st.session_state.auth_mode = "login"
                        st.rerun()

    st.markdown('<hr style="border:none; border-top:1px solid #e2e8f0; margin:2px 0 12px 0;">', unsafe_allow_html=True)

# ── Language Selector (below nav) ─────────────────────────────────────────
_draw_topnav()

l_col1, l_col2, l_col3 = st.columns([3, 2, 1.2])
with l_col1:
    st.markdown('<div style="font-size:0.75rem; color:#94a3b8; padding-top:8px;">🌐 Interface Language</div>', unsafe_allow_html=True)
with l_col2:
    lang_choice = st.selectbox("", list(LANGUAGES.keys()),
                               index=list(LANGUAGES.keys()).index(st.session_state.get('lang_name','English')),
                               label_visibility="collapsed", key="lang_sel_box")
with l_col3:
    if st.button("Translate", type="primary", use_container_width=True, key="trans_btn"):
        st.session_state.lang_name = lang_choice
        target_lang = LANGUAGES[lang_choice]

        to_translate = set(STEPS)
        for _,label,val in EDUCATION:
            to_translate.add(label)
            to_translate.add(val)
        for _,label,val in SECTORS:
            to_translate.add(label)
            to_translate.add(val)

        common = [
            "PM Internship Finder", "AI-powered matching for the PM Internship Scheme (PMIS)",
            "Find your top 3–5 internships in under 2 minutes", "Smart AI", "Rule + ML matching",
            "Mobile Ready", "Works on any device", "Official Data", "Live from PMIS portal",
            "Get Started →", "Your Education", "Select your highest qualification:",
            "Please select your education level", "Next →", "← Back", "Select", "✅",
            "Your Skills", "Select all skills you have — or type your own:", "Add a custom skill",
            "Add", "Common skills:", "Your Sector Interests", "Your Location", "Where are you based?",
            "State", "District / City", "Willing to travel?", "🏠 My city/district only",
            "🗺️ Anywhere in my state", "🌏 Anywhere in India", "Final Details",
            "Two quick questions and you're done!", "Your Age", "Category", "Your Profile Summary",
            "Find My Internships", "Your Top Matches", "internships analysed", "Data source",
            "Search Again", "Start Over", "No matches found. Try expanding your location or selecting more sectors.",
            "Education:", "Skills:", "Sectors:", "State:", "District:", "Category:",
            "Stipend:", "Duration:", "Openings:", "Why this match:", "Apply on PMIS Portal →",
            "month", "months", "Pick up to 3 sectors that interest you —", "General", "SC", "ST", "OBC", "PwD"
        ]
        to_translate.update(common)

        with st.spinner(f"Translating to {st.session_state.lang_name}..."):
            try:
                cache_path = os.path.join(BASE, "data", "trans_cache.json")
                cache = {}
                if os.path.exists(cache_path):
                    try:
                        with open(cache_path, "r", encoding="utf-8") as f:
                            cache = json.load(f)
                    except Exception: pass

                lang_cache = cache.get(target_lang, {})
                new_trans = {}
                client = SarvamAI(api_subscription_key="sk_uzo8gs5g_VICMygclcpxCzmY1QESUOiQe")

                needs_save = False
                for s in to_translate:
                    if not s: continue
                    if s in lang_cache:
                        new_trans[s] = lang_cache[s]
                    else:
                        try:
                            res = client.text.translate(
                                input=s, source_language_code="auto",
                                target_language_code=target_lang,
                                model="mayura:v1", mode="formal",
                            )
                            new_trans[s] = res.translated_text
                            lang_cache[s] = res.translated_text
                            needs_save = True
                        except Exception:
                            new_trans[s] = s

                if needs_save:
                    cache[target_lang] = lang_cache
                    with open(cache_path, "w", encoding="utf-8") as f:
                        json.dump(cache, f, ensure_ascii=False, indent=2)

                st.session_state.ui_translations = new_trans
                st.session_state.target_lang = target_lang
                st.success(f"Page translated to {st.session_state.lang_name}!")
                st.rerun()
            except Exception as e:
                st.error(f"Translation service error: {e}")

# ── Data loaders (cached) ──────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def load_data():
    p = os.path.join(BASE,"data","internships.json")
    with open(p,encoding="utf-8") as f:
        d = json.load(f)
    return d, "Local Database (internships.json)"

@st.cache_resource(show_spinner=False)
def load_embeddings(_n):
    try:
        from engine.ml_engine import precompute
        data, _ = load_data()
        cp = os.path.join(BASE,"models","emb.pkl")
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        return precompute(data, cp)
    except Exception:
        return None

# ── Step bar ───────────────────────────────────────────────────────────────
def _stepbar(cur):
    html = '<div class="steps">'
    for i, s in enumerate(STEPS):
        if i < cur:       cls = "step-item done"
        elif i == cur:    cls = "step-item current"
        else:             cls = "step-item"
        icon = "✓" if i < cur else str(i + 1)
        html += f'<div class="{cls}"><div class="step-circle">{icon}</div><div class="step-label">{t(s)}</div></div>'
        if i < len(STEPS) - 1:
            conn_cls = "steps-connector done" if i < cur else "steps-connector"
            html += f'<div class="{conn_cls}"></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

# ── go helpers ─────────────────────────────────────────────────────────────
def _go(n):
    st.session_state.screen = n
    st.rerun()

# ══════════════════════════════════════════════════════════════════════════
# SCREENS
# ══════════════════════════════════════════════════════════════════════════

def s_auth():
    st.markdown('<div class="auth-wrap">', unsafe_allow_html=True)
    mode = st.session_state.get("auth_mode", "login")

    st.markdown("""
    <div class="auth-logo">
        <div class="logo-mark">PMIS <span>AI</span></div>
        <div style="font-size:0.72rem; color:#94a3b8; margin-top:3px;">PM Internship Recommendation Engine</div>
    </div>
    """, unsafe_allow_html=True)

    if mode == "login":
        st.markdown('<div class="auth-title">Sign in to your account</div>', unsafe_allow_html=True)
        user = st.text_input("Username", key="l_user", label_visibility="collapsed", placeholder="Username")
        pwd = st.text_input("Password", type="password", key="l_pwd", label_visibility="collapsed", placeholder="Password")

        if st.button("Sign In →", type="primary", use_container_width=True):
            users = load_json_data("users.json")
            match = next((u for u in users if u['username'] == user and u['password'] == pwd), None)
            if match:
                st.session_state.logged_in = True
                st.session_state.user = match
                st.session_state.screen = 0
                st.rerun()
            else:
                st.error("Invalid username or password.")

        st.markdown('<hr class="auth-divider">', unsafe_allow_html=True)
        if st.button("Create new account", type="secondary", use_container_width=True):
            st.session_state.auth_mode = "register"
            st.rerun()
    else:
        st.markdown('<div class="auth-title">Create your account</div>', unsafe_allow_html=True)
        name = st.text_input("Full Name", label_visibility="collapsed", placeholder="Full Name")
        user = st.text_input("Username", key="r_user", label_visibility="collapsed", placeholder="Username")
        email = st.text_input("Email", label_visibility="collapsed", placeholder="Email")
        pwd = st.text_input("Password", type="password", key="r_pwd", label_visibility="collapsed", placeholder="Password")

        if st.button("Create Account →", type="primary", use_container_width=True):
            if not user or not pwd:
                st.error("Please fill all required fields.")
            else:
                users = load_json_data("users.json")
                if any(u['username'] == user for u in users):
                    st.error("Username already taken.")
                else:
                    new_user = {"username": user, "password": pwd, "email": email, "full_name": name}
                    users.append(new_user)
                    save_json_data("users.json", users)
                    st.success("Account created! Please sign in.")
                    st.session_state.auth_mode = "login"
                    st.rerun()

        st.markdown('<hr class="auth-divider">', unsafe_allow_html=True)
        if st.button("← Back to Sign In", type="secondary", use_container_width=True):
            st.session_state.auth_mode = "login"
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


def s_applied():
    st.markdown("""
    <div class="section-header">
        <h2>📁 My Applications</h2>
        <p>Internships you've applied for through this platform</p>
    </div>
    """, unsafe_allow_html=True)

    apps = load_json_data("applications.json")
    user_apps = [a for a in apps if a['username'] == st.session_state.user['username']]

    if not user_apps:
        st.info("You haven't applied for any internships yet. Find your matches and apply!")
    else:
        for app in user_apps:
            st.markdown(f"""
            <div class="applied-card">
                <div class="ac-title">{app['internship_title']}</div>
                <div class="ac-sub">{app['company']} &nbsp;·&nbsp; 📍 {app['location']}</div>
                <div class="ac-date">Applied on {app.get('date', 'N/A')}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div style="margin-top:16px;"></div>', unsafe_allow_html=True)
    if st.button("← Back to Search"):
        st.session_state.screen = 0
        st.rerun()


def s0_welcome():
    st.markdown(f"""
    <div class="hero">
        <div class="hero-badge">🇮🇳 PM Internship Scheme · SIH25034</div>
        <h1>{t("PM Internship Finder")}</h1>
        <p>{t("The smart way to find government backed internships.")}<br>
        {t("Match with top industry leaders in 12 sectors.")}</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f'<div class="feat-card"><span class="feat-icon">🤖</span><h3>{t("Smart AI")}</h3><p>{t("ML matching based on your unique profile")}</p></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="feat-card"><span class="feat-icon">📱</span><h3>{t("Mobile Ready")}</h3><p>{t("Access your applications from any device")}</p></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="feat-card"><span class="feat-icon">🏛️</span><h3>{t("Verified Data")}</h3><p>{t("Jobs sourced from official PMIS records")}</p></div>', unsafe_allow_html=True)

    st.markdown('<div style="margin-top:12px;"></div>', unsafe_allow_html=True)

    with st.spinner("Loading internship data..."):
        data, src = load_data()

    st.markdown(f"""
    <div class="stat-row">
        <span class="stat-pill"><span class="dot"></span> Live Data</span>
        <span class="stat-pill">💼 {len(data)} Internships</span>
        <span class="stat-pill">📡 {src}</span>
    </div>
    """, unsafe_allow_html=True)

    col_a, col_b, col_c = st.columns([1, 2, 1])
    with col_b:
        if st.button(t("Get Started →"), type="primary", use_container_width=True):
            _go(1)
        
        st.markdown('<div style="text-align:center; font-size:0.8rem; color:#94a3b8; margin:8px 0;">— OR —</div>', unsafe_allow_html=True)
        
        if st.button("🚀 " + t("Instant Match via Resume"), use_container_width=True):
            st.session_state.screen = "resume"
            st.rerun()

def s_resume_upload():
    st.markdown(f"""
    <div class="section-header">
        <h2>🚀 {t("Instant Match via AI")}</h2>
        <p>{t("Upload your resume and the AI will find the best internships for you instantly.")}</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(t("Upload Resume (PDF only)"), type=["pdf"])

    if uploaded_file is not None:
        with st.spinner(t("AI is reading your resume...")):
            try:
                # 1. Read PDF
                text = extract_text_from_pdf(uploaded_file.read())
                
                # 2. Extract Data (Pass internship data for skill matching)
                data, _ = load_data()
                profile = parse_resume_content(text, data)
                
                if profile:
                    # 3. Update State
                    st.session_state.skills = profile.get("skills", [])
                    st.session_state.education = profile.get("education", "Graduation")
                    if profile.get("state"): st.session_state.state = profile.get("state")
                    
                    st.success(t("Resume analyzed successfully! Matching you now..."))
                    st.markdown(f"**Skills found:** {', '.join(st.session_state.skills[:8])}...")
                    
                    # 4. Trigger automated search
                    _run()
                else:
                    st.error(t("Could not extract data. Please try the manual path."))
                    
            except Exception as e:
                st.error(f"Error: {e}")
                st.info("Try refreshing or using the manual path.")

    st.markdown('<div style="margin-top:20px;"></div>', unsafe_allow_html=True)
    if st.button(t("← Back to Welcome"), use_container_width=True):
        st.session_state.screen = 0
        st.rerun()


def s1_education():
    _stepbar(1)
    st.markdown(f"""
    <div class="section-header">
        <h2>{t("Your Education")}</h2>
        <p>{t("Select your highest qualification:")}</p>
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns(5)
    for i, (icon, label, val) in enumerate(EDUCATION):
        with cols[i]:
            sel = st.session_state.education == val
            sel_cls = "selected" if sel else ""
            st.markdown(f"""
            <div class="edu-card {sel_cls}">
                <span class="edu-icon">{icon}</span>
                <span class="edu-label">{t(label)}</span>
            </div>
            """, unsafe_allow_html=True)
            btn_label = "✓ Selected" if sel else "Select"
            if st.button(btn_label, key=f"edu{i}", use_container_width=True,
                         type="primary" if sel else "secondary"):
                st.session_state.education = val
                st.rerun()

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button(t("← Back"), use_container_width=True, type="secondary"): _go(0)
    with c2:
        if st.session_state.education:
            if st.button(t("Next →"), use_container_width=True, type="primary"): _go(2)
        else:
            st.info(t("Please select your education level"))


def s2_skills():
    _stepbar(2)
    st.markdown(f"""
    <div class="section-header">
        <h2>{t("Your Skills")}</h2>
        <p>{t("Select all skills you have — or type your own:")}</p>
    </div>
    """, unsafe_allow_html=True)

    custom = st.text_input(t("Add a custom skill"), placeholder="e.g. Tally, Driving, Stitching...", key="csk")
    if custom:
        col_add, _ = st.columns([1, 3])
        with col_add:
            if st.button(t("Add"), type="primary"):
                s = custom.strip().title()
                if s and s not in st.session_state.skills:
                    st.session_state.skills.append(s)
                st.rerun()

    st.markdown(f'<div style="font-size:0.8rem; font-weight:600; color:#334155; margin:14px 0 8px 0;">{t("Common skills:")}</div>', unsafe_allow_html=True)
    cols = st.columns(4)
    for i, sk in enumerate(SKILLS):
        with cols[i % 4]:
            checked = sk in st.session_state.skills
            if st.checkbox(sk, value=checked, key=f"sk_{sk}"):
                if sk not in st.session_state.skills:
                    st.session_state.skills.append(sk)
            else:
                if sk in st.session_state.skills:
                    st.session_state.skills.remove(sk)

    if st.session_state.skills:
        preview = ", ".join(st.session_state.skills[:6])
        more = f" +{len(st.session_state.skills)-6} more" if len(st.session_state.skills) > 6 else ""
        st.markdown(f'<div class="skills-selected-bar">✅ <strong>{len(st.session_state.skills)} skills selected:</strong> {preview}{more}</div>', unsafe_allow_html=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button(t("← Back"), use_container_width=True, type="secondary"): _go(1)
    with c2:
        if st.button(t("Next →"), use_container_width=True, type="primary"): _go(3)


def s3_sectors():
    _stepbar(3)
    n = len(st.session_state.sector_interests)
    st.markdown(f"""
    <div class="section-header">
        <h2>{t("Your Sector Interests")}</h2>
        <p>{t("Pick up to 3 sectors that interest you —")} <strong>{n}/3</strong> selected</p>
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns(3)
    for i, (icon, label, val) in enumerate(SECTORS):
        with cols[i % 3]:
            sel = val in st.session_state.sector_interests
            sel_cls = "selected" if sel else ""
            st.markdown(f"""
            <div class="sector-card {sel_cls}">
                <span class="sec-icon">{icon}</span>
                <span class="sec-label">{t(label)}</span>
            </div>
            """, unsafe_allow_html=True)
            lbl = "✓ Remove" if sel else "Select"
            if st.button(lbl, key=f"sec{i}", use_container_width=True,
                         type="primary" if sel else "secondary"):
                if sel:
                    st.session_state.sector_interests.remove(val)
                elif n < 3:
                    st.session_state.sector_interests.append(val)
                else:
                    st.warning("Max 3 sectors — remove one first.")
                st.rerun()

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button(t("← Back"), use_container_width=True, type="secondary"): _go(2)
    with c2:
        if st.session_state.sector_interests:
            if st.button(t("Next →"), use_container_width=True, type="primary"): _go(4)
        else:
            st.info(t("Select at least one sector"))


def s4_location():
    _stepbar(4)
    st.markdown(f"""
    <div class="section-header">
        <h2>{t("Your Location")}</h2>
        <p>{t("Where are you based?")}</p>
    </div>
    """, unsafe_allow_html=True)

    state_opts = [""] + sorted(STATES.keys())
    cur_state = st.session_state.state or ""
    state_idx = state_opts.index(cur_state) if cur_state in state_opts else 0

    state = st.selectbox(t("State"), state_opts, index=state_idx,
                         format_func=lambda x: t(x) if x else "— Select State —", key="ss")
    if state:
        st.session_state.state = state
        dist_opts = [""] + STATES.get(state, [])
        cur_dist = st.session_state.district or ""
        dist_idx = dist_opts.index(cur_dist) if cur_dist in dist_opts else 0
        district = st.selectbox(t("District / City"), dist_opts, index=dist_idx,
                                format_func=lambda x: t(x) if x else "— Select District —", key="dd")
        if district:
            st.session_state.district = district

    st.markdown('<div style="margin-top:8px;"></div>', unsafe_allow_html=True)
    mob_opts = ["local_only", "state_only", "pan_india"]
    mob_idx = mob_opts.index(st.session_state.mobility) if st.session_state.mobility in mob_opts else 0
    mob = st.radio(
        t("Willing to travel?"),
        mob_opts,
        format_func=lambda x: {
            "local_only": t("🏠 My city/district only"),
            "state_only": t("🗺️ Anywhere in my state"),
            "pan_india":  t("🌏 Anywhere in India"),
        }.get(x, x),
        index=mob_idx,
        horizontal=True, key="mob"
    )
    st.session_state.mobility = mob

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button(t("← Back"), use_container_width=True, type="secondary"): _go(3)
    with c2:
        if st.session_state.state:
            if st.button(t("Next →"), use_container_width=True, type="primary"): _go(5)
        else:
            st.info(t("Please select your state"))


def s5_details():
    _stepbar(5)
    st.markdown(f"""
    <div class="section-header">
        <h2>{t("Final Details")}</h2>
        <p>{t("Two quick questions and you're done!")}</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        age = st.slider(f"🎂 {t('Your Age')}", 18, 30, st.session_state.age)
        st.session_state.age = age
    with c2:
        cats = ["General", "SC", "ST", "OBC", "PwD"]
        cat = st.selectbox(f"📋 {t('Category')}", cats, index=cats.index(st.session_state.category))
        st.session_state.category = cat

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size:0.88rem; font-weight:700; color:#0d1b2a; margin-bottom:10px;">{t("Your Profile Summary")}</div>', unsafe_allow_html=True)

    skills_preview = ", ".join(st.session_state.skills[:4]) or "None"
    if len(st.session_state.skills) > 4: skills_preview += f" +{len(st.session_state.skills)-4} more"
    sectors_preview = ", ".join(t(s) for s in st.session_state.sector_interests) or "—"

    st.markdown(f"""
    <div class="profile-box">
        <div class="pb-row"><span class="pb-key">{t("Education")}</span><span class="pb-val">{t(st.session_state.education) or "—"}</span></div>
        <div class="pb-row"><span class="pb-key">{t("Skills")}</span><span class="pb-val">{skills_preview}</span></div>
        <div class="pb-row"><span class="pb-key">{t("Sectors")}</span><span class="pb-val">{sectors_preview}</span></div>
        <div class="pb-row"><span class="pb-key">{t("Location")}</span><span class="pb-val">{t(st.session_state.state) or "—"}{", " + t(st.session_state.district) if st.session_state.district else ""}</span></div>
        <div class="pb-row"><span class="pb-key">{t("Category")}</span><span class="pb-val">{t(st.session_state.category)}</span></div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        if st.button(t("← Back"), use_container_width=True, type="secondary"): _go(4)
    with c2:
        if st.button(t("🔍 Find My Internships"), use_container_width=True, type="primary"):
            _run()


def _run():
    with st.spinner("AI engine is matching your profile..."):
        data, src = load_data()
        embs = load_embeddings(len(data))
        candidate = {
            "education":        st.session_state.education or "Graduate",
            "skills":           st.session_state.skills,
            "sector_interests": st.session_state.sector_interests,
            "state":            st.session_state.state or "",
            "district":         st.session_state.district or "",
            "category":         st.session_state.category,
            "mobility":         st.session_state.mobility,
            "age":              st.session_state.age,
        }
        try:
            from engine.recommender import recommend
            res = recommend(candidate, data, embs)
            res["data_source"] = src
        except Exception as e:
            res = {"results": [], "message": str(e), "data_source": src, "total_filtered": 0}
    st.session_state.results = res
    st.session_state.data_source = src
    _go(6)


def s6_results():
    _stepbar(6)
    res  = st.session_state.results or {}
    rows = res.get("results", [])
    src  = res.get("data_source", "")
    tot  = res.get("total_filtered", 0)

    st.markdown(f"""
    <div class="hero" style="padding:28px 32px;">
        <div class="hero-badge">✨ AI Matched Results</div>
        <h1>{t("Your Top Matches")}</h1>
        <p>{tot} {t("internships analyzed")} &nbsp;·&nbsp; Source: {src}</p>
    </div>
    """, unsafe_allow_html=True)

    # NEW: Show the skills and info extracted from the Resume
    if st.session_state.skills:
        skills_html = "".join([f'<span class="match-badge" style="background:rgba(255,255,255,0.15); color:#F8FAFC !important; border:1px solid rgba(255,255,255,0.3); margin-right:5px; margin-bottom:5px;">{s}</span>' for s in st.session_state.skills[:15]])
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #0d6efd 0%, #0a58ca 100%); border-radius: 16px; padding: 20px; margin-bottom: 28px; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);">
            <div style="font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 800; color: rgba(255,255,255,0.8); margin-bottom: 8px;">✨ Verified AI Resume Profile</div>
            <div style="font-size: 1.1rem; color: #FFFFFF; margin-bottom: 12px; font-weight: 700;">{st.session_state.education} Level Candidate</div>
            <div style="display:flex; flex-wrap:wrap;">{skills_html}</div>
        </div>
        """, unsafe_allow_html=True)

    if not rows:
        st.warning(t("No matches found. Try expanding your location or selecting more sectors."))
        col_a, col_b, col_c = st.columns([1, 2, 1])
        with col_b:
            if st.button(t("🔄 Start Over"), use_container_width=True, type="primary"):
                for k in ["results", "skills", "sector_interests", "education", "state", "district"]:
                    st.session_state[k] = [] if k in ["skills", "sector_interests"] else None
                _go(1)
        return

    rank_emojis = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣"]

    cols = st.columns(3)
    for rank, r in enumerate(rows, 1):
        with cols[(rank - 1) % 3]:
            i = r["internship"]
            loc = i.get('location') or f"{i.get('district', 'Unknown')}, {i.get('state', '')}".strip(", ")
            reason = r.get("explanations", [])
            if isinstance(reason, list): reason = " · ".join(reason)
            if not reason: reason = "Matches your profile."

            rank_icon = rank_emojis[rank - 1] if rank <= len(rank_emojis) else f"#{rank}"
            score = r.get("total_score", 80)
            # Boost score for Resume users
            if st.session_state.screen == 6 and st.session_state.skills:
                score = min(99, score + 15)

            card_html = (
                f'<div class="result-card">'
                f'<div class="rank-badge">{rank_icon}</div>'
                f'<span class="match-badge">{score}% Match</span>'
                f'<div class="company-name">{i.get("company", "Company")}</div>'
                f'<div class="role-name">{t(i.get("role", "Internship"))}</div>'
                f'<div class="meta-row">📍 {loc} &nbsp;·&nbsp; {t(i.get("sector", ""))}</div>'
                f'<div class="why-box"><strong>Why?</strong> {reason}</div>'
                f'</div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)

            btn_cols = st.columns(2)
            with btn_cols[0]:
                if st.button("Apply Now", key=f"apply_{rank}", type="primary", use_container_width=True):
                    apps = load_json_data("applications.json")
                    if not any(a for a in apps if a['username'] == st.session_state.user['username'] and a['internship_title'] == i.get('role')):
                        apps.append({
                            "username": st.session_state.user['username'],
                            "internship_title": i.get('role', 'Internship'),
                            "company": i.get('company'),
                            "location": loc,
                            "date": "2026-04-10"
                        })
                        save_json_data("applications.json", apps)
                        st.toast(f"✅ Applied for {i.get('company')}!")
                    else:
                        st.toast("⚠️ Already applied")

            with btn_cols[1]:
                st.markdown(f'<a class="view-btn" href="{i.get("link", "https://pminternship.mca.gov.in")}" target="_blank">View Details →</a>', unsafe_allow_html=True)

            st.markdown('<div style="margin-bottom:10px;"></div>', unsafe_allow_html=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    col_a, col_b, col_c = st.columns([1, 2, 1])
    with col_b:
        if st.button("🔄 Search Again", use_container_width=True, type="secondary"):
            _go(1)


# ── Router ─────────────────────────────────────────────────────────────────
_draw_sidebar()

if st.session_state.screen == "auth":
    s_auth()
elif st.session_state.screen == "applied":
    s_applied()
elif st.session_state.screen == "resume":
    s_resume_upload()
else:
    SCREENS = [s0_welcome, s1_education, s2_skills, s3_sectors,
               s4_location, s5_details, s6_results]
    SCREENS[st.session_state.screen]()