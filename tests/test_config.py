"""
Unit tests for the config module.
"""

import os
import pytest
from social_agent.config import (
    Config,
    TwitterConfig,
    LinkedInConfig,
    FacebookConfig,
    InstagramConfig,
    LLMConfig,
)


class TestTwitterConfig:
    """Tests for TwitterConfig."""
    
    def test_is_configured_false(self):
        """Test unconfigured Twitter."""
        config = TwitterConfig()
        assert config.is_configured is False
    
    def test_is_configured_true(self):
        """Test configured Twitter."""
        config = TwitterConfig(
            api_key="key",
            api_secret="secret",
            access_token="token",
            access_token_secret="token_secret",
        )
        assert config.is_configured is True


class TestLinkedInConfig:
    """Tests for LinkedInConfig."""
    
    def test_is_configured_false(self):
        """Test unconfigured LinkedIn."""
        config = LinkedInConfig()
        assert config.is_configured is False
    
    def test_is_configured_true(self):
        """Test configured LinkedIn."""
        config = LinkedInConfig(
            access_token="token",
            person_urn="urn:li:person:123",
        )
        assert config.is_configured is True


class TestFacebookConfig:
    """Tests for FacebookConfig."""
    
    def test_is_configured_false(self):
        """Test unconfigured Facebook."""
        config = FacebookConfig()
        assert config.is_configured is False
    
    def test_is_configured_true(self):
        """Test configured Facebook."""
        config = FacebookConfig(
            access_token="token",
            page_id="12345",
        )
        assert config.is_configured is True


class TestInstagramConfig:
    """Tests for InstagramConfig."""
    
    def test_is_configured_graph_api_false(self):
        """Test unconfigured Instagram Graph API."""
        config = InstagramConfig(use_graph_api=True)
        assert config.is_configured is False
    
    def test_is_configured_graph_api_true(self):
        """Test configured Instagram Graph API."""
        config = InstagramConfig(
            business_account_id="123",
            access_token="token",
            use_graph_api=True,
        )
        assert config.is_configured is True
    
    def test_is_configured_instagrapi_false(self):
        """Test unconfigured Instagrapi."""
        config = InstagramConfig(use_graph_api=False)
        assert config.is_configured is False
    
    def test_is_configured_instagrapi_true(self):
        """Test configured Instagrapi."""
        config = InstagramConfig(
            username="user",
            password="pass",
            use_graph_api=False,
        )
        assert config.is_configured is True


class TestLLMConfig:
    """Tests for LLMConfig."""
    
    def test_default_provider(self):
        """Test default LLM provider."""
        config = LLMConfig()
        assert config.provider == "openai"
    
    def test_is_configured_openai(self):
        """Test OpenAI configuration."""
        config = LLMConfig(
            provider="openai",
            openai_api_key="sk-xxx",
        )
        assert config.is_configured is True
    
    def test_is_configured_anthropic(self):
        """Test Anthropic configuration."""
        config = LLMConfig(
            provider="anthropic",
            anthropic_api_key="sk-xxx",
        )
        assert config.is_configured is True


class TestConfig:
    """Tests for the main Config class."""
    
    def test_get_configured_platforms_empty(self):
        """Test with no configured platforms."""
        config = Config()
        assert config.get_configured_platforms() == []
    
    def test_get_configured_platforms(self):
        """Test with some configured platforms."""
        config = Config(
            twitter=TwitterConfig(
                api_key="key",
                api_secret="secret",
                access_token="token",
                access_token_secret="token_secret",
            ),
            linkedin=LinkedInConfig(
                access_token="token",
                person_urn="urn:li:person:123",
            ),
        )
        platforms = config.get_configured_platforms()
        assert "twitter" in platforms
        assert "linkedin" in platforms
        assert "facebook" not in platforms
