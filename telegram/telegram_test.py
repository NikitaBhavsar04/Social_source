"""
Telegram Channel Scraper using Telethon (User Client)
Fetches messages from specified Telegram channels using API credentials
Can access any public channel and historical messages
"""
import asyncio
import json
import re
from datetime import datetime, timezone
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, FloodWaitError, ChannelPrivateError
from telethon.tl.types import MessageEntityUrl, MessageEntityTextUrl
import config
import filters


class TelegramScraper:
    def __init__(self):
        """Initialize the Telegram scraper with API credentials"""
        self.api_id = config.API_ID
        self.api_hash = config.API_HASH
        self.phone = config.PHONE_NUMBER
        self.session_name = config.SESSION_NAME
        self.client = None
        self.scraped_data = []
    
    async def connect(self):
        """Connect to Telegram using user account"""
        print("Connecting to Telegram...")
        self.client = TelegramClient(self.session_name, self.api_id, self.api_hash)
        await self.client.start(phone=self.phone)
        
        # Check if authorized
        if not await self.client.is_user_authorized():
            print("First time login - you'll need to enter the code sent to your phone")
            await self.client.send_code_request(self.phone)
            try:
                await self.client.sign_in(self.phone)
            except SessionPasswordNeededError:
                password = input("Two-factor authentication enabled. Please enter your password: ")
                await self.client.sign_in(password=password)
        
        print("Successfully connected!")
        return self.client
    
    def extract_channel_username(self, channel_input):
        """
        Extract channel username from various input formats
        
        Args:
            channel_input (str): Channel URL or username
            
        Returns:
            str: Clean channel username (with @)
        """
        # If it's a URL like https://t.me/channelname
        if 't.me/' in channel_input:
            match = re.search(r't\.me/([^/\s]+)', channel_input)
            if match:
                username = match.group(1)
                return f"@{username}" if not username.startswith('@') else username
        
        # If it's already a username
        if channel_input.startswith('@'):
            return channel_input
        
        return f"@{channel_input}"
    
    def extract_urls_from_text(self, text):
        """Extract URLs from message text"""
        if not text:
            return []
        
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        return re.findall(url_pattern, text)
    
    async def get_channel_messages(self, channel_username, limit=100):
        """
        Fetch messages from a specific public channel
        
        Args:
            channel_username (str): Channel username (e.g., @channelname)
            limit (int): Maximum number of messages to fetch
            
        Returns:
            list: List of message dictionaries
        """
        try:
            channel_username = self.extract_channel_username(channel_username)
            print(f"\nFetching messages from: {channel_username}")
            
            # Get entity (channel) information
            try:
                entity = await self.client.get_entity(channel_username)
                print(f"Channel found: {entity.title}")
            except ChannelPrivateError:
                print(f"Error: Channel '{channel_username}' is private or you don't have access")
                return []
            except Exception as e:
                print(f"Error: Could not access channel '{channel_username}': {e}")
                return []
            
            messages = []
            
            # Fetch messages using Telethon
            async for message in self.client.iter_messages(entity, limit=limit):
                if message.text or message.media:
                    # Extract URLs from message
                    urls = self.extract_urls_from_text(message.text) if message.text else []
                    
                    # Extract URLs from entities
                    if message.entities:
                        for entity_obj in message.entities:
                            if isinstance(entity_obj, (MessageEntityUrl, MessageEntityTextUrl)):
                                if isinstance(entity_obj, MessageEntityTextUrl):
                                    urls.append(entity_obj.url)
                    
                    msg_data = {
                        'message_id': message.id,
                        'date': message.date.isoformat() if message.date else None,
                        'text': message.text or '',
                        'urls': urls,
                        'views': message.views if hasattr(message, 'views') else None,
                        'forwards': message.forwards if hasattr(message, 'forwards') else None,
                        'has_media': bool(message.media),
                        'media_type': type(message.media).__name__ if message.media else None
                    }
                    
                    messages.append(msg_data)
            
            print(f"Fetched {len(messages)} messages from {channel_username}")
            return messages
            
        except FloodWaitError as e:
            print(f"Rate limit hit. Need to wait {e.seconds} seconds")
            await asyncio.sleep(e.seconds)
            return []
        except Exception as e:
            print(f"Error fetching messages from {channel_username}: {str(e)}")
            import traceback
            traceback.print_exc()
            return []
    
    async def get_channel_info(self, channel_username):
        """
        Get information about a channel
        
        Args:
            channel_username (str): Channel username
            
        Returns:
            dict: Channel information
        """
        try:
            channel_username = self.extract_channel_username(channel_username)
            entity = await self.client.get_entity(channel_username)
            
            # Get full channel info
            full_channel = await self.client.get_entity(entity)
            
            info = {
                'id': entity.id,
                'title': entity.title,
                'username': entity.username if hasattr(entity, 'username') else None,
                'type': 'channel',
                'description': entity.about if hasattr(entity, 'about') else None,
                'participants_count': entity.participants_count if hasattr(entity, 'participants_count') else None,
                'link': f"https://t.me/{entity.username}" if hasattr(entity, 'username') and entity.username else None
            }
            
            return info
        except Exception as e:
            print(f"Error getting channel info for {channel_username}: {e}")
            return None
    
    async def scrape_all_channels(self):
        """Get information from all configured channels"""
        await self.connect()
        
        print("\n" + "="*50)
        print("Fetching channel information...")
        print("="*50)
        
        all_channel_info = []
        for channel in config.TELEGRAM_CHANNELS:
            info = await self.get_channel_info(channel)
            if info:
                all_channel_info.append(info)
                print(f"\n✓ {info['title']} (@{info.get('username', 'N/A')})")
                print(f"  ID: {info['id']}")
                print(f"  Participants: {info.get('participants_count', 'N/A')}")
            
            # Small delay between requests
            await asyncio.sleep(1)
        
        self.scraped_data = all_channel_info
        print(f"\n{'='*50}")
        print(f"Total channels accessed: {len(all_channel_info)}")
        print(f"{'='*50}")
        
        return all_channel_info
    
    def save_to_json(self, filename=None):
        """Save scraped data to JSON file"""
        if filename is None:
            filename = config.OUTPUT_FILE
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.scraped_data, f, indent=2, ensure_ascii=False)
        
        print(f"\nData saved to: {filename}")


