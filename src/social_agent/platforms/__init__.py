"""
Social media platform clients initialization.
"""

from social_agent.platforms.twitter_client import TwitterClient
from social_agent.platforms.linkedin_client import LinkedInClient
from social_agent.platforms.facebook_client import FacebookClient
from social_agent.platforms.instagram_client import InstagramClient
from social_agent.platforms.base import BasePlatformClient

__all__ = [
    "BasePlatformClient",
    "TwitterClient",
    "LinkedInClient",
    "FacebookClient",
    "InstagramClient",
]
