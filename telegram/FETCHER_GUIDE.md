# Telegram Feed Fetcher - Bot Token Implementation

## 🎯 Production-Ready Telegram Feed Fetcher

Uses **Telethon with Bot Token authentication** to fetch messages from public Telegram channels.

## ✅ Features

- ✅ Bot token authentication (no phone number required)
- ✅ Fetch from multiple channels concurrently
- ✅ Comprehensive error handling
- ✅ Rate limit management
- ✅ Structured data extraction
- ✅ Environment variable configuration
- ✅ Production-ready code

## 🔧 Setup

### 1. Get API Credentials

**Telegram API Credentials:**
1. Go to https://my.telegram.org/auth
2. Login with your phone
3. Click "API development tools"
4. Create new application
5. Copy `API_ID` and `API_HASH`

**Bot Token:**
1. Message @BotFather on Telegram
2. Send `/newbot`
3. Follow instructions
4. Copy the bot token

### 2. Set Environment Variables

**Windows (PowerShell):**
```powershell
$env:TELEGRAM_API_ID='12345678'
$env:TELEGRAM_API_HASH='abc123def456...'
$env:TELEGRAM_BOT_TOKEN='123456:ABC-DEF...'
```

**Linux/Mac:**
```bash
export TELEGRAM_API_ID='12345678'
export TELEGRAM_API_HASH='abc123def456...'
export TELEGRAM_BOT_TOKEN='123456:ABC-DEF...'
```

**Or use a .env file:**
```env
TELEGRAM_API_ID=12345678
TELEGRAM_API_HASH=abc123def456...
TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
```

### 3. Install Dependencies

```bash
pip install telethon python-dotenv
```

### 4. Run the Fetcher

```bash
python telegram/telegram_fetcher.py
```

## 📊 Output Format

Each message is returned as a dictionary with the following fields:

```python
{
    "channel_name": "DarkWiki",
    "channel_username": "Darkwiki",
    "channel_id": -1001132872924,
    "message_id": 12345,
    "message_text": "CVE-2024-12345: Critical vulnerability...",
    "post_date": "2026-01-07T15:30:00+00:00",
    "post_date_timestamp": 1704641400.0,
    "message_url": "https://t.me/Darkwiki/12345",
    "media_type": "text",  # text / image / video / document / link / webpage
    "views": 1500,
    "forwards": 25,
    "reply_count": 5,
    "has_media": false,
    "is_forwarded": false
}
```

## 🔌 API Usage

### Basic Usage

```python
import asyncio
from telegram_fetcher import fetch_telegram_feeds

async def main():
    # Fetch feeds
    feeds = await fetch_telegram_feeds(
        bot_token="123456:ABC-DEF...",
        channels=["Darkwiki", "defcon_news", "ctinow"],
        limit=50
    )
    
    # Process feeds
    for feed in feeds:
        print(f"{feed['channel_name']}: {feed['message_text'][:50]}")

asyncio.run(main())
```

### Advanced Usage with Class

```python
from telegram_fetcher import TelegramFeedFetcher

async def main():
    # Initialize fetcher
    fetcher = TelegramFeedFetcher(
        api_id=12345678,
        api_hash="abc123...",
        bot_token="123456:ABC-DEF..."
    )
    
    try:
        # Connect
        await fetcher.connect()
        
        # Fetch from multiple channels
        feeds = await fetcher.fetch_telegram_feeds(
            channels=["Darkwiki", "defcon_news"],
            limit=50,
            ignore_errors=True  # Continue on errors
        )
        
        # Process results
        print(f"Fetched {len(feeds)} messages")
        
    finally:
        await fetcher.disconnect()
```

### With Error Handling

```python
from telethon.errors import FloodWaitError, ChannelPrivateError

async def safe_fetch():
    try:
        feeds = await fetch_telegram_feeds(
            bot_token=os.getenv('TELEGRAM_BOT_TOKEN'),
            channels=["Darkwiki"],
            limit=50
        )
        return feeds
        
    except FloodWaitError as e:
        print(f"Rate limit: wait {e.seconds} seconds")
        await asyncio.sleep(e.seconds)
        return await safe_fetch()  # Retry
        
    except ChannelPrivateError:
        print("Channel is private or bot is not a member")
        return []
```

## 🔍 Extracted Fields

| Field | Type | Description |
|-------|------|-------------|
| `channel_name` | str | Channel display name |
| `channel_username` | str | Channel username (without @) |
| `channel_id` | int | Channel ID |
| `message_id` | int | Message ID |
| `message_text` | str | Message text content |
| `post_date` | str | ISO 8601 timestamp (UTC) |
| `post_date_timestamp` | float | Unix timestamp |
| `message_url` | str | Direct link to message (if public) |
| `media_type` | str | text/image/video/document/link/webpage |
| `views` | int | Number of views |
| `forwards` | int | Number of forwards |
| `reply_count` | int | Number of replies |
| `has_media` | bool | Whether message has media |
| `is_forwarded` | bool | Whether message is forwarded |

## ⚙️ Configuration

### Channels List

```python
channels = [
    "Darkwiki",           # By username
    "defcon_news",        # By username
    "@ctinow",            # With @ symbol (works too)
    "-1001234567890"      # By channel ID
]
```

### Fetch Limit

```python
# Fetch last 100 messages per channel
feeds = await fetch_telegram_feeds(
    bot_token=token,
    channels=channels,
    limit=100
)
```

### Error Handling Mode

