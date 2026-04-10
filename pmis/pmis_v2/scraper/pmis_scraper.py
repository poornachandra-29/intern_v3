"""
scraper/pmis_scraper.py
Scrapes pminternship.mca.gov.in using 3 strategies.
Falls back to local sample data if all fail.
"""
import os, json, time, logging, requests
from bs4 import BeautifulSoup

log = logging.getLogger(__name__)
BASE   = "https://pminternship.mca.gov.in"
HDR    = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

# Official PMIS 25-sector taxonomy normalisation map
SECTOR_MAP = {
    "it":"IT & Software Development","information technology":"IT & Software Development",
    "software":"IT & Software Development","banking":"Banking & Financial Services",
    "finance":"Banking & Financial Services","financial":"Banking & Financial Services",
    "auto":"Automotive","automobile":"Automotive","automotive":"Automotive",
    "pharma":"Pharmaceuticals","pharmaceutical":"Pharmaceuticals",
    "retail":"Retail & Consumer Durables","fmcg":"FMCG","healthcare":"Healthcare",
    "health":"Healthcare","telecom":"Telecom","infrastructure":"Infrastructure & Construction",
    "construction":"Infrastructure & Construction","manufacturing":"Manufacturing & Industrial",
    "chemical":"Chemical Industry","agriculture":"Agriculture","mining":"Metals & Mining",
    "metal":"Metals & Mining","cement":"Cement & Building Materials",
    "hospitality":"Travel & Hospitality","travel":"Travel & Hospitality",
    "media":"Media, Entertainment & Education","consulting":"Consulting Services",
    "oil":"Oil, Gas & Energy","energy":"Oil, Gas & Energy","textile":"Textile Manufacturing",
    "gems":"Gems & Jewellery","housing":"Housing","leather":"Leather and Products",
    "sports":"Sports","defence":"Aviation & Defence","aviation":"Aviation & Defence",
}

def _norm_sector(raw):
    s = raw.lower().strip()
    for k,v in SECTOR_MAP.items():
        if k in s:
            return v
    return raw.title()

# ── Strategy 1: try known REST API endpoints ──────────────────────────────
def _try_api(session):
    endpoints = [
        f"{BASE}/api/v1/internships",
        f"{BASE}/api/internships",
        f"{BASE}/api/opportunities",
        f"{BASE}/api/getInternships",
    ]
    for url in endpoints:
        try:
            r = session.get(url, headers=HDR, timeout=8)
            if r.status_code == 200:
                d = r.json()
                items = d if isinstance(d, list) else next(
                    (d[k] for k in ("data","internships","results","opportunities")
                     if k in d and isinstance(d[k], list)), None)
                if items:
                    log.info(f"✅ API found: {url} ({len(items)} records)")
                    return items
        except Exception:
            pass
    return []

# ── Strategy 2: BeautifulSoup on static HTML ──────────────────────────────
def _try_bs4(session):
    urls = [f"{BASE}/internship-opportunities", f"{BASE}/opportunities", BASE]
    selectors = ["div.internship-card","div.opportunity-card","div.job-card",
                 "div[class*='internship']","div[class*='opportunity']","article"]
    items = []
    for url in urls:
        try:
            r = session.get(url, headers=HDR, timeout=10)
            if r.status_code != 200:
                continue
            soup = BeautifulSoup(r.text, "html.parser")
            cards = []
            for sel in selectors:
                cards = soup.select(sel)
                if cards:
                    break
            for card in cards:
                try:
                    co  = card.select_one("h2,h3,.company-name,[class*='company']")
                    sec = card.select_one(".sector,.category,[class*='sector']")
                    loc = card.select_one(".location,.district,[class*='location']")
                    rol = card.select_one(".role,.title,[class*='role'],[class*='title']")
                    loc_txt = loc.get_text(strip=True) if loc else ""
                    parts   = loc_txt.split(",")
                    items.append({
                        "company":          co.get_text(strip=True)  if co  else "Company",
                        "sector":           _norm_sector(sec.get_text(strip=True) if sec else ""),
                        "role":             rol.get_text(strip=True) if rol else "Internship",
                        "district":         parts[0].strip() if parts else "",
                        "state":            parts[-1].strip() if len(parts)>1 else "",
                        "min_qualification":"Graduate",
                        "skills_required":  [],
                        "stipend":5000, "duration":12, "openings":1, "logo":"🏢",
                    })
                except Exception:
                    pass
            if items:
                break
        except Exception:
            pass
    log.info(f"BeautifulSoup found {len(items)} internships")
    return items

