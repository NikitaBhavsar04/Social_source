"""
Telegram Real-Time Message Monitor
Monitors channels in real-time using Long Polling
Run this script continuously to receive new messages as they arrive
"""
import asyncio
import json
from datetime import datetime
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import config
import filters as msg_filters


class TelegramMonitor:
    def __init__(self):
        """Initialize the monitor"""
        self.bot_token = config.TELEGRAM_BOT_TOKEN
        self.messages = []
        self.output_file = "telegram_messages_realtime.json"
        
    async def handle_channel_post(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle new messages posted in channels where bot is admin
        
        Args:
            update: Update object containing the message
            context: Context object
        """
        # Get the channel post (message)
        message = update.channel_post
        
        if not message:
            return
        
        # Get channel info
        chat = message.chat
        channel_username = chat.username or str(chat.id)
        channel_title = chat.title or "Unknown"
        
        # Get message text
        text = message.text or message.caption or ""
        
        # Skip empty messages
        if not text:
            return
        
        # Apply filters
        filter_config = {
            'keywords': config.KEYWORDS if hasattr(config, 'KEYWORDS') else None,
            'days': 30,
            'min_length': 10
        }
        
        # Check if message passes filters
        if not self.should_process_message(text, filter_config):
            print(f"[FILTERED] Message from @{channel_username} (too short or no keywords)")
            return
        
        # Extract URLs from message
        urls = []
        if message.entities:
            for entity in message.entities:
                if entity.type == "url":
                    url_text = text[entity.offset:entity.offset + entity.length]
                    urls.append(url_text)
                elif entity.type == "text_link":
                    urls.append(entity.url)
        
        # Create message data
        message_data = {
            'id': message.message_id,
            'channel': channel_username,
            'channel_id': chat.id,
            'channel_title': channel_title,
            'date': message.date.isoformat() if message.date else None,
            'text': text,
            'urls': urls,
            'views': message.views if hasattr(message, 'views') else None,
            'forwards': message.forward_date is not None,
            'link': f"https://t.me/{channel_username}/{message.message_id}" if chat.username else None,
            'has_media': message.photo or message.video or message.document is not None,
            'scraped_at': datetime.now().isoformat()
        }
        
        # Add to messages list
        self.messages.append(message_data)
        
        # Print to console
        print("\n" + "="*60)
        print(f"📨 NEW MESSAGE from {channel_title} (@{channel_username})")
        print("="*60)
        print(f"Date: {message.date}")
        print(f"Message ID: {message.message_id}")
        print(f"Text preview: {text[:200]}{'...' if len(text) > 200 else ''}")
        if urls:
            print(f"URLs: {', '.join(urls)}")
        print(f"Views: {message.views if hasattr(message, 'views') else 'N/A'}")
        print(f"Link: {message_data['link']}")
        print("="*60 + "\n")
        
        # Save to file
        self.save_messages()
    
    def should_process_message(self, text, filter_config):
        """Check if message should be processed based on filters"""
        if not text or len(text) < filter_config.get('min_length', 10):
            return False
        
        # If keywords are defined, check if message contains any
        keywords = filter_config.get('keywords')
        if keywords:
            text_lower = text.lower()
            return any(keyword.lower() in text_lower for keyword in keywords)
        
        # No keyword filter, accept all messages
        return True
    
    def save_messages(self):
        """Save messages to JSON file"""
        try:
            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, indent=2, ensure_ascii=False)
            print(f"💾 Saved {len(self.messages)} messages to {self.output_file}")
        except Exception as e:
            print(f"Error saving messages: {e}")
    
    async def run(self):
        """Start the monitor with long polling"""
        print("="*60)
        print("🤖 Telegram Real-Time Monitor Starting...")
        print("="*60)
        print(f"Bot Token: {self.bot_token[:20]}...")
        print(f"Output File: {self.output_file}")
        print("\nMonitoring for new channel posts...")
        print("Add your bot as ADMIN to channels to receive messages!")
        print("\nPress Ctrl+C to stop")
        print("="*60 + "\n")
        
        # Create application
        app = Application.builder().token(self.bot_token).build()
        
        # Add handler for channel posts (messages in channels where bot is admin)
        # Using MessageHandler with ChatType.CHANNEL filter
        app.add_handler(MessageHandler(filters.ChatType.CHANNEL, self.handle_channel_post))
        
        # Start polling
        print("✅ Monitor is running... Waiting for new messages...\n")
        await app.initialize()
        await app.start()
        await app.updater.start_polling(drop_pending_updates=True)
        
        # Keep running until interrupted
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            print("\n\n⏹️  Stopping monitor...")
            await app.updater.stop()
            await app.stop()
            await app.shutdown()
            
            print(f"\n📊 Summary:")
            print(f"Total messages received: {len(self.messages)}")
            print(f"Messages saved to: {self.output_file}")
            print("\n👋 Monitor stopped successfully!")


def main():
    """Main entry point"""
    monitor = TelegramMonitor()
    
    try:
        asyncio.run(monitor.run())
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
