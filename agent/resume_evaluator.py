from langchain_groq import ChatGroq
from dotenv import load_dotenv
import json
import re

load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)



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


def evaluate_resume_for_role(profile, role):

    profile_summary = f"""
Skills: {profile.get('skills', [])}
Experience Roles: {[e.get('role') for e in profile.get('experience', [])]}
Projects: {[p.get('title') for p in profile.get('projects', [])]}
Education: {[e.get('degree') for e in profile.get('education', [])]}
"""

    prompt = f"""
You are an expert technical recruiter and career advisor.

Evaluate how ready this candidate is for the role: {role}

Return ONLY valid JSON.
Do not add explanations.
Do not wrap in markdown.

Format:

{{
  "readiness_score": 0,
  "strengths": [],
  "missing_skills": [],
  "project_gaps": [],
  "improvement_suggestions": [],
  "recommended_projects": [],
  "learning_roadmap": []
}}

Scoring Rules:
90-100: Fully job-ready
75-89: Strong but minor gaps
60-74: Moderate readiness
Below 60: Needs significant improvement

Candidate Profile:
{profile_summary}
"""

    response = llm.invoke(prompt)
    return parse_json(response.content)