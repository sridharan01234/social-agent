"""
LangGraph tools for social media operations.
"""

from typing import Optional
from langchain_core.tools import tool
from social_agent.state import Platform, PostResult


@tool
def post_to_twitter(
    content: str,
    image_path: Optional[str] = None,
    video_path: Optional[str] = None,
) -> dict:
    """
    Post content to Twitter/X.
    
    Args:
        content: The tweet text (max 280 characters)
        image_path: Optional path to an image file to include
        video_path: Optional path to a video file to include
        
    Returns:
        dict with success status, post_id, and post_url
    """
    # This is a placeholder - actual implementation uses the TwitterClient
    return {
        "platform": "twitter",
        "content": content,
        "image_path": image_path,
        "video_path": video_path,
    }


@tool
def post_to_linkedin(
    content: str,
    image_path: Optional[str] = None,
    video_path: Optional[str] = None,
) -> dict:
    """
    Post content to LinkedIn.
    
    Args:
        content: The post text (max 3000 characters)
        image_path: Optional path to an image file to include
        video_path: Optional path to a video file to include
        
    Returns:
        dict with success status, post_id, and post_url
    """
    return {
        "platform": "linkedin",
        "content": content,
        "image_path": image_path,
        "video_path": video_path,
    }


@tool
def post_to_facebook(
    content: str,
    image_path: Optional[str] = None,
    video_path: Optional[str] = None,
) -> dict:
    """
    Post content to Facebook.
    
    Args:
        content: The post text
        image_path: Optional path to an image file to include
        video_path: Optional path to a video file to include
        
    Returns:
        dict with success status, post_id, and post_url
    """
    return {
        "platform": "facebook",
        "content": content,
        "image_path": image_path,
        "video_path": video_path,
    }


@tool
def post_to_instagram(
    content: str,
    image_path: str,
    video_path: Optional[str] = None,
) -> dict:
    """
    Post content to Instagram. Requires an image or video.
    
    Args:
        content: The caption text (max 2200 characters)
        image_path: Path to an image file (required unless video is provided)
        video_path: Optional path to a video file (use instead of image)
        
    Returns:
        dict with success status, post_id, and post_url
    """
    return {
        "platform": "instagram",
        "content": content,
        "image_path": image_path,
        "video_path": video_path,
    }


@tool
def optimize_content_for_platform(
    content: str,
    platform: str,
    hashtags: Optional[list[str]] = None,
) -> str:
    """
    Optimize content for a specific social media platform.
    
    Args:
        content: The original content to optimize
        platform: Target platform (twitter, linkedin, facebook, instagram)
        hashtags: Optional list of hashtags to include
        
    Returns:
        Optimized content string for the platform
    """
    platform_limits = {
        "twitter": 280,
        "linkedin": 3000,
        "facebook": 63206,
        "instagram": 2200,
    }
    
    max_chars = platform_limits.get(platform.lower(), 280)
    
    # Add hashtags if provided
    if hashtags:
        hashtag_str = " " + " ".join(f"#{tag}" for tag in hashtags)
        if len(content) + len(hashtag_str) <= max_chars:
            content = content + hashtag_str
    
    # Truncate if necessary
    if len(content) > max_chars:
        content = content[:max_chars - 3] + "..."
    
    return content


@tool
def get_platform_character_limits() -> dict:
    """
    Get the character limits for each social media platform.
    
    Returns:
        Dictionary mapping platform names to their character limits
    """
    return {
        "twitter": 280,
        "linkedin": 3000,
        "facebook": 63206,
        "instagram": 2200,
    }


@tool
def validate_post_content(content: str, platform: str) -> dict:
    """
    Validate content for a specific platform.
    
    Args:
        content: The content to validate
        platform: Target platform
        
    Returns:
        dict with is_valid boolean and any error messages
    """
    limits = {
        "twitter": 280,
        "linkedin": 3000,
        "facebook": 63206,
        "instagram": 2200,
    }
    
    max_chars = limits.get(platform.lower())
    if not max_chars:
        return {"is_valid": False, "error": f"Unknown platform: {platform}"}
    
    if len(content) > max_chars:
        return {
            "is_valid": False,
            "error": f"Content exceeds {platform} limit of {max_chars} characters (current: {len(content)})"
        }
    
    if platform.lower() == "instagram" and len(content) == 0:
        return {"is_valid": False, "error": "Instagram posts require a caption"}
    
    return {"is_valid": True, "error": None}


# Collect all tools for easy import
SOCIAL_MEDIA_TOOLS = [
    post_to_twitter,
    post_to_linkedin,
    post_to_facebook,
    post_to_instagram,
    optimize_content_for_platform,
    get_platform_character_limits,
    validate_post_content,
]
