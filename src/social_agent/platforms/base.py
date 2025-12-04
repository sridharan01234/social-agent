"""
Base class for social media platform clients.
"""

from abc import ABC, abstractmethod
from typing import Optional
from social_agent.state import PostResult, Platform


class BasePlatformClient(ABC):
    """Abstract base class for social media platform clients."""
    
    platform: Platform
    max_characters: int
    supports_images: bool = True
    supports_videos: bool = True
    
    @abstractmethod
    def post(
        self,
        content: str,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
        **kwargs
    ) -> PostResult:
        """
        Post content to the platform.
        
        Args:
            content: The text content to post
            image_path: Optional path to an image file
            video_path: Optional path to a video file
            **kwargs: Additional platform-specific parameters
            
        Returns:
            PostResult with success status and details
        """
        pass
    
    @abstractmethod
    async def apost(
        self,
        content: str,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
        **kwargs
    ) -> PostResult:
        """Async version of post."""
        pass
    
    def validate_content(self, content: str) -> tuple[bool, str]:
        """
        Validate content against platform constraints.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if len(content) > self.max_characters:
            return False, f"Content exceeds {self.max_characters} character limit"
        return True, ""
    
    def truncate_content(self, content: str, suffix: str = "...") -> str:
        """Truncate content to fit within character limit."""
        if len(content) <= self.max_characters:
            return content
        return content[:self.max_characters - len(suffix)] + suffix
