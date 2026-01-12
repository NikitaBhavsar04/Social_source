"""
Telegram Channel Feed Scraper - Telethon Version
Fetches feeds from public Telegram channels for cybersecurity threat intelligence
Extracts structured data for dashboard integration

This uses Telethon (user account) to read from ANY public channel
"""
import asyncio
import json
import re
import hashlib
from datetime import datetime, timezone
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, FloodWaitError
from telethon.tl.types import MessageEntityUrl, MessageEntityTextUrl
import config


class TelegramFeedScraper:
    def __init__(self):
        """Initialize the scraper with API credentials"""
        self.api_id = config.API_ID
        self.api_hash = config.API_HASH
        self.phone = config.PHONE_NUMBER
        self.session_name = config.SESSION_NAME
        self.client = None
        self.feeds = []
    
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
    
    def generate_id(self, channel_id, message_id):
        """Generate unique ID for the feed entry"""
        unique_string = f"{channel_id}_{message_id}"
        return hashlib.sha1(unique_string.encode()).hexdigest()
    
    def extract_urls_and_nested_links(self, message):
        """
        Extract all URLs from message text and entities
        Returns: (article_url, nested_links)
        """
        urls = []
        nested_links = []
        
        text = message.text or ""
        
        # Extract URLs from entities
        if message.entities:
            for entity in message.entities:
                if isinstance(entity, MessageEntityUrl):
                    # Plain URL in text
                    url = text[entity.offset:entity.offset + entity.length]
                    urls.append(url)
                elif isinstance(entity, MessageEntityTextUrl):
                    # Text link with URL
                    url = entity.url
                    link_text = text[entity.offset:entity.offset + entity.length]
                    urls.append(url)
                    nested_links.append({
                        "url": url,
                        "type": "text_link",
                        "text": link_text
                    })
        
        # Also find URLs using regex (backup method)
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        regex_urls = re.findall(url_pattern, text)
        urls.extend(regex_urls)
        
        # Remove duplicates while preserving order
        urls = list(dict.fromkeys(urls))
        
        # First URL is typically the main article URL
        article_url = urls[0] if urls else None
        
        # Create nested links for remaining URLs
        for url in urls[1:]:
            if not any(link['url'] == url for link in nested_links):
                nested_links.append({
                    "url": url,
                    "type": "other",
                    "text": ""
                })
        
        return article_url, nested_links
    
    def extract_title(self, text):
        """
        Extract title from message text
        Use first line or first sentence as title
        """
        if not text:
            return "No title"
        
        # Remove URLs for cleaner title
        text_clean = re.sub(r'http[s]?://\S+', '', text).strip()
        
        # Try to get first line
        lines = text_clean.split('\n')
        first_line = lines[0].strip()
        
        if first_line:
            # Limit title length
            title = first_line[:200] if len(first_line) > 200 else first_line
            # Remove emojis and special chars at start/end
            title = re.sub(r'^[^\w]+|[^\w]+$', '', title)
            return title if title else "No title"
        
        # Fallback: use first sentence
        sentences = re.split(r'[.!?]', text_clean)
        if sentences[0]:
            title = sentences[0].strip()[:200]
            return title if title else "No title"
        
        return "No title"
    
    async def get_channel_feeds(self, channel_username, limit=100):
        """
        Fetch feed entries from a specific channel
        
        Args:
            channel_username (str): Channel username or ID
            limit (int): Maximum number of messages to fetch
            
        Returns:
            list: List of feed dictionaries in dashboard format
        """
        try:
            print(f"\nFetching feeds from: {channel_username}")
            
            # Get the channel entity
            try:
                channel = await self.client.get_entity(channel_username)
            except ValueError as e:
                print(f"Error: Could not find channel '{channel_username}'")
                return []
            
            channel_title = getattr(channel, 'title', channel_username)
            channel_id = channel.id
            
            feeds = []
            message_count = 0
            
            async for message in self.client.iter_messages(channel, limit=limit):
                # Skip empty messages
                if not message.text and not message.caption:
                    continue
                
                message_count += 1
                text = message.text or message.caption or ""
                
                # Apply basic filters
                if len(text) < 20:  # Skip very short messages
                    continue
                
                # Extract URLs
                article_url, nested_links = self.extract_urls_and_nested_links(message)
                
                # Extract title
                title = self.extract_title(text)
                
                # Generate unique ID
                feed_id = self.generate_id(channel_id, message.id)
                
                # Create feed entry in dashboard format
                feed_entry = {
                    "id": feed_id,
                    "title": title,
                    "source": channel_title,
                    "channel_username": channel_username,
                    "channel_id": channel_id,
                    "message_id": message.id,
                    "article_url": article_url,
                    "published": message.date.strftime("%a, %d %b %Y %H:%M:%S %z") if message.date else None,
                    "published_dt": message.date.isoformat() if message.date else None,
                    "fetched_at": datetime.now(timezone.utc).isoformat(),
                    "summary": text[:500] + "..." if len(text) > 500 else text,
                    "article_text": text,
                    "nested_links": nested_links,
                    "views": message.views if hasattr(message, 'views') else 0,
                    "forwards": message.forwards if hasattr(message, 'forwards') else 0,
                    "is_forwarded": message.forward is not None,
                    "has_media": bool(message.media)
                }
                
                feeds.append(feed_entry)
            
            print(f"✓ Fetched {len(feeds)} feeds from {channel_title} (scanned {message_count} messages)")
            return feeds
            
        except FloodWaitError as e:
            print(f"Rate limit hit. Need to wait {e.seconds} seconds")
            await asyncio.sleep(e.seconds)
            return []
        except Exception as e:
            print(f"Error fetching feeds from {channel_username}: {str(e)}")
            import traceback
            traceback.print_exc()
            return []
    
    async def scrape_all_channels(self):
        """Scrape feeds from all configured channels"""
        await self.connect()
        
        print("\n" + "="*60)
        print("Starting Feed Collection from Telegram Channels")
        print("="*60)
        
        all_feeds = []
        for channel in config.TELEGRAM_CHANNELS:
            feeds = await self.get_channel_feeds(
                channel, 
                limit=config.MESSAGE_LIMIT_PER_RUN
            )
            all_feeds.extend(feeds)
            
            # Small delay between channels to avoid rate limiting
            await asyncio.sleep(2)
        
        self.feeds = all_feeds
        print(f"\n{'='*60}")
        print(f"Total feeds collected: {len(all_feeds)}")
        print(f"{'='*60}")
        
        return all_feeds
    
    def save_to_json(self, filename=None):
        """Save feeds to JSON file in dashboard format"""
        if filename is None:
            filename = config.OUTPUT_FILE
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.feeds, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Data saved to: {filename}")
    
    async def disconnect(self):
        """Disconnect from Telegram"""
        if self.client:
            await self.client.disconnect()
            print("Disconnected from Telegram")


async def main():
    """Main function to run the scraper"""
    scraper = TelegramFeedScraper()
    
    try:
        # Scrape all channels
        feeds = await scraper.scrape_all_channels()
        
        # Save to file
        if feeds:
            scraper.save_to_json()
            
            # Print sample feeds
            print("\n" + "="*60)
            print("Sample feeds (first 3):")
            print("="*60)
            for feed in feeds[:3]:
                print(f"\nID: {feed['id']}")
                print(f"Title: {feed['title']}")
                print(f"Source: {feed['source']}")
                print(f"Published: {feed['published']}")
                print(f"URL: {feed['article_url']}")
                print(f"Summary: {feed['summary'][:150]}...")
                print(f"Nested Links: {len(feed['nested_links'])} links")
                print("-"*60)
            
            print(f"\n✓ All feeds saved to {config.OUTPUT_FILE}")
            print("✓ Ready for dashboard integration!")
        else:
            print("No feeds found matching the criteria.")
    
    except Exception as e:
        print(f"Error in main: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        await scraper.disconnect()


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
