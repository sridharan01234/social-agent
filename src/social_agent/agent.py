"""
LangGraph-based Social Media Agent.

This module contains the main agent implementation using LangGraph
for orchestrating multi-platform social media posting.
"""

import asyncio
from typing import Literal, Optional, Any
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from social_agent.state import (
    AgentState,
    PostRequest,
    PostResult,
    Platform,
    PlatformContent,
)
from social_agent.config import Config
from social_agent.platforms import (
    TwitterClient,
    LinkedInClient,
    FacebookClient,
    InstagramClient,
)
from social_agent.tools import SOCIAL_MEDIA_TOOLS


# Platform-specific prompts for content optimization
PLATFORM_PROMPTS = {
    Platform.TWITTER: """Optimize this content for Twitter/X:
- Maximum 280 characters
- Use engaging, concise language
- Include relevant hashtags (2-3 max)
- Make it shareable and punchy
- Use emojis sparingly but effectively""",

    Platform.LINKEDIN: """Optimize this content for LinkedIn:
- Professional tone
- Can be longer (up to 3000 characters)
- Focus on business value and insights
- Use appropriate professional hashtags
- Include a call to action if relevant""",

    Platform.FACEBOOK: """Optimize this content for Facebook:
- Conversational and engaging tone
- Can include more context and detail
- Encourage comments and shares
- Use relevant hashtags (3-5)
- Consider adding a question to boost engagement""",

    Platform.INSTAGRAM: """Optimize this content for Instagram:
- Caption should be engaging (up to 2200 characters)
- Front-load the most important message
- Use relevant hashtags (5-10)
- Include emojis for visual appeal
- Add a call to action""",
}


