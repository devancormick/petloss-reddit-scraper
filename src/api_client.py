"""Reddit and Pushshift API clients for data extraction."""
import praw
import time
import logging
from typing import List, Iterator, Optional
from pmaw import PushshiftAPI
from datetime import datetime

from .config import Config

logger = logging.getLogger(__name__)


class RedditAPIClient:
    """Client for Reddit API using PRAW."""
    
    def __init__(self):
        """Initialize Reddit API client."""
        Config.validate()
        self.reddit = praw.Reddit(
            client_id=Config.REDDIT_CLIENT_ID,
            client_secret=Config.REDDIT_CLIENT_SECRET,
            user_agent=Config.REDDIT_USER_AGENT
        )
        logger.info("Reddit API client initialized")
    
    def get_subreddit(self, subreddit_name: str):
        """Get subreddit object."""
        return self.reddit.subreddit(subreddit_name)
    
    def get_posts(self, subreddit_name: str, limit: int = None, sort: str = 'new') -> Iterator:
        """
        Get posts from subreddit.
        
        Args:
            subreddit_name: Name of the subreddit
            limit: Maximum number of posts (None for all available)
            sort: Sort order ('new', 'hot', 'top', etc.)
        """
        subreddit = self.get_subreddit(subreddit_name)
        posts = getattr(subreddit, sort)(limit=limit)
        return posts
    
    def get_post_comments(self, post_id: str) -> List:
        """
        Get all comments for a post.
        
        Args:
            post_id: Reddit post ID
            
        Returns:
            List of comment objects
        """
        submission = self.reddit.submission(id=post_id)
        submission.comments.replace_more(limit=None)
        return submission.comments.list()


class PushshiftAPIClient:
    """Client for Pushshift API using pmaw for historical data."""
    
    def __init__(self):
        """Initialize Pushshift API client."""
        self.api = PushshiftAPI()
        logger.info("Pushshift API client initialized")
    
    def get_historical_posts(
        self,
        subreddit: str,
        before: Optional[int] = None,
        after: Optional[int] = None,
        limit: Optional[int] = None
    ) -> List[dict]:
        """
        Get historical posts from Pushshift.
        
        Args:
            subreddit: Subreddit name
            before: Unix timestamp (get posts before this date)
            after: Unix timestamp (get posts after this date)
            limit: Maximum number of posts to retrieve
            
        Returns:
            List of post dictionaries
        """
        try:
            posts = self.api.search_submissions(
                subreddit=subreddit,
                limit=limit,
                before=before,
                after=after,
                sort_type='created_utc',
                sort='desc'
            )
            return list(posts)
        except Exception as e:
            logger.error(f"Error fetching historical posts: {e}")
            return []
    
    def get_historical_comments(
        self,
        subreddit: str,
        before: Optional[int] = None,
        after: Optional[int] = None,
        limit: Optional[int] = None
    ) -> List[dict]:
        """
        Get historical comments from Pushshift.
        
        Args:
            subreddit: Subreddit name
            before: Unix timestamp (get comments before this date)
            after: Unix timestamp (get comments after this date)
            limit: Maximum number of comments to retrieve
            
        Returns:
            List of comment dictionaries
        """
        try:
            comments = self.api.search_comments(
                subreddit=subreddit,
                limit=limit,
                before=before,
                after=after,
                sort_type='created_utc',
                sort='desc'
            )
            return list(comments)
        except Exception as e:
            logger.error(f"Error fetching historical comments: {e}")
            return []


class RateLimiter:
    """Simple rate limiter to respect API limits."""
    
    def __init__(self, requests_per_minute: int = 60):
        """
        Initialize rate limiter.
        
        Args:
            requests_per_minute: Maximum requests per minute
        """
        self.requests_per_minute = requests_per_minute
        self.min_interval = 60.0 / requests_per_minute
        self.last_request_time = 0
    
    def wait_if_needed(self):
        """Wait if necessary to respect rate limit."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_interval:
            sleep_time = self.min_interval - time_since_last
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
