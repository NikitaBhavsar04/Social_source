"""
Telegram Feed Fetcher using Telethon (Bot Token Authentication)
Production-ready implementation for fetching feeds from public Telegram channels

Features:
- Bot token authentication (no phone number required)
- Async/await pattern
- Comprehensive error handling
- Structured data extraction
- Rate limit handling
"""

import os
import asyncio
from datetime import datetime, timezone
from typing import List, Dict, Optional, Any
from telethon import TelegramClient
from telethon.errors import (
    FloodWaitError,
    ChannelPrivateError,
    ChannelInvalidError,
    UsernameInvalidError,
    UsernameNotOccupiedError,
    RPCError
)
from telethon.tl.types import (
    MessageMediaPhoto,
    MessageMediaDocument,
    MessageMediaWebPage,
    PeerChannel
)


class TelegramFeedFetcher:
    """
    Fetches messages from Telegram channels using Telethon with bot authentication
    """
    
    def __init__(self, api_id: int, api_hash: str, bot_token: str):
        """
        Initialize the Telegram client with bot token
        
        Args:
            api_id: Telegram API ID (from my.telegram.org)
            api_hash: Telegram API Hash
            bot_token: Bot token from @BotFather
        """
        self.api_id = api_id
        self.api_hash = api_hash
        self.bot_token = bot_token
        self.client = None
    
    async def connect(self) -> TelegramClient:
        """
        Connect to Telegram using bot token
        
        Returns:
            Connected TelegramClient instance
        """
        print("🔌 Connecting to Telegram...")
        self.client = TelegramClient('bot_session', self.api_id, self.api_hash)
        await self.client.start(bot_token=self.bot_token)
        
        # Verify bot is authenticated
        me = await self.client.get_me()
        print(f"✅ Connected as: @{me.username} (Bot ID: {me.id})")
        
        return self.client
    
    async def disconnect(self):
        """Disconnect from Telegram"""
        if self.client:
            await self.client.disconnect()
            print("🔌 Disconnected from Telegram")
    
    def _get_media_type(self, message) -> str:
        """
        Determine the media type of a message
        
        Args:
            message: Telethon message object
            
        Returns:
            Media type as string
        """
        if not message.media:
            # Check if message contains URLs
            if message.entities:
                for entity in message.entities:
                    if entity.__class__.__name__ in ['MessageEntityUrl', 'MessageEntityTextUrl']:
                        return 'link'
            return 'text'
        
        if isinstance(message.media, MessageMediaPhoto):
            return 'image'
        elif isinstance(message.media, MessageMediaDocument):
            if message.media.document.mime_type.startswith('video'):
                return 'video'
            elif message.media.document.mime_type.startswith('audio'):
                return 'audio'
            else:
                return 'document'
        elif isinstance(message.media, MessageMediaWebPage):
            return 'webpage'
        else:
            return 'other'
    
    def _build_message_url(self, channel_username: Optional[str], message_id: int) -> Optional[str]:
        """
        Build message URL if channel has a public username
        
        Args:
            channel_username: Channel username (without @)
            message_id: Message ID
            
        Returns:
            Message URL or None
        """
        if channel_username:
            return f"https://t.me/{channel_username}/{message_id}"
        return None
    
    async def fetch_channel_feeds(
        self,
        channel_identifier: str,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Fetch recent messages from a single channel
        
        Args:
            channel_identifier: Channel username (with or without @) or channel ID
            limit: Maximum number of messages to fetch
            
        Returns:
            List of message dictionaries
            
        Raises:
            Various Telethon exceptions (handled in main function)
        """
        # Remove @ if present
        if isinstance(channel_identifier, str) and channel_identifier.startswith('@'):
            channel_identifier = channel_identifier[1:]
        
        print(f"📥 Fetching from: {channel_identifier}")
        
        try:
            # Get channel entity
            entity = await self.client.get_entity(channel_identifier)
            channel_name = entity.title if hasattr(entity, 'title') else str(channel_identifier)
            channel_username = entity.username if hasattr(entity, 'username') else None
            
            messages_data = []
            
            # Fetch messages
            async for message in self.client.iter_messages(entity, limit=limit):
                # Skip service messages (like "user joined")
                if not message.message and not message.media:
                    continue
                
                # Extract message data
                message_dict = {
                    'channel_name': channel_name,
                    'channel_username': channel_username,
                    'channel_id': entity.id,
                    'message_id': message.id,
                    'message_text': message.message or '',
                    'post_date': message.date.replace(tzinfo=timezone.utc).isoformat() if message.date else None,
                    'post_date_timestamp': message.date.timestamp() if message.date else None,
                    'message_url': self._build_message_url(channel_username, message.id),
                    'media_type': self._get_media_type(message),
                    'views': message.views if hasattr(message, 'views') else 0,
                    'forwards': message.forwards if hasattr(message, 'forwards') else 0,
                    'reply_count': message.replies.replies if message.replies else 0,
                    'has_media': message.media is not None,
                    'is_forwarded': message.forward is not None
                }
                
                messages_data.append(message_dict)
            
            print(f"  ✓ Fetched {len(messages_data)} messages from {channel_name}")
            return messages_data
            
        except ChannelPrivateError:
            print(f"  ❌ Channel '{channel_identifier}' is private or bot is not a member")
            raise
        except (ChannelInvalidError, UsernameInvalidError, UsernameNotOccupiedError):
            print(f"  ❌ Channel '{channel_identifier}' not found or invalid")
            raise
        except FloodWaitError as e:
            print(f"  ⏳ Rate limit hit. Need to wait {e.seconds} seconds")
            raise
        except Exception as e:
            print(f"  ❌ Error fetching from '{channel_identifier}': {str(e)}")
            raise
    
    async def fetch_telegram_feeds(
        self,
        channels: List[str],
        limit: int = 50,
        ignore_errors: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Fetch messages from multiple Telegram channels
        
        Args:
            channels: List of channel usernames or IDs
            limit: Maximum number of messages per channel
            ignore_errors: Continue on errors or raise exceptions
            
        Returns:
            List of all fetched messages from all channels
        """
        all_feeds = []
        
        for channel in channels:
            try:
                # Fetch from channel
                feeds = await self.fetch_channel_feeds(channel, limit)
                all_feeds.extend(feeds)
                
                # Rate limit prevention - small delay between channels
                await asyncio.sleep(1)
                
            except FloodWaitError as e:
                print(f"⏳ Rate limit: waiting {e.seconds} seconds...")
                if not ignore_errors:
                    raise
                await asyncio.sleep(e.seconds)
                
            except (ChannelPrivateError, ChannelInvalidError, UsernameInvalidError, UsernameNotOccupiedError) as e:
                print(f"⚠️  Skipping channel '{channel}': {str(e)}")
                if not ignore_errors:
                    raise
                    
            except Exception as e:
                print(f"⚠️  Unexpected error for '{channel}': {str(e)}")
                if not ignore_errors:
                    raise
        
        return all_feeds


async def fetch_telegram_feeds(
    bot_token: str,
    channels: List[str],
    limit: int = 50,
    api_id: Optional[int] = None,
    api_hash: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Main function to fetch Telegram feeds
    
    Args:
        bot_token: Telegram bot token from @BotFather
        channels: List of channel usernames/IDs to fetch from
        limit: Maximum messages per channel (default: 50)
        api_id: Telegram API ID (if not provided, reads from env)
        api_hash: Telegram API Hash (if not provided, reads from env)
        
    Returns:
        List of message dictionaries
        
    Example:
        feeds = await fetch_telegram_feeds(
            bot_token="123456:ABC-DEF...",
            channels=["Darkwiki", "defcon_news", "ctinow"],
            limit=50
        )
    """
    # Read from environment if not provided
    if api_id is None:
        api_id = int(os.getenv('TELEGRAM_API_ID', '0'))
    if api_hash is None:
        api_hash = os.getenv('TELEGRAM_API_HASH', '')
    
    # Validate credentials
    if not api_id or not api_hash:
        raise ValueError(
            "API credentials not found. Set TELEGRAM_API_ID and TELEGRAM_API_HASH "
            "environment variables or pass them as arguments."
        )
    
    if not bot_token:
        raise ValueError("Bot token is required")
    
    # Initialize fetcher
    fetcher = TelegramFeedFetcher(api_id, api_hash, bot_token)
    
    try:
        # Connect to Telegram
        await fetcher.connect()
        
        # Fetch feeds
        print(f"\n📡 Fetching from {len(channels)} channels...")
        print("=" * 60)
        
        feeds = await fetcher.fetch_telegram_feeds(channels, limit)
        
        print("=" * 60)
        print(f"✅ Total messages fetched: {len(feeds)}")
        
        return feeds
        
    finally:
        # Always disconnect
        await fetcher.disconnect()


# ============================================================================
# RUNNABLE EXAMPLE
# ============================================================================

async def main():
    """
    Example usage of the Telegram feed fetcher
    """
    # Try to read from environment variables first, then fall back to config.py
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN', '')
    api_id = os.getenv('TELEGRAM_API_ID', '')
    api_hash = os.getenv('TELEGRAM_API_HASH', '')
    
    # Fall back to config.py if environment variables not set
    if not bot_token or not api_id or not api_hash:
        try:
            import config
            if not bot_token:
                bot_token = getattr(config, 'TELEGRAM_BOT_TOKEN', '')
            if not api_id:
                api_id = str(getattr(config, 'API_ID', ''))
            if not api_hash:
                api_hash = getattr(config, 'API_HASH', '')
            
            print("📋 Using credentials from config.py")
        except ImportError:
            pass
    
    # Validate credentials
    if not bot_token or bot_token == "YOUR_BOT_TOKEN_HERE":
        print("❌ Error: Bot token not configured")
        print("\nOption 1 - Set environment variable:")
        print("  Windows: $env:TELEGRAM_BOT_TOKEN='your_token_here'")
        print("  Linux/Mac: export TELEGRAM_BOT_TOKEN='your_token_here'")
        print("\nOption 2 - Update telegram/config.py:")
        print("  TELEGRAM_BOT_TOKEN = 'your_token_here'")
        return
    
    if not api_id or api_id == 'YOUR_API_ID_HERE' or api_id == '0':
        print("❌ Error: Telegram API credentials not configured")
        print("\nYou need to:")
        print("1. Go to: https://my.telegram.org/auth")
        print("2. Login and create an application")
        print("3. Get your API_ID and API_HASH")
        print("\nThen either:")
        print("  Set environment variables:")
        print("    $env:TELEGRAM_API_ID='12345678'")
        print("    $env:TELEGRAM_API_HASH='your_hash'")
        print("  OR update telegram/config.py:")
        print("    API_ID = 12345678")
        print("    API_HASH = 'your_hash_here'")
        return
    
    # Channels to fetch from
    channels = [
        "Darkwiki",
        "IsacaRuSec",
        "ICTlive",
        "ctinow",
        "defcon_news",
        "aqinfo",
        "bizone_channel",
        "threatinteltrends",
        "linuxgram",
        "cybdetective",
        "CyberBankSa",
        "hackersarena11",
        "HackerS_AsyLum",
        "Cyber_Security_Channel",
        "topcybersecurity"
    ]
    
    try:
        # Fetch feeds (convert api_id to int)
        feeds = await fetch_telegram_feeds(
            bot_token=bot_token,
            channels=channels,
            limit=50,  # Fetch last 50 messages per channel
            api_id=int(api_id) if api_id else None,
            api_hash=api_hash if api_hash else None
        )
        
        # Display sample results
        print("\n" + "=" * 60)
        print("📊 SAMPLE RESULTS (first 3 messages)")
        print("=" * 60)
        
        for feed in feeds[:3]:
            print(f"\n📍 Channel: {feed['channel_name']} (@{feed['channel_username']})")
            print(f"   ID: {feed['message_id']}")
            print(f"   Date: {feed['post_date']}")
            print(f"   Type: {feed['media_type']}")
            print(f"   Text: {feed['message_text'][:100]}...")
            print(f"   URL: {feed['message_url']}")
            print(f"   Views: {feed['views']}")
            print("-" * 60)
        
        # Save to JSON file
        import json
        output_file = 'telegram_feeds.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(feeds, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Saved {len(feeds)} messages to: {output_file}")
        
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
