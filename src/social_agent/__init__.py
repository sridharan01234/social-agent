"""
Social Media Agent - A LangGraph-based agent for multi-platform social media posting.
"""

from social_agent.agent import SocialMediaAgent
from social_agent.state import AgentState, PostRequest, PostResult, Platform
from social_agent.research_agent import ResearchAgent
from social_agent.image_generator import ImageGenerator, create_image_for_post

__version__ = "0.1.0"

__all__ = [
    "SocialMediaAgent",
    "AgentState",
    "PostRequest",
    "PostResult",
    "Platform",
    "ResearchAgent",
    "ImageGenerator",
    "create_image_for_post",
]
