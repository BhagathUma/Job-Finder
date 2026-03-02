from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv
import json
import re
import json
load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)



def parse_json(response_text):

    # Remove markdown if present
    response_text = re.sub(r"```json|```", "", response_text).strip()

    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        # Try extracting JSON substring
        match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            raise Exception("Failed to parse JSON from LLM response.")


def extract_profile(resume_text):

    prompt = f"""
You are an AI resume parser.

Extract structured information from the resume below.

Return ONLY valid JSON. 
Do not add explanations.
Do not wrap in markdown.
Do not add extra text.

Required JSON structure:

{{
  "name": "",
  "skills": [],
  "experience": [
    {{
      "role": "",
      "company": "",
      "duration": ""
    }}
  ],
  "projects": [
    {{
      "title": "",
      "description": "",
      "tech_stack": []
    }}
  ],
  "education": [
    {{
      "degree": "",
      "field": "",
      "institution": ""
    }}
  ]
}}

Resume:
{resume_text}
"""

    response = llm.invoke(prompt)

    return parse_json(response.content)