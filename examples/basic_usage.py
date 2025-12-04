"""
Example usage of the Social Media Agent.

This script demonstrates how to use the Social Media Agent
to post content to multiple social media platforms.
"""

import asyncio
from social_agent import SocialMediaAgent
from social_agent.config import Config


def basic_example():
    """Basic example of posting to all platforms."""
    # Initialize the agent (loads config from .env)
    agent = SocialMediaAgent()
    
    # Check which platforms are configured
    print("Configured platforms:", agent.get_configured_platforms())
    
    # Post to all configured platforms
    results = agent.post(
        content="🚀 Exciting news! We just launched our new product. Check it out!",
        hashtags=["launch", "product", "innovation"],
    )
    
    # Check results
    for platform, result in results.items():
        if result.success:
            print(f"✅ {platform}: {result.post_url}")
        else:
            print(f"❌ {platform}: {result.error_message}")


def targeted_example():
    """Example of posting to specific platforms."""
    agent = SocialMediaAgent()
    
    # Post only to Twitter and LinkedIn
    results = agent.post(
        content="Just published a new article on AI and automation. Link in bio!",
        platforms=["twitter", "linkedin"],
        hashtags=["AI", "automation", "tech"],
    )
    
    for platform, result in results.items():
        print(f"{platform}: {'Success' if result.success else 'Failed'}")


def with_media_example():
    """Example of posting with an image."""
    agent = SocialMediaAgent()
    
    # Post with an image
    results = agent.post(
        content="Beautiful sunset at the beach today! 🌅",
        image_path="/path/to/sunset.jpg",  # Replace with actual path
        platforms=["instagram", "facebook"],
        hashtags=["sunset", "beach", "nature"],
    )
    
    for platform, result in results.items():
        print(f"{platform}: {result}")


async def async_example():
    """Example of async posting."""
    agent = SocialMediaAgent()
    
    # Post asynchronously
    results = await agent.apost(
        content="Async posting works great for high-performance applications!",
        platforms=["twitter"],
    )
    
    for platform, result in results.items():
        print(f"{platform}: {result.post_url if result.success else result.error_message}")


def custom_config_example():
    """Example with custom configuration."""
    from social_agent.config import TwitterConfig, LLMConfig
    
    # Create custom config
    config = Config(
        twitter=TwitterConfig(
            api_key="your_api_key",
            api_secret="your_api_secret",
            access_token="your_access_token",
            access_token_secret="your_access_token_secret",
        ),
        llm=LLMConfig(
            provider="openai",
            openai_api_key="your_openai_key",
            model="gpt-4o",
            temperature=0.7,
        ),
    )
    
    # Initialize agent with custom config
    agent = SocialMediaAgent(config)
    
    # Post
    results = agent.post(
        content="Using custom configuration!",
        platforms=["twitter"],
    )
    
    print(results)


def visualize_workflow():
    """Example of visualizing the agent workflow."""
    agent = SocialMediaAgent()
    
    # Get Mermaid diagram of the workflow
    mermaid_diagram = agent.visualize_graph()
    print("Workflow Graph (Mermaid):")
    print(mermaid_diagram)


if __name__ == "__main__":
    print("=" * 50)
    print("Social Media Agent Examples")
    print("=" * 50)
    
    # Run basic example
    print("\n1. Basic Example:")
    try:
        basic_example()
    except Exception as e:
        print(f"Error: {e}")
    
    # Run async example
    print("\n2. Async Example:")
    try:
        asyncio.run(async_example())
    except Exception as e:
        print(f"Error: {e}")
    
    # Visualize workflow
    print("\n3. Workflow Visualization:")
    try:
        visualize_workflow()
    except Exception as e:
        print(f"Error: {e}")