async def main():
    """Main function to run the scraper"""
    scraper = TelegramScraper()
    
    try:
        # Get channel information
        channel_info = await scraper.scrape_all_channels()
        
        # Test fetching messages from the first channel
        if channel_info and len(config.TELEGRAM_CHANNELS) > 0:
            print("\n" + "="*50)
            print("Testing message fetch from first channel...")
            print("="*50)
            
            first_channel = config.TELEGRAM_CHANNELS[0]
            messages = await scraper.get_channel_messages(first_channel, limit=10)
            
            if messages:
                print(f"\nSample messages from {first_channel}:")
                for i, msg in enumerate(messages[:3], 1):
                    print(f"\n--- Message {i} ---")
                    print(f"ID: {msg['message_id']}")
                    print(f"Date: {msg['date']}")
                    print(f"Text: {msg['text'][:100]}..." if len(msg['text']) > 100 else f"Text: {msg['text']}")
                    print(f"Views: {msg['views']}")
                    print(f"URLs: {msg['urls']}")
        
        # Save to file
        if channel_info:
            scraper.save_to_json()
            
            # Print summary
            print("\n" + "="*50)
            print("SUCCESS!")
            print("="*50)
            print(f"Accessed {len(channel_info)} channels successfully")
            print("Data has been saved to the output file")
            print("="*50)
        else:
            print("No channels accessible.")
    
    except Exception as e:
        print(f"Error in main: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Run the async main function
    print("="*50)
    print("Telegram Channel Scraper")
    print("="*50)
    print("This version uses Telethon (User Client)")
    print("\nFeatures:")
    print("- Can fetch historical messages")
    print("- Works with any public channel")
    print("- No need to be admin/member")
    print("="*50 + "\n")
    
    asyncio.run(main())
