"""
Telegram Webhook Server (Advanced)
For production use with a public server and domain
Requires: Public server, HTTPS, valid SSL certificate
"""
import json
from datetime import datetime
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from aiohttp import web
import config


class TelegramWebhook:
    def __init__(self, webhook_url, port=8443):
        """
        Initialize webhook server
        
        Args:
            webhook_url: Your public URL (e.g., https://yourdomain.com/webhook)
            port: Port to listen on
        """
        self.bot_token = config.TELEGRAM_BOT_TOKEN
        self.webhook_url = webhook_url
        self.port = port
        self.messages = []
        self.output_file = "telegram_messages_webhook.json"
    
    async def handle_channel_post(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle new channel messages"""
        message = update.channel_post
        if not message:
            return
        
        chat = message.chat
        text = message.text or message.caption or ""
        
        if not text:
            return
        
        # Create message data
        message_data = {
            'id': message.message_id,
            'channel': chat.username or str(chat.id),
            'channel_title': chat.title,
            'date': message.date.isoformat(),
            'text': text,
            'scraped_at': datetime.now().isoformat()
        }
        
        self.messages.append(message_data)
        self.save_messages()
        
        print(f"📨 Message from {chat.title}: {text[:50]}...")
    
    def save_messages(self):
        """Save messages to file"""
        with open(self.output_file, 'w', encoding='utf-8') as f:
            json.dump(self.messages, f, indent=2, ensure_ascii=False)
    
    async def run(self):
        """Start webhook server"""
        print("="*60)
        print("🌐 Telegram Webhook Server")
        print("="*60)
        print(f"Webhook URL: {self.webhook_url}")
        print(f"Port: {self.port}")
        print("="*60)
        
        # Create application
        app = Application.builder().token(self.bot_token).build()
        app.add_handler(MessageHandler(filters.ChatType.CHANNEL, self.handle_channel_post))
        
        # Set webhook
        await app.bot.set_webhook(url=self.webhook_url)
        print(f"✅ Webhook set to: {self.webhook_url}")
        
        # Start webhook server
        await app.run_webhook(
            listen="0.0.0.0",
            port=self.port,
            url_path="webhook",
            webhook_url=self.webhook_url
        )


def main():
    """
    Main entry point
    
    IMPORTANT: You need to configure your webhook URL and server settings
    """
    # CONFIGURATION REQUIRED:
    # Replace with your actual domain and webhook URL
    WEBHOOK_URL = "https://yourdomain.com/webhook"  # ⚠️ CHANGE THIS
    PORT = 8443
    
    print("\n⚠️  WEBHOOK SETUP REQUIRED:")
    print("1. Deploy this script to a public server")
    print("2. Get a domain name with HTTPS/SSL")
    print("3. Update WEBHOOK_URL in this script")
    print("4. Run this script on your server")
    print("\nFor local testing, use telegram_monitor.py instead!\n")
    
    if "yourdomain.com" in WEBHOOK_URL:
        print("❌ Error: Please configure your WEBHOOK_URL first!")
        print("   Edit telegram_webhook.py and set your actual domain.")
        return
    
    webhook = TelegramWebhook(WEBHOOK_URL, PORT)
    
    try:
        import asyncio
        asyncio.run(webhook.run())
    except KeyboardInterrupt:
        print("\nStopping webhook server...")


if __name__ == "__main__":
    main()
