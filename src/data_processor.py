"""Data processing and export functionality."""
import pandas as pd
import json
import os
import logging
from typing import List, Dict, Optional
from datetime import datetime

from .config import Config

logger = logging.getLogger(__name__)


class DataProcessor:
    """Handles data processing and export."""
    
    def __init__(self, output_dir: str = None, output_format: str = None):
        """
        Initialize data processor.
        
        Args:
            output_dir: Directory for output files
            output_format: Output format ('csv' or 'json')
        """
        self.output_dir = output_dir or Config.DEFAULT_OUTPUT_DIR
        self.output_format = output_format or Config.DEFAULT_OUTPUT_FORMAT
        
        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Data storage
        self.posts: List[Dict] = []
        self.comments: List[Dict] = []
    
    def add_post(self, post_data: Dict):
        """Add post data to collection."""
        self.posts.append(post_data)
    
    def add_comment(self, comment_data: Dict):
        """Add comment data to collection."""
        self.comments.append(comment_data)
    
    def add_posts_batch(self, posts_data: List[Dict]):
        """Add multiple posts at once."""
        self.posts.extend(posts_data)
    
    def add_comments_batch(self, comments_data: List[Dict]):
        """Add multiple comments at once."""
        self.comments.extend(comments_data)
    
    def process_reddit_post(self, post, anonymizer) -> Dict:
        """
        Process a Reddit post object into standardized format.
        
        Args:
            post: PRAW submission object
            anonymizer: UsernameAnonymizer instance
            
        Returns:
            Dictionary with post data
        """
        try:
            return {
                'post_id': post.id,
                'title': post.title,
                'body': post.selftext if hasattr(post, 'selftext') else '',
                'author_id': anonymizer.anonymize(post.author.name if post.author else None),
                'timestamp': datetime.utcfromtimestamp(post.created_utc).isoformat(),
                'permalink': f"https://www.reddit.com{post.permalink}",
                'upvote_count': post.score
            }
        except Exception as e:
            logger.error(f"Error processing post {post.id}: {e}")
            return None
    
    def process_reddit_comment(self, comment, post_id: str, anonymizer, parent_id: str = None) -> Optional[Dict]:
        """
        Process a Reddit comment object into standardized format.
        
        Args:
            comment: PRAW comment object
            post_id: Parent post ID
            anonymizer: UsernameAnonymizer instance
            parent_id: Parent comment ID (None if top-level)
            
        Returns:
            Dictionary with comment data or None if error
        """
        try:
            # Skip deleted/removed comments if they have no body
            if not hasattr(comment, 'body') or not comment.body:
                return None
            
            return {
                'comment_id': comment.id,
                'post_id': post_id,
                'parent_id': parent_id or None,
                'body': comment.body,
                'author_id': anonymizer.anonymize(comment.author.name if comment.author else None),
                'timestamp': datetime.utcfromtimestamp(comment.created_utc).isoformat(),
                'upvote_count': comment.score
            }
        except Exception as e:
            logger.error(f"Error processing comment {comment.id}: {e}")
            return None
    
    def process_pushshift_post(self, post_dict: Dict, anonymizer) -> Dict:
        """
        Process a Pushshift post dictionary into standardized format.
        
        Args:
            post_dict: Post dictionary from Pushshift
            anonymizer: UsernameAnonymizer instance
            
        Returns:
            Dictionary with post data
        """
        try:
            post_id = post_dict.get('id', '')
            permalink = post_dict.get('permalink', '')
            if permalink and not permalink.startswith('http'):
                permalink = f"https://www.reddit.com{permalink}"
            
            created_utc = post_dict.get('created_utc', 0)
            timestamp = datetime.utcfromtimestamp(created_utc).isoformat() if created_utc else None
            
            return {
                'post_id': post_id,
                'title': post_dict.get('title', ''),
                'body': post_dict.get('selftext', ''),
                'author_id': anonymizer.anonymize(post_dict.get('author')),
                'timestamp': timestamp,
                'permalink': permalink or f"https://www.reddit.com/r/{post_dict.get('subreddit', '')}/comments/{post_id}/",
                'upvote_count': post_dict.get('score', 0)
            }
        except Exception as e:
            logger.error(f"Error processing Pushshift post: {e}")
            return None
    
    def process_pushshift_comment(self, comment_dict: Dict, anonymizer) -> Optional[Dict]:
        """
        Process a Pushshift comment dictionary into standardized format.
        
        Args:
            comment_dict: Comment dictionary from Pushshift
            anonymizer: UsernameAnonymizer instance
            
        Returns:
            Dictionary with comment data or None if error
        """
        try:
            # Skip deleted/removed comments
            if not comment_dict.get('body'):
                return None
            
            created_utc = comment_dict.get('created_utc', 0)
            timestamp = datetime.utcfromtimestamp(created_utc).isoformat() if created_utc else None
            
            return {
                'comment_id': comment_dict.get('id', ''),
                'post_id': comment_dict.get('link_id', '').replace('t3_', ''),
                'parent_id': comment_dict.get('parent_id', '').replace('t1_', '') if comment_dict.get('parent_id', '').startswith('t1_') else None,
                'body': comment_dict.get('body', ''),
                'author_id': anonymizer.anonymize(comment_dict.get('author')),
                'timestamp': timestamp,
                'upvote_count': comment_dict.get('score', 0)
            }
        except Exception as e:
            logger.error(f"Error processing Pushshift comment: {e}")
            return None
    
    def export_csv(self, filename: str = None):
        """
        Export data to CSV files.
        
        Args:
            filename: Base filename (without extension)
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        base_filename = filename or f"petloss_data_{timestamp}"
        
        # Export posts
        if self.posts:
            posts_df = pd.DataFrame(self.posts)
            posts_file = os.path.join(self.output_dir, f"{base_filename}_posts.csv")
            posts_df.to_csv(posts_file, index=False, encoding='utf-8')
            logger.info(f"Exported {len(self.posts)} posts to {posts_file}")
        
        # Export comments
        if self.comments:
            comments_df = pd.DataFrame(self.comments)
            comments_file = os.path.join(self.output_dir, f"{base_filename}_comments.csv")
            comments_df.to_csv(comments_file, index=False, encoding='utf-8')
            logger.info(f"Exported {len(self.comments)} comments to {comments_file}")
    
    def export_json(self, filename: str = None):
        """
        Export data to JSON files.
        
        Args:
            filename: Base filename (without extension)
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        base_filename = filename or f"petloss_data_{timestamp}"
        
        # Export posts
        if self.posts:
            posts_file = os.path.join(self.output_dir, f"{base_filename}_posts.json")
            with open(posts_file, 'w', encoding='utf-8') as f:
                json.dump(self.posts, f, indent=2, ensure_ascii=False)
            logger.info(f"Exported {len(self.posts)} posts to {posts_file}")
        
        # Export comments
        if self.comments:
            comments_file = os.path.join(self.output_dir, f"{base_filename}_comments.json")
            with open(comments_file, 'w', encoding='utf-8') as f:
                json.dump(self.comments, f, indent=2, ensure_ascii=False)
            logger.info(f"Exported {len(self.comments)} comments to {comments_file}")
    
    def export(self, filename: str = None):
        """
        Export data in the configured format.
        
        Args:
            filename: Base filename (without extension)
        """
        if self.output_format.lower() == 'csv':
            self.export_csv(filename)
        elif self.output_format.lower() == 'json':
            self.export_json(filename)
        else:
            raise ValueError(f"Unsupported output format: {self.output_format}")
    
    def get_stats(self) -> Dict:
        """Get data collection statistics."""
        return {
            'total_posts': len(self.posts),
            'total_comments': len(self.comments),
            'output_dir': self.output_dir,
            'output_format': self.output_format
        }
