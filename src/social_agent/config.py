"""
Configuration management for the Social Media Agent.
"""

import os
from dataclasses import dataclass, field
from typing import Optional
from dotenv import load_dotenv


@dataclass
class TwitterConfig:
    """Twitter/X API configuration."""
    api_key: str = ""
    api_secret: str = ""
    access_token: str = ""
    access_token_secret: str = ""
    bearer_token: str = ""
    
    @property
    def is_configured(self) -> bool:
        return all([
            self.api_key,
            self.api_secret,
            self.access_token,
            self.access_token_secret
        ])


@dataclass
class LinkedInConfig:
    """LinkedIn API configuration."""
    client_id: str = ""
    client_secret: str = ""
    access_token: str = ""
    person_urn: str = ""  # e.g., urn:li:person:xxxxx
    
    @property
    def is_configured(self) -> bool:
        return all([self.access_token, self.person_urn])


@dataclass
class FacebookConfig:
    """Facebook API configuration."""
    app_id: str = ""
    app_secret: str = ""
    access_token: str = ""  # Page access token
    page_id: str = ""
    
    @property
    def is_configured(self) -> bool:
        return all([self.access_token, self.page_id])


@dataclass
class InstagramConfig:
    """Instagram API configuration."""
    # For Instagram Graph API (Business Account)
    business_account_id: str = ""
    access_token: str = ""  # Same as Facebook access token
    
    # For Instagrapi (Personal Account - Unofficial)
    username: str = ""
    password: str = ""
    
    use_graph_api: bool = True  # If False, use instagrapi
    
    @property
    def is_configured(self) -> bool:
        if self.use_graph_api:
            return all([self.business_account_id, self.access_token])
        return all([self.username, self.password])


@dataclass
class LLMConfig:
    """LLM configuration for content optimization."""
    provider: str = "openai"  # "openai" or "anthropic"
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    model: str = "gpt-4o"
    temperature: float = 0.7
    
    @property
    def is_configured(self) -> bool:
        if self.provider == "openai":
            return bool(self.openai_api_key)
        elif self.provider == "anthropic":
            return bool(self.anthropic_api_key)
        return False


@dataclass
class Config:
    """Main configuration for the Social Media Agent."""
    twitter: TwitterConfig = field(default_factory=TwitterConfig)
    linkedin: LinkedInConfig = field(default_factory=LinkedInConfig)
    facebook: FacebookConfig = field(default_factory=FacebookConfig)
    instagram: InstagramConfig = field(default_factory=InstagramConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    
    @classmethod
    def from_env(cls, env_path: Optional[str] = None) -> "Config":
        """Load configuration from environment variables."""
        if env_path:
            load_dotenv(env_path)
        else:
            load_dotenv()
        
        return cls(
            twitter=TwitterConfig(
                api_key=os.getenv("TWITTER_API_KEY", ""),
                api_secret=os.getenv("TWITTER_API_SECRET", ""),
                access_token=os.getenv("TWITTER_ACCESS_TOKEN", ""),
                access_token_secret=os.getenv("TWITTER_ACCESS_TOKEN_SECRET", ""),
                bearer_token=os.getenv("TWITTER_BEARER_TOKEN", ""),
            ),
            linkedin=LinkedInConfig(
                client_id=os.getenv("LINKEDIN_CLIENT_ID", ""),
                client_secret=os.getenv("LINKEDIN_CLIENT_SECRET", ""),
                access_token=os.getenv("LINKEDIN_ACCESS_TOKEN", ""),
                person_urn=os.getenv("LINKEDIN_PERSON_URN", ""),
            ),
            facebook=FacebookConfig(
                app_id=os.getenv("FACEBOOK_APP_ID", ""),
                app_secret=os.getenv("FACEBOOK_APP_SECRET", ""),
                access_token=os.getenv("FACEBOOK_ACCESS_TOKEN", ""),
                page_id=os.getenv("FACEBOOK_PAGE_ID", ""),
            ),
            instagram=InstagramConfig(
                business_account_id=os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID", ""),
                access_token=os.getenv("FACEBOOK_ACCESS_TOKEN", ""),  # Same as Facebook
                username=os.getenv("INSTAGRAM_USERNAME", ""),
                password=os.getenv("INSTAGRAM_PASSWORD", ""),
                use_graph_api=os.getenv("INSTAGRAM_USE_GRAPH_API", "true").lower() == "true",
            ),
            llm=LLMConfig(
                provider=os.getenv("LLM_PROVIDER", "openai"),
                openai_api_key=os.getenv("OPENAI_API_KEY", ""),
                anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", ""),
                model=os.getenv("LLM_MODEL", "gpt-4o"),
                temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
            ),
        )
    
    def get_configured_platforms(self) -> list[str]:
        """Return list of platforms that are properly configured."""
        platforms = []
        if self.twitter.is_configured:
            platforms.append("twitter")
        if self.linkedin.is_configured:
            platforms.append("linkedin")
        if self.facebook.is_configured:
            platforms.append("facebook")
        if self.instagram.is_configured:
            platforms.append("instagram")
        return platforms
