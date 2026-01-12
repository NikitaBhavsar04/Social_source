# How to Add Bot as Admin via Telegram Mobile App

## 📱 Step-by-Step Instructions for Phone (Android/iOS)

### Step 1: Create a New Channel

1. **Open Telegram app** on your phone

2. **Tap the pencil/edit icon** (usually bottom-right or top-right)
   - **Android**: Tap the **pencil icon** (bottom-right)
   - **iOS**: Tap the **compose icon** (top-right)

3. **Select "New Channel"**
   - You'll see options like "New Message", "New Group", "New Channel"
   - Tap **"New Channel"**

4. **Enter Channel Details**:
   - **Channel Name**: `My Cyber Test Feed` (or any name you like)
   - **Description** (optional): `Testing bot message monitoring`
   - Tap **"Next"** or **"Create"**

5. **Choose Channel Type**:
   - **Public**: Anyone can find and join (easier for testing)
     - If public, set a username like `mycybertestfeed`
   - **Private**: Invite-only (more secure)
   - Tap **"Create"** or **"Save"**

✅ **Your channel is now created!**

---

### Step 2: Add Your Bot as Administrator

1. **Go to your new channel**
   - Find it in your channel list
   - Tap to open it

2. **Open Channel Settings**:
   - **Android**: Tap the **channel name** at the top
   - **iOS**: Tap the **channel name** at the top
   - This opens the channel info page

3. **Go to Administrators**:
   - Scroll down and tap **"Administrators"**
   - You'll see yourself as the creator

4. **Add Administrator**:
   - Tap **"Add Administrator"** or **"+"** button
   
5. **Search for Your Bot**:
   - In the search box, type: `@cyber_threat_feed_bot`
   - Or search: `cyber_threat_feed_bot`
   - Tap on your bot when it appears

6. **Grant Permissions**:
   You'll see a list of permissions. Enable these:
   - ✅ **Post Messages** (required to see messages)
   - ✅ **Edit Messages** (optional)
   - ✅ **Delete Messages** (optional)
   - ✅ **Add Members** (optional)
   
   **Note**: You can enable all permissions, bot won't abuse them

7. **Save**:
   - Tap **"Done"** or **"✓"** (checkmark) at top-right
   - Tap **"Save"** if prompted

✅ **Bot is now an administrator!**

---

### Step 3: Test It!

1. **Make sure the monitor is running on your computer**:
   ```
   python telegram/telegram_monitor.py
   ```
   (Should be running already based on previous steps)

2. **Post a test message in your channel**:
   - Stay in your channel
   - Type a message with cybersecurity keywords:
   
   ```
   🚨 CVE-2024-12345: Critical RCE vulnerability in Apache
   https://security.example.com/cve-2024-12345
   ```

3. **Tap "Send"**

4. **Check your computer terminal** - message should appear!

---

## 🎯 Quick Visual Guide

### Finding Your Bot:

**Where to find bot username:**
- Go to Telegram
- Search for `@BotFather`
- Send `/mybots`
- Tap your bot name
- You'll see username: `@cyber_threat_feed_bot`

### Adding Bot - Android:

```
Channel → Tap channel name → Administrators → ＋ → 
Search "cyber_threat_feed_bot" → Tap bot → 
Enable "Post Messages" → Tap ✓ Done
```

### Adding Bot - iOS:

```
Channel → Tap channel name → Administrators → Add → 
Search "cyber_threat_feed_bot" → Tap bot → 
Enable "Post Messages" → Tap Done
```

---

## 🔍 Finding Your Bot Username

If you don't remember your bot username:

1. **Open Telegram** on phone
2. **Search for** `@BotFather`
3. **Tap** on BotFather chat
4. **Send** `/mybots`
5. **Tap** your bot from the list
6. You'll see **@your_bot_username** (like `@cyber_threat_feed_bot`)
7. **Long press** to copy it

---

## ✅ How to Verify Bot is Admin

1. **Open your channel**
2. **Tap channel name** at top
3. **Tap "Administrators"**
4. You should see:
   - ✓ **Your account** (creator)
   - ✓ **Your bot** (@cyber_threat_feed_bot)

If your bot appears in the list, it's successfully added! ✅

---

## 📤 Posting Test Messages

**Good test messages** (will be captured):
```
CVE-2024-9999: New vulnerability found
Malware campaign detected targeting banks
Zero-day exploit published on GitHub
```

**Messages with these keywords are filtered**:
- vulnerability, exploit, CVE, malware, ransomware
- breach, hack, threat, phishing, cybersecurity
- (See full list in telegram/config.py)

---

## ❓ Troubleshooting

**Can't find your bot when searching:**
- Make sure you created the bot with @BotFather
- Check bot username in @BotFather → /mybots
- Try searching with @ symbol: `@cyber_threat_feed_bot`
- Try without @ symbol: `cyber_threat_feed_bot`

**Bot added but no messages appear:**
- ✅ Make sure monitor script is running on computer
- ✅ Bot must be **Administrator** (not just member)
- ✅ Post a **new** message (bot can't see old messages)
- ✅ Message must contain keywords from config.py
- ✅ Check computer terminal for errors

**"You can only add mutual contacts":**
- This is normal for bots
- Ignore this message, continue with adding as admin
- Bots don't need to be mutual contacts

**Channel shows as "Private":**
- That's fine! Bot can still work
- Just make sure bot is added as administrator

---

## 🎉 Success Indicators

When everything is working:

1. **Phone**: Message posted in your channel ✅
2. **Computer**: Message appears in terminal immediately ✅
3. **File**: Message saved to `telegram_messages_realtime.json` ✅

Example terminal output:
```
============================================================
📨 NEW MESSAGE from My Cyber Test Feed (@mycybertestfeed)
============================================================
Date: 2026-01-07 16:30:00+00:00
Message ID: 1
Text preview: CVE-2024-9999: New vulnerability found...
============================================================
```

---

## 📞 Need Help?

If you encounter issues:

1. Check [telegram/SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed info
2. Verify bot token is correct in [telegram/config.py](config.py)
3. Make sure Python script is running without errors
4. Check bot permissions in channel settings
5. Try posting a new message with clear keywords

---

## 🎯 Summary

**Phone Steps:**
1. Telegram → New Channel → Create
2. Channel → Administrators → Add → @cyber_threat_feed_bot
3. Enable "Post Messages" → Done
4. Post test message → Check computer

**That's it!** Your bot will now capture all messages from your channel in real-time! 🚀
