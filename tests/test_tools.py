"""
Unit tests for the tools module.
"""

import pytest
from social_agent.tools import (
    optimize_content_for_platform,
    get_platform_character_limits,
    validate_post_content,
)


class TestOptimizeContent:
    """Tests for content optimization tool."""
    
    def test_optimize_with_hashtags(self):
        """Test adding hashtags to content."""
        result = optimize_content_for_platform.invoke({
            "content": "Hello world",
            "platform": "twitter",
            "hashtags": ["test", "hello"],
        })
        assert "#test" in result
        assert "#hello" in result
    
    def test_optimize_truncation(self):
        """Test content truncation for Twitter."""
        long_content = "x" * 300
        result = optimize_content_for_platform.invoke({
            "content": long_content,
            "platform": "twitter",
        })
        assert len(result) <= 280
        assert result.endswith("...")


class TestGetPlatformCharacterLimits:
    """Tests for character limits tool."""
    
    def test_get_limits(self):
        """Test getting character limits."""
        limits = get_platform_character_limits.invoke({})
        assert limits["twitter"] == 280
        assert limits["linkedin"] == 3000
        assert limits["facebook"] == 63206
        assert limits["instagram"] == 2200


class TestValidatePostContent:
    """Tests for content validation tool."""
    
    def test_valid_twitter_content(self):
        """Test valid Twitter content."""
        result = validate_post_content.invoke({
            "content": "Short tweet",
            "platform": "twitter",
        })
        assert result["is_valid"] is True
    
    def test_invalid_twitter_content(self):
        """Test invalid Twitter content (too long)."""
        result = validate_post_content.invoke({
            "content": "x" * 300,
            "platform": "twitter",
        })
        assert result["is_valid"] is False
        assert "280" in result["error"]
    
    def test_unknown_platform(self):
        """Test validation with unknown platform."""
        result = validate_post_content.invoke({
            "content": "Test",
            "platform": "unknown",
        })
        assert result["is_valid"] is False
        assert "Unknown platform" in result["error"]
