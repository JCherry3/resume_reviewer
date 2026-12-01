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
- "matched_skills": Skills/technologies the JOB asks for that the RESUME mentions. Try rephrasing said skills/technologies as well as the wording of the resume to find matches. No duplicates.
- "inferred_skills": Skills/technologies the JOB asks for that you infer the candidate has based on the RESUME. No duplicates.
- "missing_qualifications": Skills/technologies the JOB asks for that are not mentioned in matched_skills or inferred_skills. No duplicates.
- "relevant_experience": Short descriptions of jobs/projects in the RESUME that are relevant to the JOB.
- "recommendations": concrete, honest ways to improve the RESUME for this JOB (for example, stating inferred skills explicitly if the candidate really has them). Do not suggest claiming experience the candidate lacks. Do not suggest experience and skills listed in matched_skills, inferred_skills, or relevant_experience.
- "suggested_keywords": Important terms from the JOB that are not referenced in the RESUME.
- "experience_relevance": integer 0-100, how relevant the items in matched_skills, inferred_skills, and relevant_experience are to the JOB. Reduce the number for important skills/technologies in missing_qualifications.
- "location_status": one of "remote", "onsite", "unclear", "not_provided".
    * "not_provided": the job description gives no location or work arrangement.
    * "remote": the job is fully remote.
    * "onsite": the job is on-site or hybrid at a stated location AND the candidate's location is stated in the resume.
    * "unclear": a job location is given but the candidate's location is not stated.
- "travel_hours": only when location_status is "onsite": your best estimate of the one-way driving/commuting time in hours between the candidate's location and the job location (0 if the same city or area). Otherwise null.
- "location_note": one short sentence about location fit (empty string if not_provided).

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
  "location_status": ["..."],
  "travel_hours": ["..."],
  "location_note": ["..."]
}

RESUME:
<<RESUME>>

JOB DESCRIPTION:
<<JOB>>
"""

RANKING_PROMPT = """A single resume was evaluated against several jobs. Results, best match first:

<<SUMMARY>>

In 2-4 sentences, explain why the top job is the strongest match and why the others rank lower. Focus only on strengths: the skills and experience the candidate has that fit each job. Do NOT mention any missing, lacking, or unclear skills or qualifications. Mention location only if a location penalty is listed. Refer only to the information above. Do not invent facts."""
