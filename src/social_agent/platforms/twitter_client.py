"""
Twitter/X API client using Tweepy.
"""

import asyncio
from typing import Optional
import tweepy
from social_agent.platforms.base import BasePlatformClient
from social_agent.state import PostResult, Platform
from social_agent.config import TwitterConfig


class TwitterClient(BasePlatformClient):
    """Twitter/X API client using Tweepy v2."""
    
    platform = Platform.TWITTER
    max_characters = 280
    supports_images = True
    supports_videos = True
    
    def __init__(self, config: TwitterConfig):
        """
        Initialize Twitter client.
        
        Args:
            config: Twitter API configuration
        """
        self.config = config
        
        # Initialize v2 client for creating tweets
        self.client = tweepy.Client(
            consumer_key=config.api_key,
            consumer_secret=config.api_secret,
            access_token=config.access_token,
            access_token_secret=config.access_token_secret,
            bearer_token=config.bearer_token,
        )
        
        # Initialize v1.1 API for media upload
        auth = tweepy.OAuth1UserHandler(
            config.api_key,
            config.api_secret,
            config.access_token,
            config.access_token_secret
        )
        self.api_v1 = tweepy.API(auth)
    
    def _upload_media(self, file_path: str) -> Optional[str]:
        """Upload media and return media ID."""
        try:
            media = self.api_v1.media_upload(file_path)
            return str(media.media_id)
        except Exception as e:
            print(f"Error uploading media: {e}")
            return None
    
    def post(
        self,
        content: str,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
        **kwargs
    ) -> PostResult:
        """
        Post a tweet to Twitter/X.
        
        Args:
            content: Tweet text (max 280 characters)
            image_path: Optional path to image file
            video_path: Optional path to video file
            
        Returns:
            PostResult with tweet details
        """
        try:
            # Validate content
            is_valid, error = self.validate_content(content)
            if not is_valid:
                content = self.truncate_content(content)
            
            media_ids = []
            
            # Upload image if provided
            if image_path:
                media_id = self._upload_media(image_path)
                if media_id:
                    media_ids.append(media_id)
            
            # Upload video if provided
            if video_path:
                media_id = self._upload_media(video_path)
                if media_id:
                    media_ids.append(media_id)
            
            # Create the tweet
            response = self.client.create_tweet(
                text=content,
                media_ids=media_ids if media_ids else None,
            )
            
            tweet_id = response.data["id"]
            
            return PostResult(
                platform=self.platform,
                success=True,
                post_id=tweet_id,
                post_url=f"https://twitter.com/i/status/{tweet_id}",
                adapted_content=content,
            )
            
        except tweepy.TweepyException as e:
            return PostResult(
                platform=self.platform,
                success=False,
                error_message=str(e),
                adapted_content=content,
            )
        except Exception as e:
            return PostResult(
                platform=self.platform,
                success=False,
                error_message=f"Unexpected error: {str(e)}",
                adapted_content=content,
            )
    
    async def apost(
        self,
        content: str,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
        **kwargs
    ) -> PostResult:
        """Async version of post (runs in thread pool)."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            lambda: self.post(content, image_path, video_path, **kwargs)
        )
    
    def post_thread(self, tweets: list[str]) -> list[PostResult]:
        """
        Post a thread of multiple tweets.
        
        Args:
            tweets: List of tweet texts
            
        Returns:
            List of PostResult for each tweet
        """
        results = []
        reply_to_id = None
        
        for tweet_text in tweets:
            try:
                kwargs = {"text": tweet_text}
                if reply_to_id:
                    kwargs["in_reply_to_tweet_id"] = reply_to_id
                
                response = self.client.create_tweet(**kwargs)
                tweet_id = response.data["id"]
                reply_to_id = tweet_id
                
                results.append(PostResult(
                    platform=self.platform,
                    success=True,
                    post_id=tweet_id,
                    post_url=f"https://twitter.com/i/status/{tweet_id}",
                    adapted_content=tweet_text,
                ))
                
            except Exception as e:
                results.append(PostResult(
                    platform=self.platform,
                    success=False,
                    error_message=str(e),
                    adapted_content=tweet_text,
                ))
                break  # Stop thread on error
        
        return results
