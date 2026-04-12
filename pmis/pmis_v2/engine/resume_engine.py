"""engine/resume_engine.py — True Mirror Unlimited Parser"""
import json
import logging
import re

log = logging.getLogger(__name__)

VALID_EDU = ["ITI", "Diploma", "Graduation", "Post Graduation"]

def extract_text_from_pdf(file_bytes):
    """Extracts raw text from a PDF file object using pdfplumber."""
    try:
        import pdfplumber
        import io
        text = ""
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    except Exception as e:
        log.error(f"PDF extraction failed: {e}")
        return ""

def parse_resume_content(text, internships_data):
    """
    True Mirror Version: Extracts everything from the 'Skills' section.
    No hardcoded lists, no job-market filters.
    """
    if not text:
        return None

    # Step 1: Normalize text
    lines = text.split('\n')
    all_found_skills = set()
    
    # Step 2: Look for the "Skills" or "Tools" block
    in_skills_section = False
    skill_headers = ['SKILLS', 'TECHNOLOGIES', 'TOOLS', 'EXPERTISE', 'COMPETENCIES', 'PROGRAMMING']
    
    for line in lines:
        clean_line = line.strip()
        if not clean_line: continue
        
        # Check if this line is a header
        if any(h in clean_line.upper() for h in skill_headers) and len(clean_line) < 25:
            in_skills_section = True
            continue
        
        # If we are in the section, extract everything
        if in_skills_section:
            # If we hit another major section (like Experience or Education), we might be done
            # But we'll be generous and keep reading until a very clear new header
            if any(h in clean_line.upper() for h in ['EXPERIENCE', 'EDUCATION', 'PROJECTS', 'AWARDS']) and len(clean_line) < 20:
                in_skills_section = False
                continue
            
            # Split by common delimiters: commas, bullets, pipes, or tabs
            parts = re.split(r'[,|•●▪]| {2,}', clean_line)
            for p in parts:
                p_clean = p.strip().strip(':').strip('-')
                if len(p_clean) > 1 and len(p_clean) < 40:
                    all_found_skills.add(p_clean)

    # Step 3: Global Keyword Backup (Just in case the sections weren't clear)
    # We still look for words that match our database, but only as a backup
    if len(all_found_skills) < 3:
        universal_skill_set = set()
        for job in internships_data:
            for s in job.get("skills_required", []):
                if s: universal_skill_set.add(s.strip())
        
        text_upper = text.upper()
        for skill in universal_skill_set:
            if re.search(r'\b' + re.escape(skill.upper()) + r'\b', text_upper):
                all_found_skills.add(skill)

    # Step 4: Final AI Cleaning (Optional)
    # We use AI ONE LAST TIME only to prettify the list
    try:
        from sarvamai import SarvamAI
        client = SarvamAI(api_subscription_key="sk_uzo8gs5g_VICMygclcpxCzmY1QESUOiQe")
        prompt = f"Format this into a clean comma-separated list of skills: {', '.join(list(all_found_skills)[:30])}"
        res = client.text.translate(input=prompt, source_language_code="en-IN", target_language_code="en-IN", model="mayura:v1")
        if len(res.translated_text) > 10:
            final_list = [s.strip() for s in res.translated_text.split(",") if len(s.strip()) > 1]
            return {"skills": final_list, "education": _detect_edu(text), "state": None}
    except:
        pass

    return {
        "skills": list(all_found_skills),
        "education": _detect_edu(text),
        "state": None
    }

def _detect_edu(text):
    text_upper = text.upper()
    if "ITI" in text_upper: return "ITI"
    if "DIPLOMA" in text_upper: return "Diploma"
    if any(k in text_upper for k in ["MASTER", "M.TECH", "MBA", "PHD", "POST GRADUATE"]):
        return "Post Graduation"
    return "Graduation"
