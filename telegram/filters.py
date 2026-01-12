"""
Filters for Telegram messages
"""
import re
from datetime import datetime, timedelta


def filter_by_keywords(message_text, keywords):
    """
    Filter messages containing specific keywords
    
    Args:
        message_text (str): The message text to filter
        keywords (list): List of keywords to search for
        
    Returns:
        bool: True if message contains any keyword, False otherwise
    """
    if not message_text:
        return False
    
    message_lower = message_text.lower()
    return any(keyword.lower() in message_lower for keyword in keywords)


def filter_by_date(message_date, days=7):
    """
    Filter messages by date (only messages within last X days)
    
    Args:
        message_date (datetime): The message date
        days (int): Number of days to look back
        
    Returns:
        bool: True if message is within date range, False otherwise
    """
    if not message_date:
        return False
    
    cutoff_date = datetime.now() - timedelta(days=days)
    return message_date >= cutoff_date


def filter_by_media_type(message, media_types=['photo', 'video', 'document']):
    """
    Filter messages by media type
    
    Args:
        message: Telegram message object
        media_types (list): List of media types to include
        
    Returns:
        bool: True if message has specified media type, False otherwise
    """
    if not hasattr(message, 'media') or message.media is None:
        return False
    
    media_type = type(message.media).__name__.lower()
    return any(mtype in media_type for mtype in media_types)


def filter_by_url(message_text):
    """
    Filter messages containing URLs
    
    Args:
        message_text (str): The message text
        
    Returns:
        bool: True if message contains URL, False otherwise
    """
    if not message_text:
        return False
    
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    return bool(re.search(url_pattern, message_text))


def filter_by_length(message_text, min_length=10, max_length=10000):
    """
    Filter messages by text length
    
    Args:
        message_text (str): The message text
        min_length (int): Minimum length
        max_length (int): Maximum length
        
    Returns:
        bool: True if message length is within range, False otherwise
    """
    if not message_text:
        return False
    
    text_length = len(message_text)
    return min_length <= text_length <= max_length


def filter_forwarded_messages(message):
    """
    Filter out forwarded messages
    
    Args:
        message: Telegram message object
        
    Returns:
        bool: True if message is NOT forwarded, False if forwarded
    """
    return not hasattr(message, 'forward') or message.forward is None


def apply_filters(message, config_filters=None):
    """
    Apply multiple filters to a message
    
    Args:
        message: Telegram message object
        config_filters (dict): Filter configuration
        
    Returns:
        bool: True if message passes all filters, False otherwise
    """
    if config_filters is None:
        return True
    
    message_text = message.text or message.caption or ""
    
    # Apply keyword filter
    if 'keywords' in config_filters and config_filters['keywords']:
        if not filter_by_keywords(message_text, config_filters['keywords']):
            return False
    
    # Apply date filter
    if 'days' in config_filters:
        if not filter_by_date(message.date, config_filters['days']):
            return False
    
    # Apply URL filter
    if config_filters.get('must_have_url', False):
        if not filter_by_url(message_text):
            return False
    
    # Apply length filter
    if 'min_length' in config_filters or 'max_length' in config_filters:
        min_len = config_filters.get('min_length', 10)
        max_len = config_filters.get('max_length', 10000)
        if not filter_by_length(message_text, min_len, max_len):
            return False
    
    return True
