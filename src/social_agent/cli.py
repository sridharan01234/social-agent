"""
Command-line interface for the Social Media Agent.
"""

import argparse
import sys
from pathlib import Path

from social_agent import SocialMediaAgent
from social_agent.config import Config
from social_agent.research_agent import ResearchAgent


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="social-agent",
        description="Post content to multiple social media platforms using AI",
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Post command
    post_parser = subparsers.add_parser("post", help="Post content to social media")
    post_parser.add_argument(
        "content",
        type=str,
        help="The content to post",
    )
    post_parser.add_argument(
        "--platforms", "-p",
        nargs="+",
        choices=["twitter", "linkedin", "facebook", "instagram"],
        help="Target platforms (default: all configured)",
    )
    post_parser.add_argument(
        "--image", "-i",
        type=str,
        help="Path to an image file to include",
    )
    post_parser.add_argument(
        "--video", "-v",
        type=str,
        help="Path to a video file to include",
    )
    post_parser.add_argument(
        "--hashtags", "-t",
        nargs="+",
        help="Hashtags to include (without #)",
    )
    
    # Status command
    status_parser = subparsers.add_parser("status", help="Check configuration status")
    
    # Create command - research and generate content
    create_parser = subparsers.add_parser(
        "create",
        help="Research a topic and create a social media post with AI-generated content and image",
    )
    create_parser.add_argument(
        "topic",
        type=str,
        help="The topic to research and create content about",
    )
    create_parser.add_argument(
        "--platforms", "-p",
        nargs="+",
        choices=["twitter", "linkedin", "facebook", "instagram"],
        help="Target platforms (default: all configured)",
    )
    create_parser.add_argument(
        "--generate-image", "-g",
        action="store_true",
        default=True,
        help="Generate an AI image for the post (default: True)",
    )
    create_parser.add_argument(
        "--no-image",
        action="store_true",
        help="Skip image generation",
    )
    create_parser.add_argument(
        "--image-prompt",
        type=str,
        help="Custom prompt for image generation",
    )
    create_parser.add_argument(
        "--image-style",
        choices=["natural", "vivid"],
        default="natural",
        help="Style for generated image (default: natural)",
    )
    create_parser.add_argument(
        "--iterations", "-n",
        type=int,
        default=2,
        help="Number of content refinement iterations (default: 2)",
    )
    create_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Generate content and image but don't post",
    )
    
    # Interactive command
    interactive_parser = subparsers.add_parser(
        "interactive",
        help="Run in interactive mode",
    )
    
    # Web server command
    web_parser = subparsers.add_parser(
        "web",
        help="Start the web interface",
    )
    web_parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="Host to bind to (default: 0.0.0.0)",
    )
    web_parser.add_argument(
        "--port", "-p",
        type=int,
        default=8000,
        help="Port to bind to (default: 8000)",
    )
    web_parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development",
    )
    
    return parser


def cmd_post(args, agent: SocialMediaAgent) -> int:
    """Handle the post command."""
    # Validate image/video paths if provided
    if args.image and not Path(args.image).exists():
        print(f"Error: Image file not found: {args.image}")
        return 1
    
    if args.video and not Path(args.video).exists():
        print(f"Error: Video file not found: {args.video}")
        return 1
    
    print(f"Posting to: {args.platforms or 'all configured platforms'}")
    print(f"Content: {args.content[:100]}{'...' if len(args.content) > 100 else ''}")
    print()
    
    # Post the content
    results = agent.post(
        content=args.content,
        platforms=args.platforms,
        image_path=args.image,
        video_path=args.video,
        hashtags=args.hashtags,
    )
    
    # Display results
    print("=" * 50)
    print("RESULTS")
    print("=" * 50)
    
    success_count = 0
    for platform, result in results.items():
        status = "✓" if result.success else "✗"
        print(f"\n{status} {platform.upper()}")
        
        if result.success:
            success_count += 1
            if result.post_url:
                print(f"  URL: {result.post_url}")
            if result.post_id:
                print(f"  ID: {result.post_id}")
        else:
            print(f"  Error: {result.error_message}")
    
    print()
    print(f"Summary: {success_count}/{len(results)} successful")
    
    return 0 if success_count == len(results) else 1


