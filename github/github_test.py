# github_test.py

import requests
from config import GITHUB_TOKEN, GITHUB_SEARCH_URL
from filters import is_relevant_repo

# -----------------------------
# Headers (Auth + Versioning)
# -----------------------------
headers = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "User-Agent": "SOC-Advisory-GitHub-Collector"
}

# -----------------------------
# Search Query
# -----------------------------
query = "CVE-2025 exploit"

params = {
    "q": query,
    "sort": "updated",
    "order": "desc",
    "per_page": 10
}

# -----------------------------
# API Call
# -----------------------------
response = requests.get(
    GITHUB_SEARCH_URL,
    headers=headers,
    params=params,
    timeout=10
)

if response.status_code != 200:
    print("❌ GitHub API Error:", response.status_code)
    print(response.text)
    exit(1)

data = response.json()

# -----------------------------
# Process Results
# -----------------------------
print("\n✅ Relevant GitHub Exploit Repositories:\n")

for repo in data.get("items", []):
    if not is_relevant_repo(repo):
        continue

    print("Repository :", repo["full_name"])
    print("Description:", repo.get("description"))
    print("Stars      :", repo["stargazers_count"])
    print("Updated At :", repo["updated_at"])
    print("URL        :", repo["html_url"])
    print("-" * 70)
