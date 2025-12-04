"""
AI Image Generator using OpenAI DALL-E.

This module provides image generation capabilities for social media posts,
particularly useful for Instagram which requires images for feed posts.
"""

import os
import tempfile
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

import httpx
from openai import OpenAI


@dataclass
class ImageGenConfig:
    """Configuration for image generation."""
    openai_api_key: str = ""
    default_size: str = "1024x1024"  # DALL-E 3 supports: 1024x1024, 1792x1024, 1024x1792
    default_quality: str = "standard"  # "standard" or "hd"
    default_style: str = "natural"  # "natural" or "vivid"
    output_dir: str = ""  # If empty, uses temp directory
    
    @classmethod
    def from_env(cls) -> "ImageGenConfig":
        """Load configuration from environment variables."""
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            default_size=os.getenv("IMAGE_GEN_SIZE", "1024x1024"),
            default_quality=os.getenv("IMAGE_GEN_QUALITY", "standard"),
            default_style=os.getenv("IMAGE_GEN_STYLE", "natural"),
            output_dir=os.getenv("IMAGE_GEN_OUTPUT_DIR", ""),
        )
    
    @property
    def is_configured(self) -> bool:
        """Check if image generation is configured."""
        return bool(self.openai_api_key)


@dataclass
class GeneratedImage:
    """Result of image generation."""
    success: bool
    file_path: Optional[str] = None
    url: Optional[str] = None
    revised_prompt: Optional[str] = None
    error_message: Optional[str] = None


class ImageGenerator:
    """
    AI Image Generator using OpenAI DALL-E.
    
    This class handles:
    - Generating images from text prompts using DALL-E 3
    - Downloading generated images to local files
    - Managing output directory for generated images
    """
    
    def __init__(self, config: Optional[ImageGenConfig] = None):
        """
        Initialize the image generator.
        
        Args:
            config: Image generation configuration. If None, loads from environment.
        """
        self.config = config or ImageGenConfig.from_env()
        
        if not self.config.is_configured:
            raise ValueError("OpenAI API key is required for image generation")
        
        self.client = OpenAI(api_key=self.config.openai_api_key)
        
        # Set up output directory
        if self.config.output_dir:
            self.output_dir = Path(self.config.output_dir)
            self.output_dir.mkdir(parents=True, exist_ok=True)
        else:
            self.output_dir = Path(tempfile.gettempdir()) / "social_agent_images"
            self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate(
        self,
        prompt: str,
        size: Optional[str] = None,
        quality: Optional[str] = None,
        style: Optional[str] = None,
        filename: Optional[str] = None,
    ) -> GeneratedImage:
        """
        Generate an image from a text prompt using DALL-E 3.
        
        Args:
            prompt: Text description of the image to generate
            size: Image size (1024x1024, 1792x1024, or 1024x1792)
            quality: Image quality ("standard" or "hd")
            style: Image style ("natural" or "vivid")
            filename: Optional custom filename (without extension)
            
        Returns:
            GeneratedImage with file path and metadata
        """
        try:
            # Use defaults if not specified
            size = size or self.config.default_size
            quality = quality or self.config.default_quality
            style = style or self.config.default_style
            
            # Generate image using DALL-E 3
            response = self.client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size=size,
                quality=quality,
                style=style,
                n=1,
            )
            
            # Get the image URL and revised prompt
            image_data = response.data[0]
            image_url = image_data.url
            revised_prompt = image_data.revised_prompt
            
            # Download the image
            file_path = self._download_image(image_url, filename)
            
            return GeneratedImage(
                success=True,
                file_path=str(file_path),
                url=image_url,
                revised_prompt=revised_prompt,
            )
            
        except Exception as e:
            return GeneratedImage(
                success=False,
                error_message=f"Image generation failed: {str(e)}",
            )
    
    def _download_image(self, url: str, filename: Optional[str] = None) -> Path:
        """
        Download an image from a URL to local storage.
        
        Args:
            url: URL of the image to download
            filename: Optional custom filename (without extension)
            
        Returns:
            Path to the downloaded image file
        """
        # Generate filename if not provided
        if not filename:
            import uuid
            filename = f"generated_{uuid.uuid4().hex[:8]}"
        
        # Download the image
        with httpx.Client() as client:
            response = client.get(url)
            response.raise_for_status()
            
            # Determine file extension from content type
            content_type = response.headers.get("content-type", "image/png")
            if "jpeg" in content_type or "jpg" in content_type:
                ext = ".jpg"
            elif "png" in content_type:
                ext = ".png"
            elif "webp" in content_type:
                ext = ".webp"
            else:
                ext = ".png"
            
            # Save the image
            file_path = self.output_dir / f"{filename}{ext}"
            file_path.write_bytes(response.content)
            
            return file_path
    
    def generate_from_content(
        self,
        content: str,
        context: Optional[str] = None,
        style: Optional[str] = None,
    ) -> GeneratedImage:
        """
        Generate an image based on social media post content.
        
        This method creates a suitable image prompt from the post content
        and generates an image that would complement the post.
        
        Args:
            content: The social media post content
            context: Optional additional context (e.g., "Instagram post about technology")
            style: Image style preference
            
        Returns:
            GeneratedImage with file path and metadata
        """
        # Create a prompt that will generate a suitable image for the post
        prompt = self._create_image_prompt(content, context)
        
        return self.generate(prompt=prompt, style=style)
    
    def _create_image_prompt(self, content: str, context: Optional[str] = None) -> str:
        """
        Create an image generation prompt from post content.
        
        Args:
            content: The social media post content
            context: Optional additional context
            
        Returns:
            A prompt suitable for image generation
        """
        # Extract key themes from the content
        # This is a simple approach - could be enhanced with LLM
        base_prompt = f"""Create a visually appealing, professional image that would complement this social media post:

"{content[:500]}"

The image should:
- Be eye-catching and suitable for social media
- Not contain any text or words
- Have a clean, modern aesthetic
- Be appropriate for professional audiences
"""
        
        if context:
            base_prompt += f"\nAdditional context: {context}"
        
        return base_prompt


def create_image_for_post(
    content: str,
    prompt: Optional[str] = None,
    style: Optional[str] = None,
) -> Optional[str]:
    """
    Convenience function to generate an image for a social media post.
    
    Args:
        content: The social media post content
        prompt: Optional custom image prompt (if not provided, generates from content)
        style: Image style preference ("natural" or "vivid")
        
    Returns:
        Path to the generated image file, or None if generation failed
    """
    try:
        generator = ImageGenerator()
        
        if prompt:
            result = generator.generate(prompt=prompt, style=style)
        else:
            result = generator.generate_from_content(content=content, style=style)
        
        if result.success:
            return result.file_path
        else:
            print(f"Image generation failed: {result.error_message}")
            return None
            
    except Exception as e:
        print(f"Error creating image: {e}")
        return None
