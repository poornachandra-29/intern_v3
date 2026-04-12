"""engine/recommender.py — combines rule + ML, returns top 3-5"""
import logging
from engine.rule_engine import hard_filter, rule_score
from engine.ml_engine   import ml_score

log = logging.getLogger(__name__)
MIN_SCORE  = 25
MAX_RESULTS = 10

def recommend(candidate, internships, embeddings=None):
    if not internships:
        return {"results":[], "message":"No data. Try again later.", "total_filtered":0}

    possible = hard_filter(candidate, internships)
    if not possible:
        return {"results":[], "message":"No matches. Try wider location or more sectors.", "total_filtered":0}

    from engine.ml_engine import _cand_text, _get_model
    model = _get_model()
    ce = None
    if model and embeddings is not None:
        ct = _cand_text(candidate)
        from sentence_transformers import util
        # Encode ONCE
        ce = model.encode(ct, convert_to_tensor=True)

    scored = []
    for i, intern in enumerate(possible):
        orig_idx = next((j for j,x in enumerate(internships) if x is intern), i)
        r = rule_score(candidate, intern)
        m = ml_score(ce, orig_idx, embeddings)
        total = min(100, round(r["total"] + m["ml_score"]))
        expls = r["explanations"] + ([m["ml_explanation"]] if m["ml_explanation"] else [])
        scored.append({
            "internship":  intern,
            "total_score": total,
            "match_pct":   f"{total}%",
            "sector_pts":  r["sector"],
            "location_pts":r["location"],
            "diversity_pts":r["diversity"],
            "skill_pts":   round(m["ml_score"]),
            "explanations":expls,
        })

    scored.sort(key=lambda x: x["total_score"], reverse=True)
    qualified = [r for r in scored if r["total_score"] >= MIN_SCORE]
    top = (qualified or scored)[:MAX_RESULTS]
    msg = f"Found {len(qualified)} matches out of {len(possible)} filtered. Showing top {len(top)}."
    return {"results":top, "message":msg, "total_filtered":len(possible)}