def cmd_create(args, agent: SocialMediaAgent) -> int:
    """Handle the create command - research and generate content with image."""
    print("=" * 50)
    print("SOCIAL MEDIA CONTENT CREATOR")
    print("=" * 50)
    print(f"\n🎯 Topic: {args.topic}")
    print(f"📱 Platforms: {args.platforms or 'all configured'}")
    print(f"🖼️  Generate image: {not args.no_image}")
    print(f"🔄 Refinement iterations: {args.iterations}")
    print()
    
    # Initialize research agent
    try:
        research_agent = ResearchAgent()
    except Exception as e:
        print(f"Error initializing research agent: {e}")
        return 1
    
    # Research and create content
    print("🚀 Starting research and content generation...\n")
    
    generate_image = not args.no_image
    
    result = research_agent.research_and_create(
        topic=args.topic,
        platforms=args.platforms,
        generate_image=generate_image,
        image_prompt=args.image_prompt,
        image_style=args.image_style,
        max_iterations=args.iterations,
    )
    
    # Display generated content
    print("\n" + "=" * 50)
    print("GENERATED CONTENT")
    print("=" * 50)
    
    # Handle dict or AgentState result
    if isinstance(result, dict):
        generated_content = result.get("generated_content", "")
        generated_image_path = result.get("generated_image_path")
        research_results = result.get("research_results", [])
        errors = result.get("errors", [])
    else:
        generated_content = result.generated_content or ""
        generated_image_path = result.generated_image_path
        research_results = result.research_results
        errors = result.errors
    
    print(f"\n{generated_content or 'No content generated'}\n")
    
    if generated_image_path:
        print(f"🖼️  Generated image: {generated_image_path}")
    
    if research_results:
        print(f"\n📚 Research sources: {len(research_results)}")
        for r in research_results[:3]:
            print(f"   - {r.get('title', 'Unknown')[:60]}...")
    
    if errors:
        print(f"\n⚠️  Warnings: {', '.join(errors)}")
    
    # If dry run, stop here
    if args.dry_run:
        print("\n🏃 Dry run - not posting to platforms")
        return 0
    
    # Post to platforms
    print("\n" + "=" * 50)
    print("POSTING TO PLATFORMS")
    print("=" * 50)
    
    if not generated_content:
        print("❌ No content to post")
        return 1
    
    # Use the main agent to post
    post_results = agent.post(
        content=generated_content,
        platforms=args.platforms,
        image_path=generated_image_path,
    )
    
    # Display results
    success_count = 0
    for platform, post_result in post_results.items():
        status = "✅" if post_result.success else "❌"
        print(f"\n{status} {platform.upper()}")
        
        if post_result.success:
            success_count += 1
            if post_result.post_url:
                print(f"   URL: {post_result.post_url}")
        else:
            print(f"   Error: {post_result.error_message}")
    
    print()
    print(f"📊 Summary: {success_count}/{len(post_results)} successful")
    
    return 0 if success_count == len(post_results) else 1


def cmd_status(args, config: Config) -> int:
    """Handle the status command."""
    print("=" * 50)
    print("SOCIAL MEDIA AGENT STATUS")
    print("=" * 50)
    
    print("\nConfigured Platforms:")
    
    platforms = [
        ("Twitter/X", config.twitter.is_configured),
        ("LinkedIn", config.linkedin.is_configured),
        ("Facebook", config.facebook.is_configured),
        ("Instagram", config.instagram.is_configured),
    ]
    
    for name, configured in platforms:
        status = "✓ Configured" if configured else "✗ Not configured"
        print(f"  {name}: {status}")
    
    print("\nLLM Configuration:")
    print(f"  Provider: {config.llm.provider}")
    print(f"  Model: {config.llm.model}")
    print(f"  Configured: {'✓' if config.llm.is_configured else '✗'}")
    
    return 0


