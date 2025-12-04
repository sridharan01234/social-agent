"""
Advanced example: Creating a content generation and posting pipeline.

This example shows how to:
1. Generate content ideas using LLM
2. Create platform-specific content
3. Schedule and post content
4. Handle responses and engagement
"""

import asyncio
from datetime import datetime
from typing import Optional

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from social_agent import SocialMediaAgent
from social_agent.config import Config
from social_agent.state import Platform


class ContentPipeline:
    """A content generation and posting pipeline."""
    
    def __init__(self, agent: Optional[SocialMediaAgent] = None):
        """Initialize the pipeline."""
        self.agent = agent or SocialMediaAgent()
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.8)
    
    async def generate_content_ideas(
        self,
        topic: str,
        count: int = 5,
    ) -> list[str]:
        """Generate content ideas for a topic."""
        messages = [
            SystemMessage(content="""You are a creative social media content strategist.
Generate engaging content ideas that would perform well on social media.
Focus on ideas that are:
- Engaging and shareable
- Relevant to the topic
- Suitable for multiple platforms
Return only the content ideas, one per line."""),
            HumanMessage(content=f"Generate {count} content ideas about: {topic}"),
        ]
        
        response = await self.llm.ainvoke(messages)
        ideas = response.content.strip().split("\n")
        return [idea.strip() for idea in ideas if idea.strip()]
    
    async def create_post_content(
        self,
        idea: str,
        tone: str = "professional",
    ) -> str:
        """Create full post content from an idea."""
        messages = [
            SystemMessage(content=f"""You are a social media content writer.
Create engaging post content in a {tone} tone.
The content should be suitable for LinkedIn, Twitter, and Facebook.
Keep it under 200 characters for flexibility across platforms."""),
            HumanMessage(content=f"Create a post based on this idea: {idea}"),
        ]
        
        response = await self.llm.ainvoke(messages)
        return response.content.strip()
    
    async def generate_hashtags(
        self,
        content: str,
        count: int = 5,
    ) -> list[str]:
        """Generate relevant hashtags for content."""
        messages = [
            SystemMessage(content="""You are a social media expert.
Generate relevant hashtags for the given content.
Return only the hashtags, space-separated, without the # symbol."""),
            HumanMessage(content=f"Generate {count} hashtags for: {content}"),
        ]
        
        response = await self.llm.ainvoke(messages)
        hashtags = response.content.strip().replace("#", "").split()
        return hashtags[:count]
    
    async def run_pipeline(
        self,
        topic: str,
        platforms: Optional[list[str]] = None,
        post_count: int = 1,
    ) -> list[dict]:
        """Run the full content pipeline."""
        results = []
        
        # Generate content ideas
        print(f"🧠 Generating content ideas for: {topic}")
        ideas = await self.generate_content_ideas(topic, count=post_count)
        
        for i, idea in enumerate(ideas, 1):
            print(f"\n📝 Processing idea {i}/{len(ideas)}: {idea[:50]}...")
            
            # Create post content
            content = await self.create_post_content(idea)
            print(f"   Content: {content[:100]}...")
            
            # Generate hashtags
            hashtags = await self.generate_hashtags(content)
            print(f"   Hashtags: {hashtags}")
            
            # Post to platforms
            print(f"   🚀 Posting to platforms...")
            post_results = await self.agent.apost(
                content=content,
                platforms=platforms,
                hashtags=hashtags,
            )
            
            result = {
                "idea": idea,
                "content": content,
                "hashtags": hashtags,
                "results": post_results,
                "timestamp": datetime.now().isoformat(),
            }
            results.append(result)
            
            # Print results
            for platform, pr in post_results.items():
                status = "✅" if pr.success else "❌"
                print(f"   {status} {platform}: {pr.post_url or pr.error_message}")
        
        return results


async def main():
    """Run the content pipeline example."""
    print("=" * 60)
    print("ADVANCED CONTENT PIPELINE EXAMPLE")
    print("=" * 60)
    
    # Initialize the pipeline
    pipeline = ContentPipeline()
    
    # Check configured platforms
    print(f"\nConfigured platforms: {pipeline.agent.get_configured_platforms()}")
    
    # Run the pipeline
    results = await pipeline.run_pipeline(
        topic="artificial intelligence and productivity",
        platforms=["twitter", "linkedin"],  # Specify platforms or None for all
        post_count=2,  # Number of posts to generate
    )
    
    # Summary
    print("\n" + "=" * 60)
    print("PIPELINE SUMMARY")
    print("=" * 60)
    
    total_posts = len(results)
    successful = sum(
        1 for r in results
        for pr in r["results"].values()
        if pr.success
    )
    
    print(f"Total content pieces: {total_posts}")
    print(f"Successful posts: {successful}")
    
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result['idea'][:50]}...")
        print(f"   Hashtags: #{' #'.join(result['hashtags'])}")
        for platform, pr in result["results"].items():
            status = "✓" if pr.success else "✗"
            print(f"   [{status}] {platform}")


if __name__ == "__main__":
    asyncio.run(main())
