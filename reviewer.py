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
MAX_ASSUMED = 3  # cap on assumed (inferred) skills per job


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

    # Score = 70% requirement coverage (stated + assumed) + 30% experience relevance.
    have = len(verified) + len(assumed)
    total = have + len(result["missing_qualifications"])
    coverage = have / total if total else 0.0
    score = 0.7 * coverage * 100 + 0.3 * exp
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
        lines.append(line)
    prompt = RANKING_PROMPT.replace("<<SUMMARY>>", "\n".join(lines))
    return _chat(prompt, model, as_json=False).strip()
