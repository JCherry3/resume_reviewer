import streamlit as st

from reviewer import DEFAULT_MODEL, analyze, explain_ranking, extract_text

FILE_TYPES = ["pdf", "txt", "docx"]


def doc_input(label, key, height):
    """File upload and text box are mutually exclusive: a file disables typing."""
    f = st.file_uploader(
        f"Upload {label} (PDF/TXT/DOCX). Any text already typed below will be lost.",
        type=FILE_TYPES, key=f"{key}_file")
    text_key = f"{key}_text"
    if f:
        st.session_state[text_key] = ""  # discard typed text
        st.caption(f"Typing is disabled while a file is uploaded. "
                   f"To type instead, remove the file (X) - this removes the uploaded {label}.")
    else:
        st.caption(f"Typing here is only possible without an uploaded file. "
                   f"Uploading a file will clear this text.")
    text = st.text_area(
        f"Or type/paste {label}", height=height, key=text_key, disabled=f is not None,
        placeholder=(f"Disabled: a {label} file is uploaded. Remove the file to type."
                     if f else ""))
    return extract_text(f) if f else text


st.title("Resume Reviewer")

st.header("Resume")
resume = doc_input("resume", "resume", 200)

n = st.number_input("Number of jobs to analyze", 1, 5, 2)
jobs = []
for i in range(int(n)):
    st.header(f"Job {i + 1}")
    title = st.text_input("Title", f"Job {i + 1}", key=f"title{i}")
    location = st.text_input("Location (optional, e.g. Buffalo, NY or Remote)", key=f"loc{i}")
    text = doc_input("job description", f"job{i}", 150)
    if location.strip() and text.strip():
        text = f"Location: {location.strip()}\n{text}"
    jobs.append((title, text))

if st.button("Analyze"):
    if not resume.strip() or any(not t.strip() for _, t in jobs):
        st.error("Provide a resume and every job description.")
        st.stop()
    results = []
    bar = st.progress(0.0)
    try:
        for i, (title, text) in enumerate(jobs):
            with st.spinner(f"Analyzing {title}..."):
                results.append((title, analyze(resume, text, DEFAULT_MODEL)))
            bar.progress((i + 1) / len(jobs))
        results.sort(key=lambda x: x[1]["match_score"], reverse=True)
        with st.spinner("Comparing jobs..."):
            why = explain_ranking(results, DEFAULT_MODEL)
    except Exception as e:
        st.error(f"Error: {e}. Is Ollama running and the model downloaded?")
        st.stop()

    st.header("Ranking")
    for rank, (title, r) in enumerate(results, 1):
        st.write(f"{rank}. {title}: {r['match_score']}/100")
    if why:
        st.write(why)
    st.caption("Score = 70% requirement coverage (stated + assumed skills) + 30% LLM-rated "
               "experience relevance, minus up to 10 points for long travel time to the job "
               "(none within 1 hour). Travel time is an LLM estimate. "
               "It is a rough heuristic, not a validated probability of getting the job.")

    for title, r in results:
        st.header(f"{title} ({r['match_score']}/100)")
        st.write(r["overall_assessment"])
        st.write(f"Requirement coverage: {r['skill_coverage']}% | Experience relevance: {r['experience_relevance']}")
        if r["location_penalty"] > 0:
            st.write(f"Estimated travel time: {r['travel_hours']:g} h "
                     f"(-{r['location_penalty']:g} points)")
        for label, key in [("Matching skills (stated in resume)", "matched_skills"),
                           ("Assumed skills (not stated, inferred from experience)", "inferred_skills"),
                           ("Missing or unclear qualifications", "missing_qualifications"),
                           ("Relevant experience", "relevant_experience"),
                           ("Recommendations", "recommendations"),
                           ("Suggested keywords", "suggested_keywords")]:
            st.subheader(label)
            st.write("\n".join(f"- {x}" for x in r[key]) or "None")
