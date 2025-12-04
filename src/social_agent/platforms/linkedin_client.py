"""
LinkedIn API client for posting to LinkedIn.
"""

import asyncio
from typing import Optional
import httpx
from social_agent.platforms.base import BasePlatformClient
from social_agent.state import PostResult, Platform
from social_agent.config import LinkedInConfig


class LinkedInClient(BasePlatformClient):
    """LinkedIn API client for posting content."""
    
    platform = Platform.LINKEDIN
    max_characters = 3000
    supports_images = True
    supports_videos = True
    
    BASE_URL = "https://api.linkedin.com/v2"
    
    def __init__(self, config: LinkedInConfig):
        """
        Initialize LinkedIn client.
        
        Args:
            config: LinkedIn API configuration
        """
        self.config = config
        self.headers = {
            "Authorization": f"Bearer {config.access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0",
        }
    
    def _register_upload(self, file_type: str = "image") -> Optional[dict]:
        """
        Register an upload with LinkedIn.
        
        Args:
            file_type: "image" or "video"
            
        Returns:
            Upload info dict or None
        """
        url = f"{self.BASE_URL}/assets?action=registerUpload"
        
        if file_type == "image":
            recipe = "urn:li:digitalmediaRecipe:feedshare-image"
        else:
            recipe = "urn:li:digitalmediaRecipe:feedshare-video"
        
        payload = {
            "registerUploadRequest": {
                "recipes": [recipe],
                "owner": self.config.person_urn,
                "serviceRelationships": [
                    {
                        "relationshipType": "OWNER",
                        "identifier": "urn:li:userGeneratedContent"
                    }
                ]
            }
        }
        
        with httpx.Client() as client:
            response = client.post(url, headers=self.headers, json=payload)
            if response.status_code == 200:
                data = response.json()
                return {
                    "upload_url": data["value"]["uploadMechanism"][
                        "com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest"
                    ]["uploadUrl"],
                    "asset": data["value"]["asset"]
                }
        return None
    
    def _upload_file(self, upload_url: str, file_path: str) -> bool:
        """Upload a file to LinkedIn's CDN."""
        with open(file_path, "rb") as f:
            file_data = f.read()
        
        headers = {
            "Authorization": f"Bearer {self.config.access_token}",
        }
        
        with httpx.Client() as client:
            response = client.put(upload_url, headers=headers, content=file_data)
            return response.status_code in [200, 201]
    
    def post(
        self,
        content: str,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
        **kwargs
    ) -> PostResult:
        """
        Post content to LinkedIn.
        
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
            
            # Build the post payload
            payload = {
                "author": self.config.person_urn,
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": content
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                }
            }
            
            # Handle image upload
            if image_path:
                upload_info = self._register_upload("image")
                if upload_info and self._upload_file(upload_info["upload_url"], image_path):
                    payload["specificContent"]["com.linkedin.ugc.ShareContent"]["shareMediaCategory"] = "IMAGE"
                    payload["specificContent"]["com.linkedin.ugc.ShareContent"]["media"] = [
                        {
                            "status": "READY",
                            "media": upload_info["asset"]
                        }
                    ]
            
            # Handle video upload
            elif video_path:
                upload_info = self._register_upload("video")
                if upload_info and self._upload_file(upload_info["upload_url"], video_path):
                    payload["specificContent"]["com.linkedin.ugc.ShareContent"]["shareMediaCategory"] = "VIDEO"
                    payload["specificContent"]["com.linkedin.ugc.ShareContent"]["media"] = [
                        {
                            "status": "READY",
                            "media": upload_info["asset"]
                        }
                    ]
            
            # Create the post
            url = f"{self.BASE_URL}/ugcPosts"
            
            with httpx.Client() as client:
                response = client.post(url, headers=self.headers, json=payload)
                
                if response.status_code in [200, 201]:
                    post_id = response.headers.get("X-RestLi-Id", "")
                    return PostResult(
                        platform=self.platform,
                        success=True,
                        post_id=post_id,
                        post_url=f"https://www.linkedin.com/feed/update/{post_id}",
                        adapted_content=content,
                    )
                else:
                    return PostResult(
                        platform=self.platform,
                        success=False,
                        error_message=f"API Error: {response.status_code} - {response.text}",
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
        """Async version of post."""
        try:
            # Validate content
            is_valid, error = self.validate_content(content)
            if not is_valid:
                content = self.truncate_content(content)
            
            payload = {
                "author": self.config.person_urn,
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": content
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                }
            }
            
            url = f"{self.BASE_URL}/ugcPosts"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, headers=self.headers, json=payload)
                
                if response.status_code in [200, 201]:
                    post_id = response.headers.get("X-RestLi-Id", "")
                    return PostResult(
                        platform=self.platform,
                        success=True,
                        post_id=post_id,
                        post_url=f"https://www.linkedin.com/feed/update/{post_id}",
                        adapted_content=content,
                    )
                else:
                    return PostResult(
                        platform=self.platform,
                        success=False,
                        error_message=f"API Error: {response.status_code} - {response.text}",
                        adapted_content=content,
                    )
                    
        except Exception as e:
            return PostResult(
                platform=self.platform,
                success=False,
                error_message=f"Unexpected error: {str(e)}",
                adapted_content=content,
            )
