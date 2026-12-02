"""LLM integration, scoring, and file extraction for the Resume Reviewer."""
import io
import json
import os
import re

import ollama

from prompts import ANALYSIS_PROMPT, RANKING_PROMPT, SYSTEM

DEFAULT_MODEL = os.environ.get("OLLAMA_MODEL", "phi3.5:3.8b-mini-instruct-q4_0")
MAX_CHARS = 8000  # per document, keeps the prompt inside the context window
LIST_KEYS = ["matched_skills", "inferred_skills", "missing_qualifications",
             "relevant_experience", "recommendations", "suggested_keywords"]
LOCATION_STATUSES = {"remote", "onsite", "unclear", "not_provided"}
FREE_TRAVEL_HOURS = 1.0   # no penalty up to this one-way travel time
FULL_PENALTY_HOURS = 4.0  # penalty reaches its maximum at this travel time
MAX_LOCATION_PENALTY = 10  # points
MAX_ASSUMED = 3  # cap on assumed (inferred) skills per job


def location_penalty(hours) -> float:
    """0 within 1 hour; grows linearly to 10 points at 4 hours; never exceeds 10."""
    if hours is None or hours <= FREE_TRAVEL_HOURS:
        return 0.0
    frac = (hours - FREE_TRAVEL_HOURS) / (FULL_PENALTY_HOURS - FREE_TRAVEL_HOURS)
    return round(min(MAX_LOCATION_PENALTY, MAX_LOCATION_PENALTY * frac), 1)


# ---------- file handling ----------
def extract_text(uploaded) -> str:
    """Read text from a Streamlit UploadedFile (.pdf, .txt, .docx)."""
    name = uploaded.name.lower()
    uploaded.seek(0)
    data = uploaded.read()
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    if name.endswith(".docx"):
        from docx import Document
        return "\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)
    return data.decode("utf-8", errors="ignore")


# ---------- LLM calls ----------
def _parse_json(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise


def _chat(prompt: str, model: str, as_json: bool) -> str:
    resp = ollama.chat(
        model=model,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": prompt}],
        format="json" if as_json else "",
        options={"temperature": 0, "seed": 42, "num_ctx": 8192},  # deterministic-ish
    )
    return resp["message"]["content"]


def _as_str_list(value) -> list:
    if not isinstance(value, list):
        return []
    return [str(v).strip() for v in value if str(v).strip()]


# ---------- analysis + scoring ----------
def analyze(resume: str, job: str, model: str = DEFAULT_MODEL) -> dict:
    """Analyze one resume against one job. Returns structured dict with a match score."""
    prompt = (ANALYSIS_PROMPT
              .replace("<<RESUME>>", resume[:MAX_CHARS])
              .replace("<<JOB>>", job[:MAX_CHARS]))
    data = None
    for _ in range(2):  # retry once on malformed JSON
        try:
            data = _parse_json(_chat(prompt, model, as_json=True))
            break
        except json.JSONDecodeError:
            continue
    if data is None:
        raise ValueError("The model did not return valid JSON.")

    result = {"overall_assessment": str(data.get("overall_assessment", "")).strip()}
    for key in LIST_KEYS:
        result[key] = _as_str_list(data.get(key))
    try:
        exp = max(0, min(100, int(data.get("experience_relevance", 0))))
    except (TypeError, ValueError):
        exp = 0

    # Hallucination check: a "matched" skill must literally appear in the resume.
    # Ones that do not are treated as assumed (inferred) skills instead.
    resume_lower = resume.lower()
    verified = [s for s in result["matched_skills"] if s.lower() in resume_lower]
    moved = [s for s in result["matched_skills"] if s not in verified]
    result["matched_skills"] = verified

    # Assumed skills must not also be listed as stated or missing.
    stated = {s.lower() for s in verified}
    job_lower = job.lower()

    def in_job(skill: str) -> bool:  # assumed skills must be asked for by the job
        parts = [skill] + re.split(r"[/,]| and | or ", skill)
        return any(p.strip().lower() in job_lower for p in parts if len(p.strip()) >= 2)

    assumed = []
    for s_ in result["inferred_skills"] + moved:
        if (s_.lower() not in stated and in_job(s_)
                and s_.lower() not in {a.lower() for a in assumed}):
            assumed.append(s_)
    assumed = assumed[:MAX_ASSUMED]
    result["inferred_skills"] = assumed
    assumed_l = {a.lower() for a in assumed}
    result["missing_qualifications"] = [m for m in result["missing_qualifications"]
                                        if m.lower() not in assumed_l and m.lower() not in stated]

    # Location: penalty depends on estimated travel time (see location_penalty).
    status = str(data.get("location_status", "not_provided")).strip().lower()
    result["location_status"] = status if status in LOCATION_STATUSES else "not_provided"
    result["location_note"] = str(data.get("location_note", "")).strip()
    try:
        hours = float(data.get("travel_hours"))
        hours = max(0.0, min(48.0, hours))
    except (TypeError, ValueError):
        hours = None
    if result["location_status"] != "onsite":
        hours = None
    result["travel_hours"] = hours
    result["location_penalty"] = location_penalty(hours)

    # Score = 70% requirement coverage (stated + assumed) + 30% experience relevance,
    # minus the travel-time location penalty (see README).
    have = len(verified) + len(assumed)
    total = have + len(result["missing_qualifications"])
    coverage = have / total if total else 0.0
    score = 0.7 * coverage * 100 + 0.3 * exp - result["location_penalty"]
    result["skill_coverage"] = round(coverage * 100)
    result["experience_relevance"] = exp
    result["match_score"] = max(0, min(100, round(score)))
    return result


def explain_ranking(ranked: list, model: str = DEFAULT_MODEL) -> str:
    """ranked: list of (title, result) sorted best first. Returns a short explanation."""
    if len(ranked) < 2:
        return ""
    lines = []
    for i, (title, r) in enumerate(ranked, 1):
        line = (f"{i}. {title} (score {r['match_score']}) | candidate's relevant skills: "
                f"{', '.join(r['matched_skills'] + r['inferred_skills']) or 'none listed'}")
        if r["location_penalty"] > 0:
            line += f" | location penalty: {r['location_penalty']} points (long commute)"
        lines.append(line)
    prompt = RANKING_PROMPT.replace("<<SUMMARY>>", "\n".join(lines))
    return _chat(prompt, model, as_json=False).strip()
