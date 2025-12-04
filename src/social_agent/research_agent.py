"""
Research Agent for generating social media content.

This module implements a LangGraph-based agent that:
1. Searches the web for information on a given topic
2. Generates engaging social media content based on research
3. Iteratively refines the content using LLM feedback
4. Creates an image prompt and generates an AI image
"""

import os
from typing import Optional, Literal
from dataclasses import dataclass

from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_tavily import TavilySearch
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field

from social_agent.state import AgentState, PostRequest, Platform
from social_agent.image_generator import ImageGenerator, GeneratedImage


@dataclass  
class ResearchConfig:
    """Configuration for the research agent."""
    tavily_api_key: str = ""
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o"
    max_search_results: int = 5
    max_refinement_iterations: int = 3
    
    @classmethod
    def from_env(cls) -> "ResearchConfig":
        """Load configuration from environment variables."""
        return cls(
            tavily_api_key=os.getenv("TAVILY_API_KEY", ""),
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", ""),
            llm_provider=os.getenv("LLM_PROVIDER", "openai"),
            llm_model=os.getenv("LLM_MODEL", "gpt-4o"),
            max_search_results=int(os.getenv("MAX_SEARCH_RESULTS", "5")),
            max_refinement_iterations=int(os.getenv("MAX_REFINEMENT_ITERATIONS", "3")),
        )
    
    @property
    def is_configured(self) -> bool:
        """Check if the research agent is properly configured."""
        has_llm = bool(self.openai_api_key or self.anthropic_api_key)
        has_search = bool(self.tavily_api_key)
        return has_llm and has_search


class ContentQuality(BaseModel):
    """Evaluation of content quality."""
    score: int = Field(description="Quality score from 1-10")
    is_good_enough: bool = Field(description="Whether the content meets quality standards")
    feedback: str = Field(description="Specific feedback for improvement")
    suggested_improvements: list[str] = Field(default_factory=list)


