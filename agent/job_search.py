import requests

API_URL = "https://www.arbeitnow.com/api/job-board-api"

def fetch_jobs():
    response = requests.get(API_URL)
    if response.status_code == 200:
        return response.json()["data"]
    else:
        raise Exception("Failed to fetch jobs")
    

def search_jobs(role, top_k=5):

    role_keywords = role.lower().split()

    jobs = fetch_jobs()
    filtered_jobs = []

    for job in jobs:
        job_text = (job["title"] + " " + job["description"]).lower()

        score = sum(1 for word in role_keywords if word in job_text)

        if score > 0:
            filtered_jobs.append({
                "title": job["title"],
                "company": job["company_name"],
                "location": job["location"],
                "description": job["description"],
                "url": job["url"],
                "match_score": score
            })

    # sort by keyword match score
    filtered_jobs.sort(key=lambda x: x["match_score"], reverse=True)

    return filtered_jobs[:top_k]