class SocialMediaAgent:
    """
    LangGraph-based agent for posting to multiple social media platforms.
    
    This agent uses a workflow graph to:
    1. Process and validate the input request
    2. Optimize content for each target platform using an LLM
    3. Post to each platform in parallel
    4. Aggregate and return results
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize the Social Media Agent.
        
        Args:
            config: Configuration object. If None, loads from environment.
        """
        self.config = config or Config.from_env()
        self._init_llm()
        self._init_platform_clients()
        self._build_graph()
    
    def _init_llm(self):
        """Initialize the LLM for content optimization."""
        if self.config.llm.provider == "openai":
            self.llm = ChatOpenAI(
                model=self.config.llm.model,
                temperature=self.config.llm.temperature,
                api_key=self.config.llm.openai_api_key,
            )
        elif self.config.llm.provider == "anthropic":
            self.llm = ChatAnthropic(
                model=self.config.llm.model,
                temperature=self.config.llm.temperature,
                api_key=self.config.llm.anthropic_api_key,
            )
        else:
            # Default to OpenAI
            self.llm = ChatOpenAI(
                model="gpt-4o",
                temperature=0.7,
            )
    
    def _init_platform_clients(self):
        """Initialize platform-specific API clients."""
        self.clients = {}
        
        if self.config.twitter.is_configured:
            try:
                self.clients[Platform.TWITTER] = TwitterClient(self.config.twitter)
            except Exception as e:
                print(f"⚠️ Failed to initialize Twitter client: {e}")
        
        if self.config.linkedin.is_configured:
            try:
                self.clients[Platform.LINKEDIN] = LinkedInClient(self.config.linkedin)
            except Exception as e:
                print(f"⚠️ Failed to initialize LinkedIn client: {e}")
        
        if self.config.facebook.is_configured:
            try:
                self.clients[Platform.FACEBOOK] = FacebookClient(self.config.facebook)
            except Exception as e:
                print(f"⚠️ Failed to initialize Facebook client: {e}")
        
        if self.config.instagram.is_configured:
            try:
                self.clients[Platform.INSTAGRAM] = InstagramClient(self.config.instagram)
            except Exception as e:
                print(f"⚠️ Failed to initialize Instagram client: {e}")
    
    def _build_graph(self):
        """Build the LangGraph workflow."""
        # Create the state graph
        builder = StateGraph(AgentState)
        
        # Add nodes
        builder.add_node("process_input", self._process_input)
        builder.add_node("optimize_content", self._optimize_content)
        builder.add_node("post_to_platforms", self._post_to_platforms)
        builder.add_node("aggregate_results", self._aggregate_results)
        
        # Define the workflow edges
        builder.add_edge(START, "process_input")
        builder.add_edge("process_input", "optimize_content")
        builder.add_edge("optimize_content", "post_to_platforms")
        builder.add_edge("post_to_platforms", "aggregate_results")
        builder.add_edge("aggregate_results", END)
        
        # Compile the graph with memory for checkpointing
        self.memory = MemorySaver()
        self.graph = builder.compile(checkpointer=self.memory)
    
    def _process_input(self, state: AgentState) -> dict:
        """
        Process and validate the input request.
        
        This node:
        - Validates the post request
        - Filters platforms to only those that are configured
        - Sets up the workflow state
        """
        request = state.original_request
        if not request:
            return {
                "errors": ["No post request provided"],
                "current_step": "error",
            }
        
        # Filter to only configured platforms
        available_platforms = list(self.clients.keys())
        selected_platforms = [
            p for p in request.platforms
            if p in available_platforms
        ]
        
        if not selected_platforms:
            return {
                "errors": [f"No configured platforms available. Configured: {available_platforms}"],
                "current_step": "error",
            }
        
        return {
            "selected_platforms": selected_platforms,
            "total_platforms": len(selected_platforms),
            "current_step": "optimize",
            "messages": [
                SystemMessage(content="You are a social media content optimizer."),
                HumanMessage(content=f"Original content to optimize:\n\n{request.content}"),
            ],
        }
    
    def _optimize_content(self, state: AgentState) -> dict:
        """
        Optimize content for each target platform using the LLM.
        
        This node uses the LLM to adapt the content for each platform's
        best practices and character limits.
        """
        request = state.original_request
        platform_contents = {}
        
        for platform in state.selected_platforms:
            prompt = PLATFORM_PROMPTS.get(platform, "Optimize this content for social media.")
            
            messages = [
                SystemMessage(content="You are an expert social media content writer."),
                HumanMessage(content=f"""
{prompt}

Original content:
{request.content}

Hashtags to consider: {request.hashtags or []}

Return ONLY the optimized content text, nothing else.
"""),
            ]
            
            try:
                response = self.llm.invoke(messages)
                optimized_content = response.content.strip()
            except Exception as e:
                # Fall back to original content on error
                optimized_content = request.content
            
            # Extract hashtags from optimized content
            hashtags = [
                word[1:] for word in optimized_content.split()
                if word.startswith("#")
            ]
            
            platform_contents[platform.value] = PlatformContent(
                platform=platform,
                content=optimized_content,
                hashtags=hashtags,
                character_count=len(optimized_content),
            )
        
        return {
            "platform_contents": platform_contents,
            "current_step": "post",
        }
    
    def _post_to_platforms(self, state: AgentState) -> dict:
        """
        Post content to all selected platforms.
        
        This node posts the optimized content to each platform
        and collects the results. Uses generated image if available.
        """
        request = state.original_request
        results = []
        
        # Determine image path: use provided, generated, or None
        image_path = request.image_path or state.generated_image_path
        
        for platform in state.selected_platforms:
            platform_content = state.platform_contents.get(platform.value)
            if not platform_content:
                results.append(PostResult(
                    platform=platform,
                    success=False,
                    error_message="No optimized content available",
                ))
                continue
            
            client = self.clients.get(platform)
            if not client:
                results.append(PostResult(
                    platform=platform,
                    success=False,
                    error_message="Platform client not configured",
                ))
                continue
            
            # Post to the platform
            result = client.post(
                content=platform_content.content,
                image_path=image_path,
                video_path=request.video_path,
            )
            results.append(result)
        
        return {
            "results": results,
            "completed_platforms": len(results),
            "current_step": "aggregate",
        }
    
    def _aggregate_results(self, state: AgentState) -> dict:
        """
        Aggregate and summarize the results.
        
        This node creates a summary of all posting results.
        """
        successful = [r for r in state.results if r.success]
        failed = [r for r in state.results if not r.success]
        
        summary_message = f"""
Posting Summary:
- Total platforms: {state.total_platforms}
- Successful: {len(successful)}
- Failed: {len(failed)}

Results:
"""
        for result in state.results:
            status = "✓" if result.success else "✗"
            summary_message += f"  {status} {result.platform.value}: "
            if result.success:
                summary_message += f"{result.post_url}"
            else:
                summary_message += f"Error - {result.error_message}"
            summary_message += "\n"
        
        return {
            "current_step": "complete",
            "messages": state.messages + [AIMessage(content=summary_message)],
        }
    
    def post(
        self,
        content: str,
        platforms: Optional[list[str]] = None,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
        hashtags: Optional[list[str]] = None,
    ) -> dict[str, PostResult]:
        """
        Post content to social media platforms.
        
        Args:
            content: The main content/text to post
            platforms: List of platform names (default: all configured)
            image_path: Optional path to an image file
            video_path: Optional path to a video file
            hashtags: Optional list of hashtags
            
        Returns:
            Dictionary mapping platform names to PostResult objects
        """
        # Convert platform strings to Platform enums
        if platforms:
            platform_enums = [Platform(p.lower()) for p in platforms]
        else:
            platform_enums = list(Platform)
        
        # Create the post request
        request = PostRequest(
            content=content,
            platforms=platform_enums,
            image_path=image_path,
            video_path=video_path,
            hashtags=hashtags,
        )
        
        # Create initial state
        initial_state = AgentState(original_request=request)
        
        # Run the graph
        config = {"configurable": {"thread_id": "main"}}
        final_state = self.graph.invoke(initial_state, config)
        
        # Return results as a dictionary
        return {r.platform.value: r for r in final_state.get("results", [])}
    
    async def apost(
        self,
        content: str,
        platforms: Optional[list[str]] = None,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
        hashtags: Optional[list[str]] = None,
    ) -> dict[str, PostResult]:
        """Async version of post."""
        # Convert platform strings to Platform enums
        if platforms:
            platform_enums = [Platform(p.lower()) for p in platforms]
        else:
            platform_enums = list(Platform)
        
        request = PostRequest(
            content=content,
            platforms=platform_enums,
            image_path=image_path,
            video_path=video_path,
            hashtags=hashtags,
        )
        
        initial_state = AgentState(original_request=request)
        config = {"configurable": {"thread_id": "async-main"}}
        
        final_state = await self.graph.ainvoke(initial_state, config)
        
        return {r.platform.value: r for r in final_state.get("results", [])}
    
    def get_configured_platforms(self) -> list[str]:
        """Return list of configured platform names."""
        return [p.value for p in self.clients.keys()]
    
    def visualize_graph(self) -> str:
        """Get a Mermaid diagram of the workflow graph."""
        return self.graph.get_graph().draw_mermaid()