def cmd_interactive(agent: SocialMediaAgent) -> int:
    """Handle the interactive command."""
    print("=" * 50)
    print("SOCIAL MEDIA AGENT - INTERACTIVE MODE")
    print("=" * 50)
    print("\nConfigured platforms:", ", ".join(agent.get_configured_platforms()))
    print("\nType 'quit' to exit, 'help' for commands")
    print()
    
    while True:
        try:
            user_input = input("📝 Enter your post content:\n> ").strip()
            
            if user_input.lower() == "quit":
                print("Goodbye!")
                break
            
            if user_input.lower() == "help":
                print("\nCommands:")
                print("  quit - Exit interactive mode")
                print("  help - Show this help")
                print("  Any other text will be posted to configured platforms")
                print()
                continue
            
            if not user_input:
                continue
            
            # Ask for platforms
            platforms_input = input(
                "📱 Platforms (comma-separated, or 'all'): "
            ).strip().lower()
            
            if platforms_input == "all" or not platforms_input:
                platforms = None
            else:
                platforms = [p.strip() for p in platforms_input.split(",")]
            
            # Ask for image
            image_path = input("🖼️  Image path (or press Enter to skip): ").strip()
            image_path = image_path if image_path else None
            
            # Ask for hashtags
            hashtags_input = input(
                "# Hashtags (space-separated, or press Enter to skip): "
            ).strip()
            hashtags = hashtags_input.split() if hashtags_input else None
            
            print("\n🚀 Posting...")
            
            results = agent.post(
                content=user_input,
                platforms=platforms,
                image_path=image_path,
                hashtags=hashtags,
            )
            
            print("\n📊 Results:")
            for platform, result in results.items():
                status = "✅" if result.success else "❌"
                print(f"  {status} {platform}: ", end="")
                if result.success:
                    print(result.post_url or "Posted successfully")
                else:
                    print(result.error_message)
            
            print()
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print()
    
    return 0


def cmd_web(args) -> int:
    """Handle the web command - start the web server."""
    print("=" * 50)
    print("SOCIAL MEDIA AGENT - WEB INTERFACE")
    print("=" * 50)
    print(f"\n🌐 Starting web server...")
    print(f"📍 Host: {args.host}")
    print(f"🔌 Port: {args.port}")
    print(f"🔄 Auto-reload: {'Enabled' if args.reload else 'Disabled'}")
    print(f"\n🚀 Open http://localhost:{args.port} in your browser")
    print("\nPress Ctrl+C to stop the server\n")
    
    try:
        import uvicorn
        from social_agent.web.api import app
        
        uvicorn.run(
            "social_agent.web.api:app" if args.reload else app,
            host=args.host,
            port=args.port,
            reload=args.reload,
        )
        return 0
    except ImportError as e:
        print(f"Error: Missing dependencies. Please install: pip install fastapi uvicorn")
        print(f"Details: {e}")
        return 1
    except Exception as e:
        print(f"Error starting web server: {e}")
        return 1


def main():
    """Main entry point for the CLI."""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Load configuration
    config = Config.from_env()
    
    if args.command == "status":
        return cmd_status(args, config)
    
    if args.command == "web":
        return cmd_web(args)
    
    if args.command in ("post", "interactive", "create"):
        # Initialize the agent
        try:
            agent = SocialMediaAgent(config)
        except Exception as e:
            print(f"Error initializing agent: {e}")
            return 1
        
        if args.command == "post":
            return cmd_post(args, agent)
        elif args.command == "create":
            return cmd_create(args, agent)
        elif args.command == "interactive":
            return cmd_interactive(agent)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
