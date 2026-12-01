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
- "relevant_experience": List of jobs/projects in the RESUME that are likely relevant to the JOB.
- "matched_skills": Be very liberal. Skills/technologies that the JOB asks for and fit any of the following: (1) skill/technology is mentioned in resume (2) skill/technology would be used for a job/project in relevant_experience (3) skill/technology would be determned from listed education
- "missing_qualifications": Be very conservative. Skills/technologies the JOB asks for that are not mentioned nor implied in matched_skills or relevant_experience.
- "recommendations": Concrete, honest ways to improve the RESUME for this JOB (for example, stating inferred skills explicitly if the candidate really has them). Do not suggest claiming experience the candidate lacks. Do not suggest experience and skills listed in matched_skills or relevant_experience.
- "suggested_keywords": Important terms from the JOB that are not mentioned in the RESUME.
- "experience_relevance": integer 0-100, total number of items listed in relevant_experience and matched_skills divided by the total number of items listed in relevant_experience, matched_skills, and missing_qualifications. Normalize to an int out of 100.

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
