"""engine/rule_engine.py — hard filter + weighted scoring"""

EDU_RANK = {
    "10th":1,"10":1,"matric":1,"class 10":1,
    "12th":2,"12":2,"hsc":2,"puc":2,"iti":2,
    "diploma":3,"polytechnic":3,
    "graduate":4,"graduation":4,"degree":4,
    "b.com":4,"b.sc":4,"b.a":4,"btech":4,"b.tech":4,"be":4,
}

def _edu(s):
    s = s.lower().strip()
    for k,v in EDU_RANK.items():
        if k in s: return v
    return 2

def hard_filter(candidate, internships):
    ce   = _edu(candidate.get("education","Graduate"))
    mob  = candidate.get("mobility","pan_india")
    cd   = candidate.get("district","").lower().strip()
    cs   = candidate.get("state","").lower().strip()
    out  = []
    for i in internships:
        if ce < _edu(i.get("min_qualification","Graduate")): continue
        if mob == "local_only" and cd and i.get("district","").lower() != cd: continue
        if mob == "state_only" and cs and i.get("state","").lower()   != cs: continue
        out.append(i)
    return out

def rule_score(candidate, internship):
    s = {"sector":0,"location":0,"diversity":0,"explanations":[]}

    # Sector — 40 pts
    ci_sectors = [x.lower() for x in candidate.get("sector_interests",[])]
    isec       = internship.get("sector","").lower()
    if any(c in isec or isec in c for c in ci_sectors):
        s["sector"] = 40
        s["explanations"].append(f"✅ Matches your {internship.get('sector')} interest")
    elif any(w in isec for c in ci_sectors for w in c.split() if len(w)>3):
        s["sector"] = 20
        s["explanations"].append(f"🔶 Partial sector match")

    # Location — 25 pts
    cd = candidate.get("district","").lower().strip()
    cs = candidate.get("state","").lower().strip()
    id = internship.get("district","").lower().strip()
    is_ = internship.get("state","").lower().strip()
    if cd and id and cd == id:
        s["location"] = 25
        s["explanations"].append(f"📍 In your district ({internship.get('district')})")
    elif cs and is_ and cs == is_:
        s["location"] = 15
        s["explanations"].append(f"📍 In your state ({internship.get('state')})")
    elif candidate.get("mobility") == "pan_india":
        s["location"] = 5

    # Diversity bonus — 5 pts  (affirmative action per SIH requirement)
    if candidate.get("category","General").lower() in {"sc","st","obc","pwd","ph"}:
        s["diversity"] = 5
        s["explanations"].append("🎯 Diversity priority (PMIS affirmative action)")

    s["total"] = s["sector"] + s["location"] + s["diversity"]
    return s
