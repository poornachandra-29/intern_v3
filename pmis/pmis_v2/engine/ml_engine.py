"""engine/ml_engine.py — semantic skill matching via sentence-transformers"""
import os, pickle, logging
log = logging.getLogger(__name__)

MODEL_NAME = "all-MiniLM-L6-v2"   # 80 MB, CPU-friendly, free
_model = None

def _get_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer(MODEL_NAME)
            log.info("✅ ML model loaded")
        except Exception as e:
            log.warning(f"ML model unavailable: {e}")
            _model = False
    return _model if _model else None

def _intern_text(i):
    parts = []
    if i.get("role"):   parts.append(f"Role: {i['role']}")
    if i.get("sector"): parts.append(f"Sector: {i['sector']}")
    sk = i.get("skills_required",[])
    if sk: parts.append(f"Skills: {', '.join(sk)}")
    return ". ".join(parts)

def _cand_text(c):
    parts = []
    sk = c.get("skills",[])
    if sk: parts.append(f"My skills: {', '.join(sk)}")
    si = c.get("sector_interests",[])
    if si: parts.append(f"Interests: {', '.join(si)}")
    if c.get("education"): parts.append(f"Education: {c['education']}")
    return ". ".join(parts)

def precompute(internships, cache_path=None):
    """Compute embeddings for all internships once; optionally cache to disk."""
    model = _get_model()
    if not model: return None
    if cache_path and os.path.exists(cache_path):
        try:
            with open(cache_path,"rb") as f: emb = pickle.load(f)
            if len(emb) == len(internships):
                log.info(f"Embeddings loaded from cache ({len(emb)})")
                return emb
        except Exception: pass
    texts = [_intern_text(i) for i in internships]
    try:
        emb = model.encode(texts, convert_to_tensor=True, show_progress_bar=False)
        if cache_path:
            os.makedirs(os.path.dirname(cache_path), exist_ok=True)
            with open(cache_path,"wb") as f: pickle.dump(emb, f)
        log.info(f"Computed {len(emb)} embeddings")
        return emb
    except Exception as e:
        log.warning(f"Embedding failed: {e}")
        return None

def ml_score(candidate_emb, idx, embeddings):
    """Return dict with ml_score (0-35) and explanation."""
    if candidate_emb is None or embeddings is None:
        return {"ml_score":0, "ml_explanation":""}
    try:
        from sentence_transformers import util
        sim = util.cos_sim(candidate_emb, embeddings[idx]).item()
        sc  = round(max(0, min(35, sim * 35)), 1)
        if   sc > 25: expl = "🎯 Skills strongly match job requirements"
        elif sc > 15: expl = "✅ Skills partially match requirements"
        elif sc > 8:  expl = "🔶 Some skill overlap found"
        else:         expl = ""
        return {"ml_score": sc, "ml_explanation": expl}
    except Exception as e:
        log.warning(f"ml_score error: {e}")
        return {"ml_score":0, "ml_explanation":""}
