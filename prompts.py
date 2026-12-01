"""Prompt templates. Placeholders use <<NAME>> so JSON braces need no escaping."""

SYSTEM = (
    "You are a practical, fair resume reviewer. Base your review on the resume and "
    "job description. You may assume only a few basic, universal skills that "
    "virtually anyone with the experience shown would have (labeled as "
    "assumptions), but never invent employers, job titles, dates, degrees, "
    "certifications, years of experience, or metrics."
)

ANALYSIS_PROMPT = """Review the RESUME against the JOB DESCRIPTION.

Field rules:
- "relevant_experience": Short descriptions of jobs/projects in the RESUME that are relevant to the JOB followed by a list of skills/technologies used on these jobs/projects.
- "matched_skills": Skills/technologies the JOB asks for that the candidate likely has based on the RESUME and skills/technologies liberally inferred that the candidates has based on relevant_experience.
- "missing_qualifications": Skills/technologies the JOB asks for that are not mentioned nor implied in matched_skills or relevant_experience.
- "recommendations": concrete, honest ways to improve the RESUME for this JOB (for example, stating inferred skills explicitly if the candidate really has them). Do not suggest claiming experience the candidate lacks. Do not suggest experience and skills listed in matched_skills or relevant_experience.
- "suggested_keywords": Important terms from the JOB that are not referenced in the RESUME.
- "experience_relevance": integer 0-100, how likely the candidate is to be a good fit at the JOB based upon relevevant_experience (positive impact), matched_skills (positive impact), and missing_qualifications (negative impact).

Return ONLY a JSON object with exactly these keys:
{
  "overall_assessment": "2-3 sentences",
  "matched_skills": ["..."],
  "inferred_skills": ["..."],
  "missing_qualifications": ["..."],
  "relevant_experience": ["..."],
  "recommendations": ["..."],
  "suggested_keywords": ["..."],
  "experience_relevance": ["..."],
}

RESUME:
<<RESUME>>

JOB DESCRIPTION:
<<JOB>>
"""

RANKING_PROMPT = """A single resume was evaluated against several jobs. Results, best match first:

<<SUMMARY>>

In 2-4 sentences, explain why the top job is the strongest match and why the others rank lower. Focus only on strengths: the skills and experience the candidate has that fit each job. Do NOT mention any missing, lacking, or unclear skills or qualifications. Mention location only if a location penalty is listed. Refer only to the information above. Do not invent facts."""
