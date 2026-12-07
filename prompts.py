"""Prompt templates. Placeholders use <<NAME>> so JSON braces need no escaping."""

SYSTEM = (
    "You are a practical, fair resume reviewer. Base your review on the resume and "
    "job description. Treat the job description as the sole source of job requirements "
    "and the resume as the sole source of candidate evidence. Never infer that a job "
    "requires a skill because it appears in the resume, and do not infer candidate skills "
    "from broad or unrelated experience. Never invent employers, job titles, dates, "
    "degrees, certifications, or years of experience."
)

ANALYSIS_PROMPT = """Review the RESUME against the JOB DESCRIPTION.

Field rules:
- "relevant_experience": List jobs/projects in the RESUME that demonstrate experience with the JOB's stated duties or qualifications. Do not include an experience just because it shares a general skill or topic.
- "matched_skills": List only skills/technologies/certifications that the JOB DESCRIPTION explicitly requires or prefers, and that the RESUME explicitly supports. A skill being present in the RESUME is not enough: it must also be a stated qualification for this JOB. Do not include unrelated or merely transferable skills. For example, Python in a data analyst resume is NOT a match for a marketing coordinator job unless the job description asks for Python.
- "missing_qualifications": List only qualifications explicitly required or preferred by the JOB DESCRIPTION that the RESUME does not support. A qualification demonstrated by specific resume evidence may count as supported even if phrased differently. Do not add generic or inferred requirements.
- "recommendations": Concrete, honest ways to improve the RESUME for this JOB. Do not suggest claiming experience the candidate lacks. Do not suggest experience and skills listed in matched_skills or relevant_experience.
- "suggested_keywords": Important terms from the JOB that are not mentioned in the RESUME.
- "experience_relevance": An integer from 0 to 100 measuring how closely the candidate's actual experience aligns with the JOB's duties, not how many skills appear in the resume.

Return ONLY a JSON object with exactly these keys:
{
  "overall_assessment": "2-3 sentences",
  "matched_skills": ["..."],
  "missing_qualifications": ["..."],
  "relevant_experience": ["..."],
  "recommendations": ["..."],
  "suggested_keywords": ["..."],
  "experience_relevance": 0
}

RESUME:
<<RESUME>>

JOB DESCRIPTION:
<<JOB>>
"""

RANKING_PROMPT = """A single resume was evaluated against several jobs. Results, best match first:

<<SUMMARY>>

In 2-4 sentences, explain why the top job is the strongest match and why the others rank lower. Focus only on strengths: the skills and experience the candidate has that fit each job. Do NOT mention any missing, lacking, or unclear skills or qualifications. Mention location only if a location penalty is listed. Refer only to the information above. Do not invent facts."""
