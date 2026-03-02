import streamlit as st

from utils.resume_parser import extract_text_from_pdf
from agent.profile_extractor import extract_profile
from agent.role_suggester import suggest_roles
from agent.job_search import search_jobs
from agent.job_scorer import score_all_jobs, rank_jobs
from agent.resume_evaluator import evaluate_resume_for_role

# ---------------------------------------------------
# Page Config
# ---------------------------------------------------
st.set_page_config(page_title="Agentic AI Career Assistant", layout="wide")

st.title(" Agentic AI Career Assistant")
st.markdown("Upload your resume and choose your career path.")
st.divider()


# ---------------------------------------------------
# Utility Functions
# ---------------------------------------------------
def get_score_color(score):
    if score >= 85:
        return "green"
    elif score >= 70:
        return "orange"
    else:
        return "red"


# ---------------------------------------------------
# Create Two Columns
# ---------------------------------------------------
col1, col2 = st.columns(2)

# ===================================================
#  PATH 1 — Smart Job Search
# ===================================================
with col1:
    st.header(" Smart Job Search")

    uploaded_file_1 = st.file_uploader(
        "Upload Resume (PDF)",
        type="pdf",
        key="job_search_upload"
    )

    if uploaded_file_1:
        if st.button("Find Best Jobs"):
            with st.spinner("Analyzing resume and searching jobs..."):

                resume_text = extract_text_from_pdf(uploaded_file_1)
                profile = extract_profile(resume_text)

                # Role suggestion
                roles = suggest_roles(profile)

                st.subheader("Suggested Roles")
                for role in roles:
                    st.markdown(f"- **{role['role']}** ({role['confidence']}%)")

                selected_role = roles[0]["role"]

                # Job search
                jobs = search_jobs(selected_role)
                scored = score_all_jobs(profile, jobs)
                ranked = rank_jobs(scored)

            st.subheader("Top Job Matches")

            for job in ranked:

                score = job["fit_score"]
                score_color = get_score_color(score)

                with st.container():
                    st.markdown(f"""
                    ### {job['title']}
                    **Company:** {job['company']}  
                    **Fit Score:** :{score_color}[{score}%]
                    """)

                    with st.expander("View Match Details"):
                        st.markdown("**Matched Skills**")
                        if job["matched_skills"]:
                            st.write(", ".join(job["matched_skills"]))
                        else:
                            st.write("No direct matches found")

                        st.markdown("**Missing Skills**")
                        if job["missing_skills"]:
                            st.write(", ".join(job["missing_skills"]))
                        else:
                            st.write("No major gaps identified")

                        st.markdown("**Reasoning**")
                        st.write(job["reason"])

                        st.markdown(f"[Apply Here]({job['url']})")

                    st.divider()


# ===================================================
# 🟢 PATH 2 — Resume Fitness Check
# ===================================================
with col2:
    st.header("Resume Fitness Check")

    uploaded_file_2 = st.file_uploader(
        "Upload Resume (PDF)",
        type="pdf",
        key="resume_eval_upload"
    )

    preferred_role = st.text_input(
        "Enter Preferred Role",
        key="preferred_role_input"
    )

    if uploaded_file_2 and preferred_role:
        if st.button("Evaluate Resume"):
            with st.spinner("Evaluating resume fitness..."):

                resume_text = extract_text_from_pdf(uploaded_file_2)
                profile = extract_profile(resume_text)

                result = evaluate_resume_for_role(profile, preferred_role)

            score = result["readiness_score"]
            score_color = get_score_color(score)

            st.markdown("## Resume Readiness Overview")
            st.markdown(f"## :{score_color}[{score}%]")
            st.progress(score / 100)

            st.divider()

            # Sections
            with st.expander("Strengths", expanded=True):
                for item in result["strengths"]:
                    st.markdown(f"- {item}")

            with st.expander("Missing Skills"):
                for item in result["missing_skills"]:
                    st.markdown(f"- {item}")

            with st.expander("Project Gaps"):
                for item in result["project_gaps"]:
                    st.markdown(f"- {item}")

            with st.expander("Improvement Suggestions"):
                for item in result["improvement_suggestions"]:
                    st.markdown(f"- {item}")

            with st.expander("Recommended Projects"):
                for item in result["recommended_projects"]:
                    st.markdown(f"- {item}")

            with st.expander("Learning Roadmap"):
                for item in result["learning_roadmap"]:
                    st.markdown(f"- {item}")