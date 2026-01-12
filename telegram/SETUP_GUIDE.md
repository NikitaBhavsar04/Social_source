# How to Add Bot as Admin and Monitor Messages

## Step 1: Add Bot to Your Channel

### If You Own a Channel:

1. **Open Telegram** on your phone or desktop
2. **Go to your channel** (you must be the channel owner/admin)
3. **Tap/click on the channel name** at the top
4. Select **"Administrators"** or **"Manage Channel"** → **"Administrators"**
5. Click **"Add Administrator"**
6. **Search for your bot** username: `@cyber_threat_feed_bot` (or your bot's username)
7. **Grant permissions:**
   - ✅ Post Messages
   - ✅ Edit Messages (optional)
   - ✅ Delete Messages (optional)
   - ✅ Add Members (optional)
8. Click **"Done"** or **"Save"**

### If You Don't Own These Channels:

⚠️ **Important:** You cannot add bots to channels you don't own. These public cybersecurity channels (Darkwiki, defcon_news, etc.) are owned by other people.

**Your Options:**
1. **Create your own test channel** to practice
2. **Use Telethon with your user account** to read from channels you're a member of (doesn't require admin rights)
3. **Contact channel owners** and request permission (unlikely for public channels)

## Step 2: Create a Test Channel

Since you can't add bots to channels you don't own:

1. **Open Telegram**
2. **Create a new channel:**
   - Click the menu icon (☰)
   - Select "New Channel"
   - Name it (e.g., "My Cyber Feed Test")
   - Choose "Public" or "Private"
   - Click "Create"
3. **Add your bot as admin** (follow Step 1 above)
4. **Post some test messages** in your channel

## Step 3: Set Up Message Monitoring

### Option A: Long Polling (Simple - Recommended for Testing)

Use `telegram_monitor.py` script (included in this folder) that continuously monitors for new messages.

**How it works:**
- Bot runs continuously in the background
- Checks for new messages every few seconds
- Processes messages as they arrive
- Works from your local machine
- No server or domain needed

**To run:**
```bash
python telegram_monitor.py
```

Keep it running, and post messages in your channel to see them appear!

### Option B: Webhooks (Advanced - Production)

Webhooks are better for production but require:
- A **public domain/server** with HTTPS
- A **valid SSL certificate**
- Server to receive webhook POST requests

**How it works:**
- Telegram sends message updates to your server URL
- Your server processes messages instantly
- More efficient than polling
- Requires public server infrastructure

**To set up:**
1. Deploy your bot to a server with a domain (e.g., `https://yourdomain.com`)
2. Use `telegram_webhook.py` script (included)
3. Set webhook: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook?url=https://yourdomain.com/webhook`

## Step 4: Testing

After adding your bot as admin to your test channel:

1. **Run the monitor script:**
   ```bash
   python telegram_monitor.py
   ```

2. **Open your channel** and post a message like:
   ```
   CVE-2024-12345: New vulnerability discovered in Apache
   ```

3. **Check the terminal** - you should see the message appear!

4. **Check the output file** - messages are saved to `telegram_messages_realtime.json`

## Message Filtering

The monitor script includes filtering for cybersecurity-related content:
- Keywords: vulnerability, exploit, CVE, malware, breach, etc.
- Minimum message length
- URL detection
- Date filtering

Edit `config.py` to customize filters.

## Troubleshooting

**Bot doesn't receive messages:**
- Make sure bot is added as **admin** (not just member)
- Check bot has **"Post Messages"** permission (though not strictly required for receiving)
- Verify channel is the one you added bot to
- Test by posting a new message (bot can't see old messages)

**"Unauthorized" error:**
- Check your bot token in `config.py`
- Verify token is correct from @BotFather

**Messages not appearing:**
- Bot only sees messages sent **after** it was added as admin
- Bot cannot see message history
- Try posting a new message

**Rate limiting:**
- Don't poll too frequently (current: every 3 seconds)
- Add delays between processing

## Alternative: Use Telethon for Full Access

If you want to read messages from channels you don't own:

1. **Install Telethon:**
   ```bash
   pip install telethon
   ```

2. **Get API credentials:**
   - Go to https://my.telegram.org/auth
   - Get API_ID and API_HASH

3. **Use user account** instead of bot:
   - Can read from any channel you're a member of
   - Can access full message history
   - Requires phone authentication
   - More powerful but more complex

See `telegram_telethon.py` for an example implementation.

## Summary

**For monitoring channels you OWN:**
1. Create your own channel
2. Add bot as admin
3. Run `telegram_monitor.py`
4. Post messages and watch them appear!

**For monitoring channels you DON'T OWN:**
- Use Telethon with your user account
- No admin rights needed
- Can read any public channel you join
