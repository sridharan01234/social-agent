"""
Unit tests for the state module.
"""

import pytest
from social_agent.state import (
    Platform,
    PostRequest,
    PostResult,
    PlatformContent,
    AgentState,
)


class TestPlatform:
    """Tests for the Platform enum."""
    
    def test_platform_values(self):
        """Test platform enum values."""
        assert Platform.LINKEDIN.value == "linkedin"
        assert Platform.TWITTER.value == "twitter"
        assert Platform.FACEBOOK.value == "facebook"
        assert Platform.INSTAGRAM.value == "instagram"
    
    def test_platform_from_string(self):
        """Test creating platform from string."""
        assert Platform("linkedin") == Platform.LINKEDIN
        assert Platform("twitter") == Platform.TWITTER


class TestPostRequest:
    """Tests for PostRequest model."""
    
    def test_basic_request(self):
        """Test creating a basic post request."""
        request = PostRequest(
            content="Hello world!",
            platforms=[Platform.TWITTER],
        )
        assert request.content == "Hello world!"
        assert Platform.TWITTER in request.platforms
    
    def test_request_with_media(self):
        """Test post request with media paths."""
        request = PostRequest(
            content="Check this out!",
            image_path="/path/to/image.jpg",
            platforms=[Platform.INSTAGRAM],
        )
        assert request.image_path == "/path/to/image.jpg"
    
    def test_request_with_hashtags(self):
        """Test post request with hashtags."""
        request = PostRequest(
            content="New product launch!",
            hashtags=["launch", "product", "new"],
            platforms=[Platform.LINKEDIN],
        )
        assert len(request.hashtags) == 3


class TestPostResult:
    """Tests for PostResult model."""
    
    def test_successful_result(self):
        """Test a successful post result."""
        result = PostResult(
            platform=Platform.TWITTER,
            success=True,
            post_id="12345",
            post_url="https://twitter.com/status/12345",
        )
        assert result.success is True
        assert result.post_id == "12345"
    
    def test_failed_result(self):
        """Test a failed post result."""
        result = PostResult(
            platform=Platform.FACEBOOK,
            success=False,
            error_message="API rate limit exceeded",
        )
        assert result.success is False
        assert "rate limit" in result.error_message


class TestPlatformContent:
    """Tests for PlatformContent model."""
    
    def test_platform_content(self):
        """Test platform-specific content."""
        content = PlatformContent(
            platform=Platform.TWITTER,
            content="This is a tweet! #test",
            hashtags=["test"],
            character_count=23,
        )
        assert content.platform == Platform.TWITTER
        assert content.character_count == 23


class TestAgentState:
    """Tests for AgentState model."""
    
    def test_initial_state(self):
        """Test creating initial agent state."""
        state = AgentState()
        assert state.current_step == "input"
        assert len(state.results) == 0
        assert len(state.errors) == 0
    
    def test_state_with_request(self):
        """Test state with a post request."""
        request = PostRequest(
            content="Test post",
            platforms=[Platform.TWITTER, Platform.LINKEDIN],
        )
        state = AgentState(original_request=request)
        assert state.original_request.content == "Test post"
