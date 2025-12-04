"""
State definitions for the Social Media Agent using LangGraph.
"""

from enum import Enum
from typing import Annotated, Optional
from pydantic import BaseModel, Field
from langgraph.graph.message import add_messages


class Platform(str, Enum):
    """Supported social media platforms."""
    LINKEDIN = "linkedin"
    TWITTER = "twitter"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"


class PostRequest(BaseModel):
    """A request to create a social media post."""
    content: str = Field(..., description="The main content/text of the post")
    image_path: Optional[str] = Field(None, description="Optional path to an image file")
    video_path: Optional[str] = Field(None, description="Optional path to a video file")
    platforms: list[Platform] = Field(
        default_factory=lambda: list(Platform),
        description="Target platforms for the post"
    )
    hashtags: Optional[list[str]] = Field(None, description="Hashtags to include")
    schedule_time: Optional[str] = Field(None, description="Optional scheduled time for posting")
    
    # Research and generation options
    topic: Optional[str] = Field(None, description="Topic to research and create content about")
    generate_image: bool = Field(False, description="Whether to auto-generate an image")
    image_prompt: Optional[str] = Field(None, description="Custom prompt for image generation")
    image_style: Optional[str] = Field(None, description="Style for generated image (natural/vivid)")
    max_iterations: int = Field(2, description="Maximum refinement iterations for content")


class PostResult(BaseModel):
    """Result of posting to a single platform."""
    platform: Platform
    success: bool
    post_id: Optional[str] = None
    post_url: Optional[str] = None
    error_message: Optional[str] = None
    adapted_content: Optional[str] = None


class PlatformContent(BaseModel):
    """Content adapted for a specific platform."""
    platform: Platform
    content: str
    hashtags: list[str] = Field(default_factory=list)
    mentions: list[str] = Field(default_factory=list)
    character_count: int = 0


class AgentState(BaseModel):
    """
    The state of the Social Media Agent.
    
    This state is passed between nodes in the LangGraph workflow.
    """
    # Input
    original_request: Optional[PostRequest] = None
    
    # Messages for the LLM (for content optimization)
    messages: Annotated[list, add_messages] = Field(default_factory=list)
    
    # Content adapted for each platform
    platform_contents: dict[str, PlatformContent] = Field(default_factory=dict)
    
    # Results from posting to each platform
    results: list[PostResult] = Field(default_factory=list)
    
    # Workflow control
    current_step: str = "input"
    selected_platforms: list[Platform] = Field(default_factory=list)
    
    # Error tracking
    errors: list[str] = Field(default_factory=list)
    
    # Metadata
    total_platforms: int = 0
    completed_platforms: int = 0
    
    # Research and content generation
    research_results: list[dict] = Field(default_factory=list, description="Web search results")
    generated_content: Optional[str] = Field(None, description="AI-generated content from research")
    refinement_iteration: int = Field(0, description="Current refinement iteration")
    image_generation_prompt: Optional[str] = Field(None, description="Prompt used for image generation")
    generated_image_path: Optional[str] = Field(None, description="Path to AI-generated image")
    
    class Config:
        arbitrary_types_allowed = True
