# AI Resume Reviewer (CSE 368)

Local-LLM Job Fit Analyzer

## Setup Instructions
1. Open a new terminal at the folder containing this file
2. Install Ollama from https://ollama.com
4. run: `ollama pull llama3.2`
4. run: `pip install -r requirements.txt`
5. run: `streamlit run app.py`
6. Try out the resume analyzer

## Other Files
- `app.py` Streamlit UI | `reviewer.py` LLM calls, scoring, file parsing | `prompts.py` prompt templates
- `samples/` synthetic resumes and job descriptions

## The Mtach Score
The LLM extracts requirements as JSON: skills stated in the resume, skills reasonably *assumed* from the
experience shown (e.g. Git for someone with Python projects), missing qualifications, an experience
relevance rating (0-100), and, for on-site jobs, an estimated one-way travel time from the candidate's location.
Python then computes:
`score = 0.7 * coverage + 0.3 * experience_relevance - location_penalty`, where
coverage = (stated + assumed) / (stated + assumed + missing).
Location penalty: 0 points up to 1 hour of travel, rising linearly to a maximum of 10 points at 4 hours or more.
Remote jobs and jobs without a stated location are never penalized.
Assumed skills are strictly limited: they must be listed in the job description, be basic/universal for the experience shown (e.g. Git), and number at most 3 per job; anything else stays under missing qualifications.
Skills the model claims are "matched" but that do not appear verbatim in the resume are moved into the assumed list
(a basic hallucination guard). Travel time is an LLM estimate and may be inaccurate.
This is a rough heuristic from a small model, not a validated probability of getting a job or a hiring recommendation.

## Job Comparisons
Each job is analyzed separately against the resume, jobs are ranked by score, and one extra LLM call explains why the top job is the strongest match (strengths only; missing skills are not mentioned in the summary).

## Non-Trivial Input behavior
For the resume and each job description, uploading a file clears and disables the text box; remove the file to type again.
Each job also has an optional location field (job descriptions that mention a location or remote work are used too).
