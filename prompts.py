"""Prompt templates. Placeholders use <<NAME>> so JSON braces need no escaping."""

SYSTEM = (
    "You are a practical, fair resume reviewer. Base your review on the resume and "
    "job description. You may assume any skills/technologies that "
    "someone with the experience shown would have, but never invent employers, job titles, dates, degrees, "
    "certifications, or years of experience."
)

ANALYSIS_PROMPT = """Review the RESUME against the JOB DESCRIPTION.

Field rules:
- "relevant_experience": List of jobs/projects in the RESUME that are relevant to the JOB.
- "matched_skills": All skills, technologies, and certifications the candidate has or likely has that are relevant to the JOB. They must be required by the JOB.
- "missing_qualifications": Skills/technologies/certifications the JOB asks for that are NOT mentioned nor implied in matched_skills or relevant_experience. Only list things the JOB description specifically asks for.
- "recommendations": Concrete, honest ways to improve the RESUME for this JOB. Do not suggest claiming experience the candidate lacks. Do not suggest experience and skills listed in matched_skills or relevant_experience.
- "suggested_keywords": Important terms from the JOB that are not mentioned in the RESUME.
- "experience_relevance": Strictly an Integer between 0 and 100, relevance of the relevant_experience to the JOB. Any answer that is not an integer will not be accepted.

Return ONLY a JSON object with exactly these keys:
{
  "overall_assessment": "2-3 sentences",
  "matched_skills": ["..."],
  "missing_qualifications": ["..."],
  "relevant_experience": ["..."],
  "recommendations": ["..."],
  "suggested_keywords": ["..."],
  "experience_relevance": 0,
}

RESUME:
<<RESUME>>

JOB DESCRIPTION:
<<JOB>>
"""

RANKING_PROMPT = """A single resume was evaluated against several jobs. Results, best match first:

<<SUMMARY>>

In 2-4 sentences, explain why the top job is the strongest match and why the others rank lower. Focus only on strengths: the skills and experience the candidate has that fit each job. Do NOT mention any missing, lacking, or unclear skills or qualifications. Mention location only if a location penalty is listed. Refer only to the information above. Do not invent facts."""
