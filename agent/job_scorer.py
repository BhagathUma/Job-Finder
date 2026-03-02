from langchain_groq import ChatGroq
from dotenv import load_dotenv
import json
import re

load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)
def score_all_jobs(profile, jobs):

    scored_jobs = []

    for job in jobs:
        score_data = score_job(profile, job)

        job_with_score = job.copy()
        job_with_score.update(score_data)

        scored_jobs.append(job_with_score)

    return scored_jobs

def rank_jobs(scored_jobs):
    return sorted(scored_jobs, key=lambda x: x["fit_score"], reverse=True)

def parse_json(response_text):
    response_text = re.sub(r"```json|```", "", response_text).strip()

    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            raise Exception("Failed to parse JSON.")

def score_job(profile, job):

    profile_summary = f"""
Skills: {profile.get('skills', [])}
Experience Roles: {[e.get('role') for e in profile.get('experience', [])]}
Projects: {[p.get('title') for p in profile.get('projects', [])]}
"""

    prompt = f"""
You are an expert technical recruiter.

Compare the candidate profile with the job description.

Return ONLY valid JSON.
Do not add explanations.
Do not wrap in markdown.

Format:

{{
  "fit_score": 0,
  "matched_skills": [],
  "missing_skills": [],
  "reason": ""
}}

Scoring rules:
- 90-100: Excellent match
- 75-89: Strong match
- 60-74: Moderate match
- Below 60: Weak match

Candidate Profile:
{profile_summary}

Job Description:
{job['description']}
"""

    response = llm.invoke(prompt)
    return parse_json(response.content)


def categorize_jobs(ranked_jobs):

    top_recommended = ranked_jobs[:3]
    honorable = ranked_jobs[3:5]

    return {
        "recommended": top_recommended,
        "honorable": honorable
    }

def add_fit_label(job):

    score = job["fit_score"]

    if score >= 85:
        job["fit_label"] = "Excellent Fit"
    elif score >= 75:
        job["fit_label"] = "Strong Fit"
    elif score >= 60:
        job["fit_label"] = "Moderate Fit"
    else:
        job["fit_label"] = "Weak Fit"

    return job

def rank_and_categorize(scored_jobs):

    # Sort descending
    ranked = sorted(scored_jobs, key=lambda x: x["fit_score"], reverse=True)

    # Add fit labels
    ranked = [add_fit_label(job) for job in ranked]

    recommended = ranked[:3]
    honorable = ranked[3:5]

    return {
        "recommended": recommended,
        "honorable": honorable
    }