"""
Instagram API client using Instagrapi or Instagram Graph API.
"""

import asyncio
from typing import Optional
from social_agent.platforms.base import BasePlatformClient
from social_agent.state import PostResult, Platform
from social_agent.config import InstagramConfig
import httpx

try:
    from instagrapi import Client as InstagrapiClient
    INSTAGRAPI_AVAILABLE = True
except ImportError:
    INSTAGRAPI_AVAILABLE = False


class InstagramClient(BasePlatformClient):
    """Instagram API client supporting both Graph API and Instagrapi."""
    
    platform = Platform.INSTAGRAM
    max_characters = 2200
    supports_images = True
    supports_videos = True
    
    GRAPH_API_URL = "https://graph.facebook.com/v18.0"
    
    def __init__(self, config: InstagramConfig):
        """
        Initialize Instagram client.
        
        Args:
            config: Instagram API configuration
        """
        self.config = config
        self.use_graph_api = config.use_graph_api
        self._instagrapi_client = None
        
        if not self.use_graph_api and INSTAGRAPI_AVAILABLE:
            self._init_instagrapi()
    
    def _init_instagrapi(self):
        """Initialize Instagrapi client."""
        if INSTAGRAPI_AVAILABLE and self.config.username and self.config.password:
            self._instagrapi_client = InstagrapiClient()
            try:
                self._instagrapi_client.login(
                    self.config.username,
                    self.config.password
                )
            except Exception as e:
                print(f"Failed to login to Instagram via Instagrapi: {e}")
                self._instagrapi_client = None
    
    def _post_via_graph_api(
        self,
        content: str,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
    ) -> PostResult:
        """Post using Instagram Graph API (for business accounts)."""
        try:
            if not image_path and not video_path:
                return PostResult(
                    platform=self.platform,
                    success=False,
                    error_message="Instagram requires an image or video for feed posts",
                    adapted_content=content,
                )
            
            # Step 1: Create container
            container_url = f"{self.GRAPH_API_URL}/{self.config.business_account_id}/media"
            
            params = {
                "caption": content,
                "access_token": self.config.access_token,
            }
            
            if image_path:
                # For Graph API, image needs to be a URL
                # You would typically upload to your server first
                params["image_url"] = image_path  # Must be a public URL
            elif video_path:
                params["video_url"] = video_path  # Must be a public URL
                params["media_type"] = "VIDEO"
            
            with httpx.Client() as client:
                response = client.post(container_url, params=params)
                if response.status_code != 200:
                    return PostResult(
                        platform=self.platform,
                        success=False,
                        error_message=f"Container creation failed: {response.text}",
                        adapted_content=content,
                    )
                
                container_id = response.json().get("id")
                
                # Step 2: Publish the container
                publish_url = f"{self.GRAPH_API_URL}/{self.config.business_account_id}/media_publish"
                publish_params = {
                    "creation_id": container_id,
                    "access_token": self.config.access_token,
                }
                
                response = client.post(publish_url, params=publish_params)
                if response.status_code == 200:
                    post_id = response.json().get("id")
                    return PostResult(
                        platform=self.platform,
                        success=True,
                        post_id=post_id,
                        post_url=f"https://www.instagram.com/p/{post_id}/",
                        adapted_content=content,
                    )
                else:
                    return PostResult(
                        platform=self.platform,
                        success=False,
                        error_message=f"Publishing failed: {response.text}",
                        adapted_content=content,
                    )
                    
        except Exception as e:
            return PostResult(
                platform=self.platform,
                success=False,
                error_message=f"Graph API error: {str(e)}",
                adapted_content=content,
            )
    
    def _post_via_instagrapi(
        self,
        content: str,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
    ) -> PostResult:
        """Post using Instagrapi (unofficial API)."""
        if not INSTAGRAPI_AVAILABLE:
            return PostResult(
                platform=self.platform,
                success=False,
                error_message="Instagrapi not installed. Run: pip install instagrapi",
                adapted_content=content,
            )
        
        if not self._instagrapi_client:
            return PostResult(
                platform=self.platform,
                success=False,
                error_message="Instagram client not initialized. Check credentials.",
                adapted_content=content,
            )
        
        try:
            if image_path:
                media = self._instagrapi_client.photo_upload(
                    path=image_path,
                    caption=content,
                )
            elif video_path:
                media = self._instagrapi_client.video_upload(
                    path=video_path,
                    caption=content,
                )
            else:
                return PostResult(
                    platform=self.platform,
                    success=False,
                    error_message="Instagram requires an image or video for feed posts",
                    adapted_content=content,
                )
            
            return PostResult(
                platform=self.platform,
                success=True,
                post_id=str(media.pk),
                post_url=f"https://www.instagram.com/p/{media.code}/",
                adapted_content=content,
            )
            
        except Exception as e:
            return PostResult(
                platform=self.platform,
                success=False,
                error_message=f"Instagrapi error: {str(e)}",
                adapted_content=content,
            )
    
    def post(
        self,
        content: str,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
        **kwargs
    ) -> PostResult:
        """
        Post content to Instagram.
        
        Args:
            content: Caption text
            image_path: Path to image file (required for feed posts)
            video_path: Path to video file (alternative to image)
            
        Returns:
            PostResult with post details
        """
        # Validate content
        is_valid, error = self.validate_content(content)
        if not is_valid:
            content = self.truncate_content(content)
        
        if self.use_graph_api:
            return self._post_via_graph_api(content, image_path, video_path)
        else:
            return self._post_via_instagrapi(content, image_path, video_path)
    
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
    
    def post_story(
        self,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
    ) -> PostResult:
        """
        Post a story to Instagram (Instagrapi only).
        
        Args:
            image_path: Path to image file
            video_path: Path to video file
            
        Returns:
            PostResult with story details
        """
        if self.use_graph_api:
            return PostResult(
                platform=self.platform,
                success=False,
                error_message="Stories are only supported via Instagrapi",
            )
        
        if not self._instagrapi_client:
            return PostResult(
                platform=self.platform,
                success=False,
                error_message="Instagram client not initialized",
            )
        
        try:
            if image_path:
                media = self._instagrapi_client.photo_upload_to_story(image_path)
            elif video_path:
                media = self._instagrapi_client.video_upload_to_story(video_path)
            else:
                return PostResult(
                    platform=self.platform,
                    success=False,
                    error_message="Stories require an image or video",
                )
            
            return PostResult(
                platform=self.platform,
                success=True,
                post_id=str(media.pk),
            )
            
        except Exception as e:
            return PostResult(
                platform=self.platform,
                success=False,
                error_message=f"Story upload error: {str(e)}",
            )
