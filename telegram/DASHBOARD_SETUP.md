# Telegram Feed Scraper Setup - For Dashboard Integration

## 🎯 Purpose

Fetch cybersecurity threat intelligence feeds from public Telegram channels and structure them for dashboard display.

## ⚠️ Important: Use Telethon (Not Bot API)

**Why Telethon?**
- ✅ Can read from ANY public channel (don't need to own them)
- ✅ Can fetch historical messages
- ✅ Full access to channel content
- ❌ Bot API can only read from channels where bot is admin

## 🔧 Setup Instructions

### 1. Get Telegram API Credentials

You need API credentials from Telegram:

1. Go to **https://my.telegram.org/auth**
2. **Log in** with your phone number
3. Click **"API development tools"**
4. **Create a new application**:
   - App title: "Cyber Feed Scraper"
   - Short name: "cyberfeed"
   - Platform: Other
5. **Copy** your `API_ID` and `API_HASH`

### 2. Configure Credentials

Open [telegram/config.py](config.py) and update:

```python
# Telethon API Configuration
API_ID = 12345678  # Your API ID (number)
API_HASH = "abc123def456..."  # Your API Hash (string)
PHONE_NUMBER = "+1234567890"  # Your phone number with country code
```

### 3. Install Dependencies

```bash
pip install -r telegram/requirements.txt
```

This installs:
- `telethon` - For reading public channels
- `python-telegram-bot` - For bot features (optional)

### 4. Run the Feed Scraper

```bash
python telegram/telegram_feed_scraper.py
```

**First time:** You'll receive a code on your Telegram app - enter it in the terminal.

## 📊 Output Format (Dashboard-Ready)

The scraper generates JSON with these exact fields:

```json
[
  {
    "id": "b261d8775dbdc3882dc656153f44f41a708ac6f8",
    "title": "Evasive Panda APT poisons DNS requests to deliver MgBot",
    "source": "DarkWiki",
    "channel_username": "Darkwiki",
    "channel_id": -1001132872924,
    "message_id": 12345,
    "article_url": "https://securelist.com/evasive-panda-apt/118576/",
    "published": "Wed, 24 Dec 2025 07:00:01 +0000",
    "published_dt": "2025-12-24T07:00:01+00:00",
    "fetched_at": "2026-01-07T15:30:00.123456Z",
    "summary": "Kaspersky GReAT experts analyze the Evasive Panda APT's infection chain...",
    "article_text": "Full message text here...",
    "nested_links": [
      {
        "url": "https://example.com/related-article",
        "type": "text_link",
        "text": "Related Article"
      },
      {
        "url": "https://example.com/another",
        "type": "other",
        "text": ""
      }
    ],
    "views": 1500,
    "forwards": 25,
    "is_forwarded": false,
    "has_media": false
  }
]
```

## 🔍 Fields Explanation

| Field | Description |
|-------|-------------|
| `id` | Unique SHA1 hash of channel_id + message_id |
| `title` | Extracted from first line/sentence of message |
| `source` | Channel name (e.g., "DarkWiki") |
| `channel_username` | Channel username (e.g., "Darkwiki") |
| `article_url` | First URL found in message (main article link) |
| `published` | Message date in RFC format |
| `published_dt` | Message date in ISO format |
| `fetched_at` | Timestamp when scraped (UTC) |
| `summary` | First 500 chars of message text |
| `article_text` | Complete message text |
| `nested_links` | All additional URLs in message with context |
| `views` | Number of views (if available) |
| `forwards` | Number of forwards |

## 🎯 Monitored Channels

Currently configured channels (from your list):
- Darkwiki
- IsacaRuSec
- ICTlive
- ctinow
- defcon_news
- aqinfo
- bizone_channel
- threatinteltrends
- linuxgram
- cybdetective
- CyberBankSa
- hackersarena11
- HackerS_AsyLum
- Cyber_Security_Channel
- topcybersecurity

Configure in [config.py](config.py) → `TELEGRAM_CHANNELS`

## ⚙️ Configuration

Edit [telegram/config.py](config.py):

```python
# Number of messages to fetch per channel
MESSAGE_LIMIT_PER_RUN = 50

# Output filename
OUTPUT_FILE = "telegram_cyber_feeds.json"

# Channels to monitor
TELEGRAM_CHANNELS = [
    "Darkwiki",
    "IsacaRuSec",
    # Add more...
]

# Filter keywords (optional)
KEYWORDS = [
    "vulnerability", "exploit", "CVE", "malware", 
    "ransomware", "breach", "hack", "threat"
]
```

## 🔄 Dashboard Integration

### Load Feeds in Your Dashboard:

```python
import json

# Load feeds
with open('telegram_cyber_feeds.json', 'r', encoding='utf-8') as f:
    feeds = json.load(f)

# Display in dashboard
for feed in feeds:
    print(f"Title: {feed['title']}")
    print(f"Source: {feed['source']}")
    print(f"URL: {feed['article_url']}")
    print(f"Published: {feed['published']}")
    print(f"Summary: {feed['summary']}")
    print(f"Links: {len(feed['nested_links'])}")
    print("-" * 50)
```

### Automated Fetching:

**Option 1: Cron Job (Linux/Mac)**
```bash
# Run every hour
0 * * * * cd /path/to/social_source && python telegram/telegram_feed_scraper.py
```

**Option 2: Windows Task Scheduler**
- Task: Run `python telegram_feed_scraper.py`
- Trigger: Every 1 hour
- Start in: `C:\Users\...\social_source\telegram`

**Option 3: Python Scheduler**
```python
import schedule
import subprocess

def scrape_feeds():
    subprocess.run(['python', 'telegram/telegram_feed_scraper.py'])

schedule.every(1).hours.do(scrape_feeds)

while True:
    schedule.run_pending()
    time.sleep(60)
```

## 🚀 Usage Example

```bash
# Run once
python telegram/telegram_feed_scraper.py

# Output:
# ============================================================
# Starting Feed Collection from Telegram Channels
# ============================================================
# 
# Fetching feeds from: Darkwiki
# ✓ Fetched 45 feeds from DarkWiki (scanned 50 messages)
# 
# Fetching feeds from: IsacaRuSec
# ✓ Fetched 38 feeds from ISACARuSec (scanned 50 messages)
# ...
# 
# ============================================================
# Total feeds collected: 512
# ============================================================
# 
# ✓ Data saved to: telegram_cyber_feeds.json
# ✓ Ready for dashboard integration!
```

## 🔐 Security Notes

- **Session file** (`telegram_scraper_session.session`) stores authentication
- **Don't commit** this file to git (add to .gitignore)
- **Keep API credentials** secure in config.py
- **Respect rate limits** - Telegram may throttle if too frequent

## ⚡ Performance

- **Speed**: ~2-3 seconds per channel
- **Typical run**: 15 channels × 50 messages = ~45 seconds
- **Rate limits**: ~300 messages/minute (built-in delays)

## 📝 Filtering

Messages are filtered by:
- ✅ Minimum length (20+ characters)
- ✅ Contains text/caption
- ✅ Cybersecurity keywords (optional in config)

## ❓ Troubleshooting

**"ValueError: Could not find channel"**
- Channel username is case-sensitive
- Try with and without @ symbol
- Make sure channel is public

**"FloodWaitError"**
- Telegram rate limit hit
- Script will automatically wait and retry
- Reduce MESSAGE_LIMIT_PER_RUN if persistent

**"Unauthorized" or "Invalid auth key"**
- Delete `telegram_scraper_session.session` file
- Run script again and re-authenticate

**No nested_links in output**
- Some messages don't have URLs
- Check `article_text` field for content

## 📊 Dashboard Integration Checklist

- [x] Fetch feeds from public channels
- [x] Extract title, source, URL, dates
- [x] Parse nested links from messages
- [x] Generate unique IDs
- [x] Save in dashboard-compatible JSON format
- [x] Include summary and full text
- [ ] Set up automated scheduling
- [ ] Integrate with your dashboard frontend

## 🎉 You're Ready!

1. ✅ Configure API credentials in config.py
2. ✅ Install dependencies: `pip install -r requirements.txt`
3. ✅ Run: `python telegram/telegram_feed_scraper.py`
4. ✅ Load `telegram_cyber_feeds.json` in your dashboard

The feeds are now structured exactly as your dashboard expects! 🚀
