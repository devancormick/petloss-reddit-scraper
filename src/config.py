"""Configuration management for Reddit scraper."""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configuration settings for Reddit scraper."""
    
    REDDIT_CLIENT_ID = os.getenv('REDDIT_CLIENT_ID', '')
    REDDIT_CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET', '')
    REDDIT_USER_AGENT = os.getenv('REDDIT_USER_AGENT', 'PetlossScraper/1.0 by YourUsername')
    SUBREDDIT = os.getenv('SUBREDDIT', 'Petloss')
    
    # API rate limiting
    REQUESTS_PER_MINUTE = 60
    MAX_RETRIES = 3
    RETRY_DELAY = 2  # seconds
    
    # Data extraction settings
    MAX_POSTS_PER_REQUEST = 1000
    CHUNK_SIZE = 100
    
    # Output settings
    DEFAULT_OUTPUT_DIR = 'data'
    DEFAULT_OUTPUT_FORMAT = 'csv'
    
    # Logging
    LOG_DIR = 'logs'
    LOG_LEVEL = 'INFO'
    
    @classmethod
    def validate(cls):
        """Validate required configuration."""
        if not cls.REDDIT_CLIENT_ID or not cls.REDDIT_CLIENT_SECRET:
            raise ValueError(
                "Reddit API credentials not found. "
                "Please set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET in .env file"
            )
        return True
