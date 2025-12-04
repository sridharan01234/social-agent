"""
Unit tests for platform clients.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock

from social_agent.state import Platform, PostResult
from social_agent.config import TwitterConfig, LinkedInConfig, FacebookConfig, InstagramConfig


class TestTwitterClient:
    """Tests for TwitterClient."""
    
    def test_max_characters(self):
        """Test Twitter character limit."""
        from social_agent.platforms.twitter_client import TwitterClient
        assert TwitterClient.max_characters == 280
    
    def test_validate_content_within_limit(self):
        """Test content validation within limit."""
        from social_agent.platforms.base import BasePlatformClient
        
        # Create a mock client
        class MockClient(BasePlatformClient):
            platform = Platform.TWITTER
            max_characters = 280
            
            def post(self, *args, **kwargs):
                pass
            
            async def apost(self, *args, **kwargs):
                pass
        
        client = MockClient()
        is_valid, error = client.validate_content("Short tweet")
        assert is_valid is True
        assert error == ""
    
    def test_validate_content_exceeds_limit(self):
        """Test content validation exceeding limit."""
        from social_agent.platforms.base import BasePlatformClient
        
        class MockClient(BasePlatformClient):
            platform = Platform.TWITTER
            max_characters = 280
            
            def post(self, *args, **kwargs):
                pass
            
            async def apost(self, *args, **kwargs):
                pass
        
        client = MockClient()
        long_content = "x" * 300
        is_valid, error = client.validate_content(long_content)
        assert is_valid is False
        assert "280" in error
    
    def test_truncate_content(self):
        """Test content truncation."""
        from social_agent.platforms.base import BasePlatformClient
        
        class MockClient(BasePlatformClient):
            platform = Platform.TWITTER
            max_characters = 20
            
            def post(self, *args, **kwargs):
                pass
            
            async def apost(self, *args, **kwargs):
                pass
        
        client = MockClient()
        truncated = client.truncate_content("This is a very long message that exceeds the limit")
        assert len(truncated) == 20
        assert truncated.endswith("...")


class TestLinkedInClient:
    """Tests for LinkedInClient."""
    
    def test_max_characters(self):
        """Test LinkedIn character limit."""
        from social_agent.platforms.linkedin_client import LinkedInClient
        assert LinkedInClient.max_characters == 3000


class TestFacebookClient:
    """Tests for FacebookClient."""
    
    def test_max_characters(self):
        """Test Facebook character limit."""
        from social_agent.platforms.facebook_client import FacebookClient
        assert FacebookClient.max_characters == 63206


class TestInstagramClient:
    """Tests for InstagramClient."""
    
    def test_max_characters(self):
        """Test Instagram character limit."""
        from social_agent.platforms.instagram_client import InstagramClient
        assert InstagramClient.max_characters == 2200
