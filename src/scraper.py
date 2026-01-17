"""Main scraper for r/Petloss Reddit data extraction."""
import argparse
import logging
import sys
import time
from datetime import datetime
from typing import Optional
from tqdm import tqdm

from .config import Config
from .anonymizer import UsernameAnonymizer
from .api_client import RedditAPIClient, PushshiftAPIClient, RateLimiter
from .data_processor import DataProcessor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(
            f'{Config.LOG_DIR}/scraper_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
        ),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class PetlossScraper:
    """Main scraper class for r/Petloss data extraction."""
    
    def __init__(self, subreddit: str = None, output_format: str = None):
        """
        Initialize scraper.
        
        Args:
            subreddit: Subreddit name (defaults to Config.SUBREDDIT)
            output_format: Output format ('csv' or 'json')
        """
        self.subreddit = subreddit or Config.SUBREDDIT
        self.anonymizer = UsernameAnonymizer()
        self.reddit_client = RedditAPIClient()
        self.pushshift_client = PushshiftAPIClient()
        self.rate_limiter = RateLimiter(Config.REQUESTS_PER_MINUTE)
        self.processor = DataProcessor(output_format=output_format)
        
        logger.info(f"Initialized scraper for r/{self.subreddit}")
    
    def scrape_recent_posts(self, limit: Optional[int] = None) -> int:
        """
        Scrape recent posts using Reddit API.
        
        Args:
            limit: Maximum number of posts to scrape
            
        Returns:
            Number of posts scraped
        """
        logger.info(f"Starting to scrape recent posts from r/{self.subreddit}")
        
        posts = self.reddit_client.get_posts(self.subreddit, limit=limit, sort='new')
        post_count = 0
        
        try:
            for post in tqdm(posts, desc="Scraping posts"):
                self.rate_limiter.wait_if_needed()
                
                post_data = self.processor.process_reddit_post(post, self.anonymizer)
                if post_data:
                    self.processor.add_post(post_data)
                    post_count += 1
                
                # Scrape comments for this post
                try:
                    comments = self.reddit_client.get_post_comments(post.id)
                    for comment in comments:
                        comment_data = self.processor.process_reddit_comment(
                            comment, post.id, self.anonymizer
                        )
                        if comment_data:
                            self.processor.add_comment(comment_data)
                except Exception as e:
                    logger.warning(f"Error scraping comments for post {post.id}: {e}")
        except Exception as e:
            logger.error(f"Error scraping posts: {e}")
        
        logger.info(f"Scraped {post_count} recent posts")
        return post_count
    
    def scrape_historical_posts(
        self,
        limit: Optional[int] = None,
        before: Optional[int] = None,
        after: Optional[int] = None
    ) -> int:
        """
        Scrape historical posts using Pushshift API.
        
        Args:
            limit: Maximum number of posts to scrape
            before: Unix timestamp (get posts before this date)
            after: Unix timestamp (get posts after this date)
            
        Returns:
            Number of posts scraped
        """
        logger.info(f"Starting to scrape historical posts from r/{self.subreddit}")
        
        posts = self.pushshift_client.get_historical_posts(
            self.subreddit,
            before=before,
            after=after,
            limit=limit
        )
        
        post_count = 0
        processed_post_ids = set()
        
        for post_dict in tqdm(posts, desc="Scraping historical posts"):
            post_id = post_dict.get('id')
            if post_id and post_id not in processed_post_ids:
                self.rate_limiter.wait_if_needed()
                
                post_data = self.processor.process_pushshift_post(post_dict, self.anonymizer)
                if post_data:
                    self.processor.add_post(post_data)
                    processed_post_ids.add(post_id)
                    post_count += 1
        
        # Scrape historical comments separately
        logger.info("Scraping historical comments...")
        comments = self.pushshift_client.get_historical_comments(
            self.subreddit,
            before=before,
            after=after,
            limit=limit * 10 if limit else None  # Usually more comments than posts
        )
        
        comment_count = 0
        for comment_dict in tqdm(comments, desc="Scraping historical comments"):
            self.rate_limiter.wait_if_needed()
            
            comment_data = self.processor.process_pushshift_comment(comment_dict, self.anonymizer)
            if comment_data:
                self.processor.add_comment(comment_data)
                comment_count += 1
        
        logger.info(f"Scraped {post_count} historical posts and {comment_count} historical comments")
        return post_count
    
    def scrape_all(self, use_historical: bool = True, recent_limit: int = 1000):
        """
        Scrape all available data (both recent and historical).
        
        Args:
            use_historical: Whether to use Pushshift for historical data
            recent_limit: Limit for recent posts from Reddit API
        """
        logger.info("Starting comprehensive data extraction...")
        
        total_posts = 0
        
        # Scrape recent posts
        logger.info("Phase 1: Scraping recent posts...")
        total_posts += self.scrape_recent_posts(limit=recent_limit)
        
        # Scrape historical posts if enabled
        if use_historical:
            logger.info("Phase 2: Scraping historical posts...")
            total_posts += self.scrape_historical_posts(limit=None)
        
        logger.info(f"Total posts scraped: {total_posts}")
        
        # Export data
        logger.info("Exporting data...")
        self.processor.export()
        
        # Log statistics
        stats = self.processor.get_stats()
        anonymizer_stats = self.anonymizer.get_stats()
        
        logger.info("=" * 50)
        logger.info("Extraction Complete!")
        logger.info(f"Total Posts: {stats['total_posts']}")
        logger.info(f"Total Comments: {stats['total_comments']}")
        logger.info(f"Unique Users Anonymized: {anonymizer_stats['total_unique_users']}")
        logger.info(f"Output Format: {stats['output_format']}")
        logger.info(f"Output Directory: {stats['output_dir']}")
        logger.info("=" * 50)


def main():
    """Main entry point for the scraper."""
    parser = argparse.ArgumentParser(description='Scrape r/Petloss Reddit data')
    parser.add_argument(
        '--subreddit',
        type=str,
        default=Config.SUBREDDIT,
        help=f'Subreddit name (default: {Config.SUBREDDIT})'
    )
    parser.add_argument(
        '--format',
        type=str,
        choices=['csv', 'json'],
        default=Config.DEFAULT_OUTPUT_FORMAT,
        help=f'Output format (default: {Config.DEFAULT_OUTPUT_FORMAT})'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Output filename (without extension)'
    )
    parser.add_argument(
        '--recent-only',
        action='store_true',
        help='Only scrape recent posts (skip historical)'
    )
    parser.add_argument(
        '--recent-limit',
        type=int,
        default=1000,
        help='Limit for recent posts (default: 1000)'
    )
    
    args = parser.parse_args()
    
    try:
        # Ensure log directory exists
        import os
        os.makedirs(Config.LOG_DIR, exist_ok=True)
        
        scraper = PetlossScraper(subreddit=args.subreddit, output_format=args.format)
        scraper.scrape_all(
            use_historical=not args.recent_only,
            recent_limit=args.recent_limit
        )
        
        if args.output:
            scraper.processor.export(filename=args.output)
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
