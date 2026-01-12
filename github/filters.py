# filters.py

KEYWORDS = [
    "cve",
    "exploit",
    "poc",
    "rce",
    "remote code execution",
    "privilege escalation",
    "malware"
]

def is_relevant_repo(repo: dict) -> bool:
    """
    Check if a GitHub repo is security / exploit related
    """
    text = f"{repo.get('name', '')} {repo.get('description', '')}".lower()

    return any(keyword in text for keyword in KEYWORDS)
