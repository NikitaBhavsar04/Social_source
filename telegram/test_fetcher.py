"""
Quick test script for Telegram Feed Fetcher
Sets up environment and runs a test fetch
"""
import os
import sys
import asyncio

# Set environment variables from config (for testing only)
# In production, set these as actual environment variables
import config

os.environ['TELEGRAM_BOT_TOKEN'] = config.TELEGRAM_BOT_TOKEN

# You need to set these from https://my.telegram.org/auth
# For now, we'll check if they're set
if config.API_ID != "YOUR_API_ID_HERE":
    os.environ['TELEGRAM_API_ID'] = str(config.API_ID)
if config.API_HASH != "YOUR_API_HASH_HERE":
    os.environ['TELEGRAM_API_HASH'] = config.API_HASH

# Import the fetcher
from telegram_fetcher import fetch_telegram_feeds


async def test_fetch():
    """Test the feed fetcher with a small sample"""
    
    print("="*60)
    print("🧪 TELEGRAM FEED FETCHER TEST")
    print("="*60)
    
    # Check if API credentials are set
    if not os.getenv('TELEGRAM_API_ID') or os.getenv('TELEGRAM_API_ID') == '0':
        print("\n❌ ERROR: Telegram API credentials not configured!")
        print("\nTo fix this:")
        print("1. Go to: https://my.telegram.org/auth")
        print("2. Login and create an application")
        print("3. Get your API_ID and API_HASH")
        print("4. Update telegram/config.py:")
        print("   API_ID = 12345678")
        print("   API_HASH = 'your_hash_here'")
        print("\nOr set environment variables:")
        print("   $env:TELEGRAM_API_ID='12345678'")
        print("   $env:TELEGRAM_API_HASH='your_hash'")
        return
    
    # Test channels (start with just 2 for testing)
    test_channels = [
        "Darkwiki",
        "defcon_news"
    ]
    
    print(f"\n📡 Testing with channels: {', '.join(test_channels)}")
    print(f"📊 Fetching last 10 messages from each channel")
    print("="*60 + "\n")
    
    try:
        # Fetch feeds
        feeds = await fetch_telegram_feeds(
            bot_token=os.getenv('TELEGRAM_BOT_TOKEN'),
            channels=test_channels,
            limit=10  # Small limit for testing
        )
        
        # Display results
        print("\n" + "="*60)
        print(f"✅ SUCCESS! Fetched {len(feeds)} messages")
        print("="*60)
        
        if feeds:
            print("\n📋 Sample messages:\n")
            for i, feed in enumerate(feeds[:5], 1):
                print(f"{i}. Channel: {feed['channel_name']}")
                print(f"   Date: {feed['post_date']}")
                print(f"   Type: {feed['media_type']}")
                print(f"   Text: {feed['message_text'][:80]}...")
                print(f"   URL: {feed['message_url']}")
                print()
            
            # Save to JSON
            import json
            output_file = 'telegram_feeds_test.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(feeds, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Full output saved to: {output_file}")
            print("\n✅ Test completed successfully!")
            
        else:
            print("\n⚠️  No messages fetched. Channels may be empty or inaccessible.")
        
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
    except Exception as e:
        print(f"\n❌ Error during fetch: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\n🚀 Starting Telegram Feed Fetcher Test...")
    asyncio.run(test_fetch())