class ResearchAgent:
    """
    LangGraph-based agent for researching topics and generating social media content.
    
    Workflow:
    1. research_topic - Search web for information using Tavily
    2. generate_content - Create initial content based on research
    3. evaluate_content - Assess content quality
    4. refine_content - Improve content based on feedback (iterative)
    5. generate_image_prompt - Create a prompt for image generation
    6. generate_image - Generate an AI image using DALL-E
    """
    
    def __init__(self, config: Optional[ResearchConfig] = None):
        """
        Initialize the Research Agent.
        
        Args:
            config: Research agent configuration. If None, loads from environment.
        """
        self.config = config or ResearchConfig.from_env()
        self._init_llm()
        self._init_search()
        self._init_image_generator()
        self._build_graph()
    
    def _init_llm(self):
        """Initialize the LLM for content generation."""
        if self.config.llm_provider == "anthropic" and self.config.anthropic_api_key:
            self.llm = ChatAnthropic(
                model=self.config.llm_model,
                api_key=self.config.anthropic_api_key,
            )
        else:
            self.llm = ChatOpenAI(
                model=self.config.llm_model,
                api_key=self.config.openai_api_key,
            )
        
        # Create a structured output LLM for quality evaluation
        self.quality_evaluator = self.llm.with_structured_output(ContentQuality)
    
    def _init_search(self):
        """Initialize the Tavily search tool."""
        if self.config.tavily_api_key:
            self.search_tool = TavilySearch(
                max_results=self.config.max_search_results,
                api_key=self.config.tavily_api_key,
            )
        else:
            self.search_tool = None
    
    def _init_image_generator(self):
        """Initialize the image generator."""
        try:
            self.image_generator = ImageGenerator()
        except Exception:
            self.image_generator = None
    
    def _build_graph(self):
        """Build the LangGraph workflow for research and content generation."""
        builder = StateGraph(AgentState)
        
        # Add nodes
        builder.add_node("research_topic", self._research_topic)
        builder.add_node("generate_content", self._generate_content)
        builder.add_node("evaluate_content", self._evaluate_content)
        builder.add_node("refine_content", self._refine_content)
        builder.add_node("generate_image_prompt", self._generate_image_prompt)
        builder.add_node("generate_image", self._generate_image)
        
        # Define edges
        builder.add_edge(START, "research_topic")
        builder.add_edge("research_topic", "generate_content")
        builder.add_edge("generate_content", "evaluate_content")
        
        # Conditional edge: refine or proceed to image
        builder.add_conditional_edges(
            "evaluate_content",
            self._should_refine,
            {
                "refine": "refine_content",
                "proceed": "generate_image_prompt",
            }
        )
        
        builder.add_edge("refine_content", "evaluate_content")
        builder.add_edge("generate_image_prompt", "generate_image")
        builder.add_edge("generate_image", END)
        
        # Compile with memory for checkpointing
        self.memory = MemorySaver()
        self.graph = builder.compile(checkpointer=self.memory)
    
    def _research_topic(self, state: AgentState) -> dict:
        """
        Research the topic using web search.
        
        This node searches the web for relevant information about the topic.
        """
        request = state.original_request
        topic = request.topic or request.content
        
        print(f"🔍 Researching topic: {topic}")
        
        if not self.search_tool:
            return {
                "research_results": [],
                "errors": state.errors + ["Tavily search not configured"],
                "current_step": "generate",
            }
        
        try:
            # Search for information about the topic
            search_results = self.search_tool.invoke(topic)
            
            # Parse results
            results = []
            if isinstance(search_results, dict) and "results" in search_results:
                for result in search_results["results"]:
                    results.append({
                        "title": result.get("title", ""),
                        "content": result.get("content", ""),
                        "url": result.get("url", ""),
                    })
            elif isinstance(search_results, list):
                for result in search_results:
                    if isinstance(result, dict):
                        results.append({
                            "title": result.get("title", ""),
                            "content": result.get("content", ""),
                            "url": result.get("url", ""),
                        })
            
            print(f"📚 Found {len(results)} research results")
            
            return {
                "research_results": results,
                "current_step": "generate",
            }
            
        except Exception as e:
            print(f"⚠️ Research error: {e}")
            return {
                "research_results": [],
                "errors": state.errors + [f"Search failed: {str(e)}"],
                "current_step": "generate",
            }
    
    def _generate_content(self, state: AgentState) -> dict:
        """
        Generate social media content based on research.
        
        This node creates engaging content using the research results.
        """
        request = state.original_request
        topic = request.topic or request.content
        research = state.research_results
        
        print(f"✍️ Generating content for: {topic}")
        
        # Build research summary
        research_summary = ""
        if research:
            research_summary = "\n\n".join([
                f"**{r['title']}**\n{r['content'][:500]}"
                for r in research[:3]
            ])
        
        # Determine target platforms for context
        platforms_str = ", ".join([p.value for p in request.platforms])
        
        messages = [
            SystemMessage(content="""You are an expert social media content creator. 
Your job is to create engaging, informative, and shareable content for social media platforms.

Guidelines:
- Be concise but impactful
- Use engaging hooks to capture attention
- Include relevant insights from the research
- Make the content relatable and valuable
- Include appropriate hashtags
- Keep it professional but conversational
- Aim for content that encourages engagement (likes, comments, shares)"""),
            HumanMessage(content=f"""Create a compelling social media post about: {topic}

Target platforms: {platforms_str}

Research findings:
{research_summary if research_summary else "No research available - create content based on general knowledge."}

Requirements:
1. Create ONE unified post that works well across platforms
2. Keep it under 280 characters for Twitter compatibility (but can be expanded for other platforms)
3. Include 3-5 relevant hashtags
4. Make it engaging and shareable
5. Include a call-to-action if appropriate

Return ONLY the post content, nothing else.""")
        ]
        
        try:
            response = self.llm.invoke(messages)
            generated_content = response.content.strip()
            
            print(f"📝 Generated content ({len(generated_content)} chars)")
            
            return {
                "generated_content": generated_content,
                "refinement_iteration": 0,
                "current_step": "evaluate",
            }
            
        except Exception as e:
            print(f"⚠️ Content generation error: {e}")
            # Fall back to using the topic as content
            return {
                "generated_content": topic,
                "errors": state.errors + [f"Content generation failed: {str(e)}"],
                "current_step": "evaluate",
            }
    
    def _evaluate_content(self, state: AgentState) -> dict:
        """
        Evaluate the quality of generated content.
        
        This node assesses whether the content meets quality standards.
        """
        content = state.generated_content
        request = state.original_request
        
        print(f"🔎 Evaluating content quality (iteration {state.refinement_iteration + 1})")
        
        messages = [
            SystemMessage(content="""You are a social media content quality evaluator.
Assess the content based on:
1. Engagement potential (hook, call-to-action)
2. Clarity and conciseness
3. Relevance to the topic
4. Hashtag usage
5. Professional tone
6. Platform appropriateness

Be constructive with feedback. Score from 1-10 where:
- 1-4: Poor, needs major revision
- 5-6: Acceptable but could be improved
- 7-8: Good quality
- 9-10: Excellent, ready to post"""),
            HumanMessage(content=f"""Evaluate this social media post:

"{content}"

Topic: {request.topic or request.content}
Target platforms: {", ".join([p.value for p in request.platforms])}

Provide your evaluation.""")
        ]
        
        try:
            evaluation = self.quality_evaluator.invoke(messages)
            
            print(f"📊 Quality score: {evaluation.score}/10 - {'✅ Good' if evaluation.is_good_enough else '🔄 Needs work'}")
            
            # Store evaluation in messages for context
            eval_message = AIMessage(content=f"Evaluation: {evaluation.score}/10. {evaluation.feedback}")
            
            return {
                "messages": state.messages + [eval_message],
                "current_step": "refine" if not evaluation.is_good_enough else "image_prompt",
            }
            
        except Exception as e:
            print(f"⚠️ Evaluation error: {e}")
            # If evaluation fails, proceed with current content
            return {
                "current_step": "image_prompt",
            }
    
    def _should_refine(self, state: AgentState) -> Literal["refine", "proceed"]:
        """
        Determine whether to refine content or proceed to image generation.
        """
        request = state.original_request
        max_iterations = request.max_iterations or self.config.max_refinement_iterations
        
        if state.refinement_iteration >= max_iterations:
            print(f"⏭️ Max iterations ({max_iterations}) reached, proceeding")
            return "proceed"
        
        if state.current_step == "image_prompt":
            return "proceed"
        
        return "refine"
    
    def _refine_content(self, state: AgentState) -> dict:
        """
        Refine the content based on evaluation feedback.
        
        This node improves the content using the quality evaluation.
        """
        content = state.generated_content
        request = state.original_request
        
        # Get the latest evaluation message
        evaluation_feedback = ""
        for msg in reversed(state.messages):
            if isinstance(msg, AIMessage) and "Evaluation:" in msg.content:
                evaluation_feedback = msg.content
                break
        
        print(f"🔄 Refining content (iteration {state.refinement_iteration + 1})")
        
        messages = [
            SystemMessage(content="""You are an expert social media content editor.
Your job is to improve content based on feedback while maintaining the core message.

Guidelines:
- Address the specific feedback points
- Maintain the original topic and intent
- Keep the content engaging and shareable
- Preserve effective elements while improving weak areas"""),
            HumanMessage(content=f"""Improve this social media post based on the feedback:

Current content:
"{content}"

Feedback:
{evaluation_feedback}

Topic: {request.topic or request.content}

Provide the improved version ONLY, no explanations.""")
        ]
        
        try:
            response = self.llm.invoke(messages)
            refined_content = response.content.strip()
            
            print(f"✨ Refined content ({len(refined_content)} chars)")
            
            return {
                "generated_content": refined_content,
                "refinement_iteration": state.refinement_iteration + 1,
                "current_step": "evaluate",
            }
            
        except Exception as e:
            print(f"⚠️ Refinement error: {e}")
            return {
                "refinement_iteration": state.refinement_iteration + 1,
                "current_step": "evaluate",
            }
    
    def _generate_image_prompt(self, state: AgentState) -> dict:
        """
        Generate an image prompt based on the content.
        
        This node creates a DALL-E prompt that will produce an image
        complementing the social media post.
        """
        request = state.original_request
        
        # Skip if image generation not requested
        if not request.generate_image:
            print("⏭️ Image generation not requested, skipping")
            return {"current_step": "complete"}
        
        # Use custom prompt if provided
        if request.image_prompt:
            print(f"🖼️ Using custom image prompt")
            return {
                "image_generation_prompt": request.image_prompt,
                "current_step": "generate_image",
            }
        
        content = state.generated_content or request.content
        topic = request.topic or ""
        
        print(f"🎨 Generating image prompt")
        
        messages = [
            SystemMessage(content="""You are an expert at creating image prompts for DALL-E.
Your job is to create prompts that will generate visually appealing images for social media posts.

Guidelines:
- Create vivid, descriptive prompts
- Focus on visual elements, not text
- Specify style, lighting, composition
- Avoid asking for text in images
- Make it suitable for professional social media
- Keep prompts concise but detailed"""),
            HumanMessage(content=f"""Create a DALL-E image prompt for this social media post:

Post content: "{content}"
Topic: {topic}

The image should:
1. Be visually striking and shareable
2. Complement the post content
3. NOT contain any text or words
4. Be appropriate for professional audiences
5. Work well as a square image (for Instagram)

Return ONLY the image prompt, nothing else.""")
        ]
        
        try:
            response = self.llm.invoke(messages)
            image_prompt = response.content.strip()
            
            print(f"🖼️ Created image prompt: {image_prompt[:100]}...")
            
            return {
                "image_generation_prompt": image_prompt,
                "current_step": "generate_image",
            }
            
        except Exception as e:
            print(f"⚠️ Image prompt generation error: {e}")
            # Create a simple fallback prompt
            fallback_prompt = f"A professional, visually appealing image representing {topic or content[:100]}, modern aesthetic, high quality, suitable for social media"
            return {
                "image_generation_prompt": fallback_prompt,
                "current_step": "generate_image",
            }
    
    def _generate_image(self, state: AgentState) -> dict:
        """
        Generate an AI image using DALL-E.
        
        This node creates an image based on the generated prompt.
        """
        request = state.original_request
        prompt = state.image_generation_prompt
        
        if not prompt:
            print("⏭️ No image prompt, skipping generation")
            return {"current_step": "complete"}
        
        if not self.image_generator:
            print("⚠️ Image generator not available")
            return {
                "errors": state.errors + ["Image generator not configured"],
                "current_step": "complete",
            }
        
        print(f"🎨 Generating image with DALL-E...")
        
        try:
            result = self.image_generator.generate(
                prompt=prompt,
                style=request.image_style or "natural",
            )
            
            if result.success:
                print(f"✅ Image generated: {result.file_path}")
                return {
                    "generated_image_path": result.file_path,
                    "current_step": "complete",
                }
            else:
                print(f"⚠️ Image generation failed: {result.error_message}")
                return {
                    "errors": state.errors + [result.error_message or "Image generation failed"],
                    "current_step": "complete",
                }
                
        except Exception as e:
            print(f"⚠️ Image generation error: {e}")
            return {
                "errors": state.errors + [f"Image generation error: {str(e)}"],
                "current_step": "complete",
            }
    
    def research_and_create(
        self,
        topic: str,
        platforms: Optional[list[str]] = None,
        generate_image: bool = True,
        image_prompt: Optional[str] = None,
        image_style: Optional[str] = None,
        max_iterations: int = 2,
    ) -> AgentState:
        """
        Research a topic and create social media content.
        
        Args:
            topic: The topic to research and create content about
            platforms: Target platforms (default: all)
            generate_image: Whether to generate an AI image
            image_prompt: Custom prompt for image generation
            image_style: Style for the generated image
            max_iterations: Maximum refinement iterations
            
        Returns:
            Final AgentState with generated content and image
        """
        # Convert platform strings to enums
        if platforms:
            platform_enums = [Platform(p.lower()) for p in platforms]
        else:
            platform_enums = list(Platform)
        
        # Create the request
        request = PostRequest(
            content="",  # Will be generated
            topic=topic,
            platforms=platform_enums,
            generate_image=generate_image,
            image_prompt=image_prompt,
            image_style=image_style,
            max_iterations=max_iterations,
        )
        
        # Create initial state
        initial_state = AgentState(original_request=request)
        
        # Run the graph
        config = {"configurable": {"thread_id": "research-main"}}
        final_state = self.graph.invoke(initial_state, config)
        
        return final_state
    
    def visualize_graph(self) -> str:
        """Get a Mermaid diagram of the research workflow graph."""
        return self.graph.get_graph().draw_mermaid()


def research_and_generate(
    topic: str,
    platforms: Optional[list[str]] = None,
    generate_image: bool = True,
    max_iterations: int = 2,
) -> tuple[str, Optional[str]]:
    """
    Convenience function to research a topic and generate content with image.
    
    Args:
        topic: The topic to research
        platforms: Target platforms
        generate_image: Whether to generate an image
        max_iterations: Maximum refinement iterations
        
    Returns:
        Tuple of (generated_content, image_path or None)
    """
    agent = ResearchAgent()
    result = agent.research_and_create(
        topic=topic,
        platforms=platforms,
        generate_image=generate_image,
        max_iterations=max_iterations,
    )
    
    return (
        result.generated_content or "",
        result.generated_image_path,
    )
