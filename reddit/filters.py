"""
Filtering logic for cybersecurity-related posts
"""

# Keywords to filter cybersecurity-related content
CYBER_KEYWORDS = [
    "cve",
    "exploit",
    "ransomware",
    "malware",
    "apt",
    "breach",
    "zero-day",
    "phishing",
    "ddos",
    "botnet",
    "leak"
]

# Negative keywords to exclude non-relevant posts
NEGATIVE_KEYWORDS = {
    "how to", "guide", "tutorial",
    "webinar", "conference",
    "career", "jobs", "training",
    "marketing", "announcement",
    "press release", "product launch"
}


def contains_cyber_keywords(text):
    """
    Check if text contains any of the cybersecurity keywords
    
    Args:
        text (str): Text to search in
        
    Returns:
        bool: True if any keyword is found
    """
    if not text:
        return False
    
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in CYBER_KEYWORDS)


def contains_negative_keywords(text):
    """
    Check if text contains any negative keywords
    
    Args:
        text (str): Text to search in
        
    Returns:
        bool: True if any negative keyword is found
    """
    if not text:
        return False
    
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in NEGATIVE_KEYWORDS)


def should_include_post(post_data):
    """
    Determine if a post should be included based on filtering criteria
    
    Args:
        post_data (dict): Reddit post data
        
    Returns:
        bool: True if post should be included
    """
    # Skip NSFW posts
    if post_data.get('over_18', False):
        return False
    
    # Skip deleted/removed posts
    if post_data.get('removed_by_category') or post_data.get('author') == '[deleted]':
        return False
    
    # Check if title or selftext contains cybersecurity keywords
    title = post_data.get('title', '')
    selftext = post_data.get('selftext', '')
    
    # Exclude posts with negative keywords
    if contains_negative_keywords(title) or contains_negative_keywords(selftext):
        return False
    
    return contains_cyber_keywords(title) or contains_cyber_keywords(selftext)


def extract_post_fields(post_data):
    """
    Extract required fields from Reddit post data
    
    Args:
        post_data (dict): Raw post data from Reddit API
        
    Returns:
        dict: Extracted and formatted post data
    """
    selftext = post_data.get('selftext', '')
    
    return {
        'id': post_data.get('id'),
        'title': post_data.get('title'),
        'subreddit': post_data.get('subreddit'),
        'author': post_data.get('author'),
        'score': post_data.get('score'),
        'num_comments': post_data.get('num_comments'),
        'created_utc': post_data.get('created_utc'),
        'url': post_data.get('url'),
        'selftext': selftext[:500] if selftext else '',
        'permalink': f"https://reddit.com{post_data.get('permalink')}"
    }
