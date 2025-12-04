"""
Facebook API client using the Facebook Graph API.
"""

import asyncio
import requests
from typing import Optional
from social_agent.platforms.base import BasePlatformClient
from social_agent.state import PostResult, Platform
from social_agent.config import FacebookConfig

# Graph API base URL
GRAPH_API_URL = "https://graph.facebook.com/v18.0"


class FacebookClient(BasePlatformClient):
    """Facebook API client for posting to Pages using Graph API."""
    
    platform = Platform.FACEBOOK
    max_characters = 63206
    supports_images = True
    supports_videos = True
    
    def __init__(self, config: FacebookConfig):
        """
        Initialize Facebook client.
        
        Args:
            config: Facebook API configuration
        """
        self.config = config
        self.page_id = config.page_id
        self.access_token = config.access_token
    
    def post(
        self,
        content: str,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
        **kwargs
    ) -> PostResult:
        """
        Post content to a Facebook Page.
        
        Args:
            content: Post text content
            image_path: Optional path to image file
            video_path: Optional path to video file
            
        Returns:
            PostResult with post details
        """
        try:
            # Validate content
            is_valid, error = self.validate_content(content)
            if not is_valid:
                content = self.truncate_content(content)
            
            if image_path:
                # Post with image using multipart/form-data
                url = f"{GRAPH_API_URL}/{self.page_id}/photos"
                
                with open(image_path, "rb") as image_file:
                    files = {"source": image_file}
                    data = {
                        "message": content,
                        "access_token": self.access_token,
                    }
                    response = requests.post(url, data=data, files=files)
                
                response.raise_for_status()
                result = response.json()
                post_id = result.get("id") or result.get("post_id")
            
            elif video_path:
                # Post with video using multipart/form-data
                url = f"{GRAPH_API_URL}/{self.page_id}/videos"
                
                with open(video_path, "rb") as video_file:
                    files = {"source": video_file}
                    data = {
                        "description": content,
                        "access_token": self.access_token,
                    }
                    response = requests.post(url, data=data, files=files)
                
                response.raise_for_status()
                result = response.json()
                post_id = result.get("id")
            
            else:
                # Text-only post
                url = f"{GRAPH_API_URL}/{self.page_id}/feed"
                data = {
                    "message": content,
                    "access_token": self.access_token,
                }
                response = requests.post(url, data=data)
                response.raise_for_status()
                result = response.json()
                post_id = result.get("id")
            
            return PostResult(
                platform=self.platform,
                success=True,
                post_id=post_id,
                post_url=f"https://www.facebook.com/{post_id}",
                adapted_content=content,
            )
            
        except requests.exceptions.HTTPError as e:
            error_msg = str(e)
            try:
                error_data = e.response.json()
                if "error" in error_data:
                    error_msg = error_data["error"].get("message", str(e))
            except:
                pass
            return PostResult(
                platform=self.platform,
                success=False,
                error_message=f"Facebook API error: {error_msg}",
                adapted_content=content,
            )
        except Exception as e:
            return PostResult(
                platform=self.platform,
                success=False,
                error_message=f"Facebook API error: {str(e)}",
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
