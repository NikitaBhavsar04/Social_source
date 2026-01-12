"""
Reddit Cybersecurity Feed Fetcher

This script fetches cybersecurity, hacking, and threat-intelligence related posts
from Reddit using the Reddit Public API with OAuth2 authentication.
"""

import os
import sys
import json
import time
import logging
from datetime import datetime
import requests
from requests.auth import HTTPBasicAuth

# Import local modules
import config
import filters


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RedditAPIError(Exception):
    """Custom exception for Reddit API errors"""
    pass


def get_access_token():
    """
    Authenticate with Reddit API using OAuth2 application-only flow
    (Only used when API_MODE is 'oauth')
    
    Returns:
        str: Access token for API requests, or None for public mode
        
    Raises:
        RedditAPIError: If authentication fails in oauth mode
    """
    if config.API_MODE == 'public':
        logger.info("Using public JSON API (no authentication required)")
        return None
    
    logger.info("Authenticating with Reddit API (OAuth mode)...")
    
    # Validate credentials
    if not config.REDDIT_CLIENT_ID or not config.REDDIT_CLIENT_SECRET:
        raise RedditAPIError(
            "Reddit API credentials not found. Please set REDDIT_CLIENT_ID and "
            "REDDIT_CLIENT_SECRET environment variables, or use public mode."
        )
    
    auth = HTTPBasicAuth(config.REDDIT_CLIENT_ID, config.REDDIT_CLIENT_SECRET)
    headers = {'User-Agent': config.REDDIT_USER_AGENT}
    data = {'grant_type': 'client_credentials'}
    
    try:
        response = requests.post(
            config.REDDIT_AUTH_URL,
            auth=auth,
            data=data,
            headers=headers,
            timeout=config.REQUEST_TIMEOUT
        )
        response.raise_for_status()
        
        token_data = response.json()
        access_token = token_data.get('access_token')
        
        if not access_token:
            raise RedditAPIError("No access token in response")
        
        logger.info("Successfully authenticated with Reddit API")
        return access_token
        
    except requests.exceptions.RequestException as e:
        raise RedditAPIError(f"Authentication failed: {str(e)}")


def fetch_subreddit_posts(subreddit, access_token, sort='hot'):
    """
    Fetch posts from a specific subreddit
    
    Args:
        subreddit (str): Name of the subreddit
        access_token (str): OAuth2 access token (None for public mode)
        sort (str): Sort method ('hot', 'new', 'top')
        
    Returns:
        list: List of post data dictionaries
    """
    logger.info(f"Fetching posts from r/{subreddit} ({sort})...")
    
    # Public JSON API (no authentication)
    if config.API_MODE == 'public':
        headers = {'User-Agent': config.REDDIT_USER_AGENT}
        url = f"https://www.reddit.com/r/{subreddit}/{sort}.json"
    # OAuth API (with authentication)
    else:
        headers = {
            'Authorization': f'Bearer {access_token}',
            'User-Agent': config.REDDIT_USER_AGENT
        }
        url = f"{config.REDDIT_API_BASE}/r/{subreddit}/{sort}"
    
    params = {'limit': config.MAX_POSTS_PER_SUBREDDIT}
    
    try:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=config.REQUEST_TIMEOUT
        )
        
        # Handle rate limiting
        if response.status_code == 429:
            logger.warning(f"Rate limited on r/{subreddit}. Waiting 60 seconds...")
            time.sleep(60)
            return fetch_subreddit_posts(subreddit, access_token, sort)
        
        response.raise_for_status()
        data = response.json()
        
        posts = []
        if 'data' in data and 'children' in data['data']:
            posts = [child['data'] for child in data['data']['children']]
            logger.info(f"Fetched {len(posts)} posts from r/{subreddit}")
        
        return posts
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching r/{subreddit}: {str(e)}")
        return []


def filter_cyber_posts(posts):
    """
    Filter posts to include only cybersecurity-related content
    
    Args:
        posts (list): List of raw post data
        
    Returns:
        list: Filtered and formatted posts
    """
    filtered_posts = []
    
    for post in posts:
        if filters.should_include_post(post):
            extracted = filters.extract_post_fields(post)
            filtered_posts.append(extracted)
    
    return filtered_posts


def fetch_all_subreddits(access_token):
    """
    Fetch posts from all configured subreddits
    
    Args:
        access_token (str): OAuth2 access token
        
    Returns:
        list: Combined list of filtered posts from all subreddits
    """
    all_posts = []
    
    for subreddit in config.SUBREDDITS:
        try:
            # Fetch hot posts
            hot_posts = fetch_subreddit_posts(subreddit, access_token, 'hot')
            filtered_hot = filter_cyber_posts(hot_posts)
            
            # Fetch new posts
            time.sleep(2)  # Be respectful with API calls
            new_posts = fetch_subreddit_posts(subreddit, access_token, 'new')
            filtered_new = filter_cyber_posts(new_posts)
            
            # Combine and deduplicate by post ID
            combined = {post['id']: post for post in (filtered_hot + filtered_new)}
            all_posts.extend(combined.values())
            
            logger.info(f"Found {len(combined)} relevant posts from r/{subreddit}")
            
        except Exception as e:
            logger.error(f"Failed to process r/{subreddit}: {str(e)}")
            continue
        
        time.sleep(1)  # Rate limit protection
    
    return all_posts


def save_to_json(posts, filename='reddit_cyber_feeds.json'):
    """
    Save posts to JSON file
    
    Args:
        posts (list): List of posts to save
        filename (str): Output filename
    """
    output_data = {
        'fetch_timestamp': datetime.utcnow().isoformat(),
        'total_posts': len(posts),
        'posts': posts
    }
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved {len(posts)} posts to {filename}")
    except Exception as e:
        logger.error(f"Failed to save to file: {str(e)}")


def main():
    """
    Main execution function
    """
    try:
        logger.info("Starting Reddit Cybersecurity Feed Fetcher")
        logger.info(f"API Mode: {config.API_MODE.upper()}")
        logger.info(f"Monitoring {len(config.SUBREDDITS)} subreddits")
        
        # Step 1: Authenticate (or skip for public mode)
        access_token = get_access_token()
        
        # Step 2: Fetch posts from all subreddits
        posts = fetch_all_subreddits(access_token)
        
        # Step 3: Sort by score (descending)
        posts.sort(key=lambda x: x['score'], reverse=True)
        
        logger.info(f"Total relevant posts found: {len(posts)}")
        
        # Step 4: Save to JSON file
        save_to_json(posts)
        
        # Step 5: Print to console in readable format
        print("\n" + "="*80)
        print("REDDIT CYBERSECURITY FEED")
        print(f"Fetched at: {datetime.utcnow().isoformat()}")
        print(f"Total posts: {len(posts)}")
        print("="*80 + "\n")
        
        # Print summary
        for i, post in enumerate(posts[:20], 1):  # Show top 20
            print(f"{i}. [{post['subreddit']}] {post['title']}")
            print(f"   Score: {post['score']} | Comments: {post['num_comments']} | Author: {post['author']}")
            print(f"   {post['permalink']}")
            if post['selftext']:
                preview = post['selftext'][:100].replace('\n', ' ')
                print(f"   {preview}...")
            print()
        
        if len(posts) > 20:
            print(f"... and {len(posts) - 20} more posts (see JSON file for full list)\n")
        
        logger.info("Fetch completed successfully")
        return 0
        
    except RedditAPIError as e:
        logger.error(f"Reddit API Error: {str(e)}")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        return 2


if __name__ == "__main__":
    sys.exit(main())