# ── Strategy 3: Playwright (JS-rendered pages) ────────────────────────────
def _try_playwright():
    items = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page    = browser.new_page(user_agent=HDR["User-Agent"])
            captured = []
            def on_response(resp):
                if resp.status == 200 and "/api/" in resp.url:
                    try: captured.append(resp.json())
                    except Exception: pass
            page.on("response", on_response)
            page.goto(f"{BASE}/internship-opportunities", timeout=30000)
            page.wait_for_load_state("networkidle", timeout=20000)
            for _ in range(5):
                page.evaluate("window.scrollTo(0,document.body.scrollHeight)")
                time.sleep(1.5)
            # Check captured API data first
            for d in captured:
                lst = d if isinstance(d,list) else next(
                    (d[k] for k in ("data","internships","results") if k in d and isinstance(d[k],list)), None)
                if lst:
                    browser.close()
                    log.info(f"✅ Playwright captured API: {len(lst)} records")
                    return lst
            # Fallback: DOM scraping
            for card in page.query_selector_all("[class*='internship'],[class*='card']")[:40]:
                try:
                    txt = card.inner_text().strip()
                    if len(txt) > 20:
                        lines = [l.strip() for l in txt.split("\n") if l.strip()]
                        items.append({
                            "company":lines[0] if lines else "Company",
                            "sector":"","role":"Internship","district":"","state":"",
                            "min_qualification":"Graduate","skills_required":[],
                            "stipend":5000,"duration":12,"openings":1,"logo":"🏢",
                        })
                except Exception:
                    pass
            browser.close()
    except ImportError:
        log.warning("Playwright not installed — skipping. Run: pip install playwright && playwright install chromium")
    except Exception as e:
        log.warning(f"Playwright failed: {e}")
    log.info(f"Playwright DOM found {len(items)} internships")
    return items

# ── Load bundled sample data ──────────────────────────────────────────────
def _load_sample():
    path = os.path.join(os.path.dirname(__file__), "..", "data", "internships.json")
    path = os.path.abspath(path)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        log.info(f"Sample data loaded: {len(data)} internships")
        return data
    return []

# ── Public function ────────────────────────────────────────────────────
def scrape_pmis(use_cache=True):
    """
    Returns (list_of_internships, source_label).
    Tries: API → BeautifulSoup → Playwright → Sample data.
    Caches result for 24 hours.
    """
    cache = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "data", "cache.json"))

    # Return cache if fresh (< 24 h)
    if use_cache and os.path.exists(cache):
        age = time.time() - os.path.getmtime(cache)
        if age < 86400:
            with open(cache, encoding="utf-8") as f:
                data = json.load(f)
            log.info(f"Cache hit: {len(data)} internships ({int(age/3600)}h old)")
            return data, f"Live — cached ({int(age/3600)}h ago)"

    session = requests.Session()

    data = _try_api(session)
    src  = "Live — REST API"

    if not data:
        data = _try_bs4(session)
        src  = "Live — scraped HTML"

    if not data:
        data = _try_playwright()
        src  = "Live — Playwright"

    if not data:
        data = _load_sample()
        src  = "Sample data (PMIS portal unreachable)"

    # Save cache
    if data:
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        with open(cache, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    return data, src


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    data, src = scrape_pmis(use_cache=False)
    print(f"\nSource : {src}")
    print(f"Count  : {len(data)}")
    if data:
        print(f"Sample : {data[0]}")
