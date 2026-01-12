# Reddit Cybersecurity Feed Fetcher

A Python script that monitors multiple cybersecurity-related subreddits and extracts relevant posts using Reddit's Public API.

## Features

- ✅ OAuth2 authentication with Reddit API
- ✅ Monitors 7 cybersecurity subreddits
- ✅ Filters posts by security-related keywords
- ✅ Fetches both hot and new posts
- ✅ Handles rate limiting and errors gracefully
- ✅ Exports to JSON file
- ✅ Structured logging

## Setup

### 1. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 2. Choose Your API Mode

#### Option A: **Public Mode** (No Credentials Required) ⚡ RECOMMENDED FOR BEGINNERS

Just run the script! It uses Reddit's public JSON endpoints.

```powershell
python reddit_test.py
```

**Pros:**
- ✅ No registration needed
- ✅ Works immediately
- ✅ Access to all public posts

**Cons:**
- ⚠️ Lower rate limits (~60 requests/minute)
- ⚠️ May be throttled more aggressively

#### Option B: OAuth Mode (With Credentials)

For higher rate limits and better reliability:

1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" or "Create Another App"
3. Fill in:
   - **Name**: CyberSecurityFeedFetcher
   - **App type**: Select "script"
   - **Description**: Fetches cybersecurity posts
   - **Redirect URI**: http://localhost:8080
4. Click "Create app"
5. Note down your **Client ID** (under app name) and **Client Secret**

**Set Environment Variables:**

**Windows PowerShell:**
```powershell
$env:REDDIT_CLIENT_ID="your_client_id_here"
$env:REDDIT_CLIENT_SECRET="your_client_secret_here"
$env:REDDIT_USER_AGENT="python:cybersecurity-feed:v1.0 (by /u/yourusername)"
```

**Linux/Mac:**
```bash
export REDDIT_CLIENT_ID="your_client_id_here"
export REDDIT_CLIENT_SECRET="your_client_secret_here"
export REDDIT_USER_AGENT="python:cybersecurity-feed:v1.0 (by /u/yourusername)"
```

The script automatically detects which mode to use based on whether credentials are set.

## Usage

```powershell
python reddit_test.py
```

The script will:
1. Authenticate with Reddit API
2. Fetch posts from configured subreddits
3. Filter for cybersecurity-related content
4. Save results to `reddit_cyber_feeds.json`
5. Display top 20 posts in the console

## Configuration

Edit [config.py](config.py) to customize:
- Subreddits to monitor
- Maximum posts per subreddit
- Request timeout settings

Edit [filters.py](filters.py) to customize:
- Cybersecurity keywords
- Filtering criteria

## Monitored Subreddits

- r/cybersecurity
- r/netsec
- r/hacking
- r/threatintel
- r/blueteamsec
- r/redteamsec
- r/malware

## Filtering Keywords

Posts are included if title or content contains:
- CVE, exploit, ransomware, malware, APT, breach
- zero-day, phishing, DDoS, botnet, leak

## Output Format

JSON file includes:
```json
{
  "fetch_timestamp": "2026-01-06T12:00:00",
  "total_posts": 150,
  "posts": [
    {
      "id": "abc123",
      "title": "New CVE discovered in...",
      "subreddit": "cybersecurity",
      "author": "username",
      "score": 250,
      "num_comments": 45,
      "created_utc": 1704537600,
      "url": "https://...",
      "selftext": "Post content...",
      "permalink": "https://reddit.com/r/..."
    }
  ]
}
```

## Error Handling

- **Rate Limiting**: Automatically waits 60 seconds when rate limited
- **Authentication Errors**: Clear error messages for missing credentials
- **Subreddit Failures**: Continues processing other subreddits if one fails
- **Network Errors**: Logs errors and continues execution

## Troubleshooting

**"Reddit API credentials not found"**
- If you want to use OAuth mode, set the environment variables
- If you want to use public mode (no credentials), just ignore this - the script will auto-switch to public mode

**Using Public Mode vs OAuth Mode**
- Script automatically uses **public mode** if no credentials are found
- Public mode: Good for testing, may hit rate limits with heavy use
- OAuth mode: Better rate limits, more stable for production use

**Rate limiting (429 errors)**
- Script automatically handles this with 60-second wait
- In public mode, you may see this more frequently
- Consider using OAuth mode for higher limits

**No posts found**
- Check if keywords in filters.py match your interest
- Verify subreddits are active and accessible
- Some private subreddits require OAuth authentication
