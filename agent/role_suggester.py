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
        match = re.search(r'\[.*\]', response_text, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            raise Exception("Failed to parse JSON.")


def suggest_roles(profile):

    prompt = f"""
You are an expert career advisor AI.

Based on the candidate profile below, suggest the TOP 3 most suitable job roles.

Return ONLY valid JSON.
Do not add explanations.
Do not wrap in markdown.

Format:

[
  {{
    "role": "",
    "confidence": 0,
    "reason": ""
  }}
]

Candidate Profile:
{profile}
"""

    response = llm.invoke(prompt)
    return parse_json(response.content)