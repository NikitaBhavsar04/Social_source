# Telegram Channel Scraper (Bot API Version)

This module fetches information from Telegram channels using a Bot Token.

## ⚠️ Important Limitations

**Telegram Bot API has significant limitations:**
- ❌ **Cannot fetch historical messages** from channels
- ❌ Only works with **public channels**
- ❌ Bot must be added as **member/admin** to channels
- ✅ Can receive **new messages in real-time** (requires webhooks/polling)
- ✅ Can get **channel information** (title, description, member count)

**For full message history access**, consider using Telethon with a user account instead.

## Setup Instructions

### 1. Create a Telegram Bot

1. Open Telegram and search for **@BotFather**
2. Send `/newbot` command
3. Choose a name for your bot (e.g., "My Scraper Bot")
4. Choose a username (must end in 'bot', e.g., "my_scraper_bot")
5. Copy the **bot token** provided (format: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2. Configure Bot Token

Open [telegram/config.py](config.py) and update:

```python
TELEGRAM_BOT_TOKEN = "1234567890:ABCdefGHIjklMNOpqrsTUVwxyz123456789"
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Scraper

```bash
python telegram_test.py
```

**What this does:**
- Connects to Telegram using your bot token
- Fetches channel information (title, member count, etc.)
- Saves data to `telegram_cyber_feeds.json`
- Does NOT fetch message history (Bot API limitation)

## Monitored Channels

The scraper monitors the following cybersecurity channels:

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

## Configuration

Edit `config.py` to customize:

- `TELEGRAM_CHANNELS`: List of channels to monitor
- `MESSAGE_LIMIT_PER_RUN`: Number of messages to fetch per channel
- `KEYWORDS`: Filter keywords for content
- `OUTPUT_FILE`: Output filename for scraped data

## Output

Current implementation fetches channel information and saves to `telegram_cyber_feeds.json`:

```json
[
  {
    "id": -1001234567890,
    "title": "Dark Wiki",
    "username": "Darkwiki",
    "type": "channel",
    "description": "Channel description...",
    "member_count": 15000,
    "link": "https://t.me/Darkwiki"
  }
]
```

**For message scraping**, you need to implement webhooks or polling for real-time messages.

## Where to Implement Telegram Bot API

**The Bot API is implemented in:**

1. **[telegram/config.py](config.py)** - Store your Bot Token here
   ```python
   TELEGRAM_BOT_TOKEN = "your_bot_token_here"
   ```

2. **[telegram/telegram_test.py](telegram_test.py)** - Main implementation
   - Uses `python-telegram-bot` library
   - `Bot` class for API calls
   - `get_channel_info()` fetches channel details
   - Currently retrieves channel metadata only

3. **API Flow:**
   ```
   telegram_test.py → python-telegram-bot → Telegram Bot API
       ↓
   config.py (bot token)
       ↓
   telegram_cyber_feeds.json (channel info output)
   ```

## Real-Time Message Monitoring (Advanced)

To receive new messages as they arrive, implement webhooks or polling:

### Option 1: Webhooks (Recommended for production)
```python
from telegram.ext import Application, MessageHandler, filters

async def handle_channel_post(update, context):
    message = update.channel_post
    # Process message here
    print(f"New message: {message.text}")

app = Application.builder().token(BOT_TOKEN).build()
app.add_handler(MessageHandler(filters.ChatType.CHANNEL, handle_channel_post))
app.run_webhook(listen="0.0.0.0", port=8443, webhook_url="https://yourdomain.com/webhook")
```

### Option 2: Long Polling (Simple, for testing)
```python
from telegram.ext import Application, MessageHandler, filters

async def handle_channel_post(update, context):
    message = update.channel_post
    print(f"New message: {message.text}")

app = Application.builder().token(BOT_TOKEN).build()
app.add_handler(MessageHandler(filters.ChatType.CHANNEL, handle_channel_post))
app.run_polling()
```

**Remember:** Bot must be added as admin to channels to receive messages!

## Filters

The [telegram/filters.py](filters.py) module provides various filtering options:

- **Keywords**: Filter messages containing specific cybersecurity terms
- **Date**: Only fetch messages from the last X days
- **Length**: Filter by message length
- **URLs**: Filter messages containing links
- **Media**: Filter by media type

These filters can be applied when processing real-time messages.

## Important Notes

### Bot API Limitations
- **Cannot browse message history** - only new messages
- **Public channels only** - no private channel access
- **Must be channel admin** to receive messages
- Rate limits: 30 messages/second

### For Historical Data
Switch to **Telethon** with user account for full access to message history.

## Legal & Ethical Considerations
- Only access channels you have permission to monitor
- Respect Telegram's Terms of Service and Bot API limits
- Don't spam or abuse the API
- Use scraped data responsibly
- Add bots only to channels where you have admin rights

## Troubleshooting

**"Unauthorized" or "Invalid token" error:**
- Verify your bot token in [config.py](config.py)
- Make sure there are no extra spaces
- Get a new token from @BotFather if needed

**"Chat not found" error:**
- The channel must be **public** (not private)
- Bot cannot access private channels with Bot API
- Use correct username without @ symbol in config

**No messages received:**
- Bot API **cannot fetch historical messages**
- You need to set up webhooks/polling for real-time monitoring
- Bot must be added as admin to the channel
- For historical data, switch to Telethon (user account method)

**Rate limit errors:**
- Bot API has rate limits (30 messages/second to different chats)
- Add delays between requests
- Use `asyncio.sleep()` between channel checks

## Alternative: Full History Access

**If you need to fetch historical messages**, use Telethon instead:

1. Install: `pip install telethon`
2. Get API credentials from https://my.telegram.org/auth
3. Modify code to use:
   ```python
   from telethon import TelegramClient
   client = TelegramClient('session', api_id, api_hash)
   async for message in client.iter_messages(channel, limit=100):
       # Process historical messages
   ```

Telethon allows full access but requires phone authentication.

## Summary

**Current Bot Token Implementation:**
- ✅ Simple setup with @BotFather
- ✅ Gets channel information
- ✅ Can monitor real-time messages (with webhooks)
- ❌ Cannot fetch historical messages
- ❌ Public channels only

**Bot API is implemented in [telegram/telegram_test.py](telegram_test.py)** using the Bot Token from [telegram/config.py](config.py).
