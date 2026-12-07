# AI Resume Reviewer (CSE 368)

Local-LLM Job Fit Analyzer

## Setup Instructions
1. Open a new terminal at the folder containing this file
2. Install Ollama from https://ollama.com
4. run: `ollama pull phi3.5:3.8b-mini-instruct-q4_0`
4. run: `pip install -r requirements.txt`
5. run: `streamlit run app.py`
6. Try out the resume analyzer

## Other Files
- `app.py` Streamlit UI | `reviewer.py` LLM calls, scoring, file parsing | `prompts.py` prompt templates
- `samples/` synthetic resumes and job descriptions

## The Match Score
The LLM extracts requirements as JSON: skills stated in the resume, missing qualifications, an experience
relevance rating (0-100), and, for on-site jobs, an estimated one-way travel time from the candidate's location.
Python then computes:
`score = 0.7 * coverage + 0.3 * experience_relevance`, where
coverage = stated / (stated + missing).
This is a rough heuristic from a small model, not a validated probability of getting a job or a hiring recommendation.

## Job Comparisons
Each job is analyzed separately against the resume, jobs are ranked by score, and one extra LLM call explains why the top job is the strongest match (strengths only; missing skills are not mentioned in the summary).
After each analysis run, the app unloads the model from memory to free RAM. The Ollama server remains running.

## Non-Trivial Input behavior
For the resume and each job description, uploading a file clears and disables the text box; remove the file to type again.