```python
# Stop on first error
fetcher = TelegramFeedFetcher(api_id, api_hash, bot_token)
feeds = await fetcher.fetch_telegram_feeds(
    channels=channels,
    ignore_errors=False  # Raise exceptions
)

# Continue on errors (default)
feeds = await fetcher.fetch_telegram_feeds(
    channels=channels,
    ignore_errors=True  # Skip failed channels
)
```

## 🛡️ Error Handling

The fetcher handles these errors gracefully:

- **ChannelPrivateError**: Channel is private or bot not member
- **ChannelInvalidError**: Channel doesn't exist
- **UsernameInvalidError**: Invalid username format
- **FloodWaitError**: Rate limit hit (auto-waits)
- **RPCError**: Generic API errors

## 📝 Example Output

```json
[
  {
    "channel_name": "DarkWiki",
    "channel_username": "Darkwiki",
    "channel_id": -1001132872924,
    "message_id": 12345,
    "message_text": "🚨 CVE-2024-12345: Critical RCE vulnerability discovered in Apache HTTP Server",
    "post_date": "2026-01-07T15:30:00+00:00",
    "post_date_timestamp": 1704641400.0,
    "message_url": "https://t.me/Darkwiki/12345",
    "media_type": "link",
    "views": 1523,
    "forwards": 42,
    "reply_count": 8,
    "has_media": false,
    "is_forwarded": false
  }
]
```

## 🚀 Performance

- **Speed**: ~2-3 seconds per channel
- **Rate limits**: Automatic handling with backoff
- **Concurrent**: Fetches from channels sequentially with delays
- **Memory**: Efficient async iteration

## 🔒 Security Best Practices

1. **Never hardcode credentials**
   ```python
   # ❌ Bad
   bot_token = "123456:ABC-DEF..."
   
   # ✅ Good
   bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
   ```

2. **Use environment variables**
   ```bash
   export TELEGRAM_BOT_TOKEN='...'
   ```

3. **Add to .gitignore**
   ```gitignore
   .env
   bot_session.session
   *.session
   ```

4. **Rotate tokens regularly**
   - Use @BotFather to regenerate tokens

## 🧪 Testing

Test with a single channel first:

```python
feeds = await fetch_telegram_feeds(
    bot_token=os.getenv('TELEGRAM_BOT_TOKEN'),
    channels=["Darkwiki"],  # Test with one channel
    limit=10  # Small limit for testing
)

print(f"Fetched {len(feeds)} messages")
for feed in feeds[:3]:
    print(feed['message_text'][:50])
```

## 🔄 Integration Examples

### Save to Database

```python
import sqlite3

async def save_to_db(feeds):
    conn = sqlite3.connect('telegram_feeds.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feeds (
            message_id INTEGER,
            channel_id INTEGER,
            message_text TEXT,
            post_date TEXT,
            media_type TEXT,
            PRIMARY KEY (channel_id, message_id)
        )
    ''')
    
    for feed in feeds:
        cursor.execute('''
            INSERT OR REPLACE INTO feeds VALUES (?, ?, ?, ?, ?)
        ''', (
            feed['message_id'],
            feed['channel_id'],
            feed['message_text'],
            feed['post_date'],
            feed['media_type']
        ))
    
    conn.commit()
    conn.close()
```

### Filter by Keywords

```python
keywords = ['CVE', 'vulnerability', 'exploit', 'malware']

def filter_feeds(feeds, keywords):
    filtered = []
    for feed in feeds:
        text = feed['message_text'].lower()
        if any(keyword.lower() in text for keyword in keywords):
            filtered.append(feed)
    return filtered

# Usage
feeds = await fetch_telegram_feeds(...)
cyber_feeds = filter_feeds(feeds, keywords)
```

### Scheduled Fetching

```python
import schedule
import time

async def scheduled_fetch():
    feeds = await fetch_telegram_feeds(
        bot_token=os.getenv('TELEGRAM_BOT_TOKEN'),
        channels=["Darkwiki", "defcon_news"],
        limit=50
    )
    # Process feeds...

def job():
    asyncio.run(scheduled_fetch())

# Run every hour
schedule.every(1).hours.do(job)

while True:
    schedule.run_pending()
    time.sleep(60)
```

## ❓ Troubleshooting

**"API credentials not found"**
- Set environment variables correctly
- Check variable names match exactly

**"Bot token is required"**
- Set TELEGRAM_BOT_TOKEN environment variable
- Verify token is valid (from @BotFather)

**"Channel is private or bot is not a member"**
- Bot can only access public channels
- Or bot must be added as admin to private channels

**"Rate limit hit"**
- Script automatically waits
- Reduce limit or add longer delays

**"Username invalid"**
- Check channel username spelling
- Remove @ symbol (or keep it, both work)

## 📚 Resources

- **Telethon Docs**: https://docs.telethon.dev/
- **Get API Credentials**: https://my.telegram.org/auth
- **Create Bot**: Message @BotFather on Telegram

## ✅ Checklist

- [ ] Get Telegram API credentials (API_ID, API_HASH)
- [ ] Create bot via @BotFather
- [ ] Set environment variables
- [ ] Install telethon: `pip install telethon`
- [ ] Test with one channel first
- [ ] Run full fetch: `python telegram_fetcher.py`
- [ ] Process output JSON as needed

## 🎉 You're Ready!

The production-ready implementation is in [telegram_fetcher.py](telegram_fetcher.py). Just set your environment variables and run it!
