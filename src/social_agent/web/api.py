"""
FastAPI Web Server for the Social Media Agent.

Provides a REST API and web interface for:
- Creating and posting content to social media platforms
- Researching topics and generating content
- Uploading and analyzing images
- Managing post history
"""

import os
import uuid
import base64
from pathlib import Path
from typing import Optional
from datetime import datetime

from fastapi import FastAPI, File, UploadFile, HTTPException, Form, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI

from social_agent import SocialMediaAgent
from social_agent.config import Config
from social_agent.research_agent import ResearchAgent
from social_agent.image_generator import ImageGenerator

# Initialize FastAPI app
app = FastAPI(
    title="Social Media Agent",
    description="AI-powered social media content creation and posting",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directory for uploaded images
UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# Static files directory
STATIC_DIR = Path(__file__).parent / "static"

# Store for recent posts (in-memory, could be replaced with DB)
recent_posts = []


# Pydantic models for API
class PostRequest(BaseModel):
    """Request to create a social media post."""
    content: str
    platforms: list[str]
    image_path: Optional[str] = None
    hashtags: Optional[list[str]] = None


class ResearchRequest(BaseModel):
    """Request to research and create content."""
    topic: str
    platforms: list[str]
    generate_image: bool = True
    image_prompt: Optional[str] = None
    image_style: str = "natural"
    max_iterations: int = 2
    dry_run: bool = False


class ImageAnalysisRequest(BaseModel):
    """Request to analyze an uploaded image."""
    image_path: str
    context: Optional[str] = None


class PostResponse(BaseModel):
    """Response from a post operation."""
    success: bool
    results: dict
    message: str


class ImageAnalysisResponse(BaseModel):
    """Response from image analysis."""
    success: bool
    description: str
    suggested_caption: str
    hashtags: list[str]
    mood: str
    colors: list[str]


class PlatformStatus(BaseModel):
    """Status of a social media platform."""
    name: str
    configured: bool
    icon: str


# Global instances (lazily initialized)
_agent: Optional[SocialMediaAgent] = None
_research_agent: Optional[ResearchAgent] = None
_config: Optional[Config] = None


def get_config() -> Config:
    """Get or create the configuration."""
    global _config
    if _config is None:
        _config = Config.from_env()
    return _config


def get_agent() -> SocialMediaAgent:
    """Get or create the social media agent."""
    global _agent
    if _agent is None:
        _agent = SocialMediaAgent(get_config())
    return _agent


def get_research_agent() -> ResearchAgent:
    """Get or create the research agent."""
    global _research_agent
    if _research_agent is None:
        _research_agent = ResearchAgent()
    return _research_agent


# API Endpoints
@app.get("/")
async def root():
    """Serve the main web interface."""
    html_path = STATIC_DIR / "index.html"
    if html_path.exists():
        return HTMLResponse(content=html_path.read_text())
    return {"message": "Social Media Agent API", "docs": "/docs"}


@app.get("/api/status")
async def get_status():
    """Get the current configuration status."""
    config = get_config()
    
    platforms = [
        PlatformStatus(
            name="Twitter/X",
            configured=config.twitter.is_configured,
            icon="𝕏"
        ),
        PlatformStatus(
            name="LinkedIn",
            configured=config.linkedin.is_configured,
            icon="in"
        ),
        PlatformStatus(
            name="Facebook",
            configured=config.facebook.is_configured,
            icon="f"
        ),
        PlatformStatus(
            name="Instagram",
            configured=config.instagram.is_configured,
            icon="📷"
        ),
    ]
    
    return {
        "platforms": [p.model_dump() for p in platforms],
        "llm": {
            "provider": config.llm.provider,
            "model": config.llm.model,
            "configured": config.llm.is_configured,
        },
        "configured_platforms": [
            p.name for p in platforms if p.configured
        ]
    }


@app.post("/api/post")
async def create_post(request: PostRequest):
    """Create and post content to selected platforms."""
    try:
        agent = get_agent()
        
        results = agent.post(
            content=request.content,
            platforms=request.platforms,
            image_path=request.image_path,
            hashtags=request.hashtags,
        )
        
        # Store in history
        post_record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "content": request.content,
            "platforms": request.platforms,
            "results": {
                platform: {
                    "success": result.success,
                    "post_url": result.post_url,
                    "error": result.error_message
                }
                for platform, result in results.items()
            }
        }
        recent_posts.insert(0, post_record)
        if len(recent_posts) > 50:  # Keep last 50 posts
            recent_posts.pop()
        
        success_count = sum(1 for r in results.values() if r.success)
        
        return {
            "success": success_count > 0,
            "message": f"Posted to {success_count}/{len(results)} platforms",
            "results": {
                platform: {
                    "success": result.success,
                    "post_url": result.post_url,
                    "post_id": result.post_id,
                    "error": result.error_message,
                }
                for platform, result in results.items()
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/research")
async def research_and_create(request: ResearchRequest):
    """Research a topic and create social media content."""
    try:
        research_agent = get_research_agent()
        
        result = research_agent.research_and_create(
            topic=request.topic,
            platforms=request.platforms,
            generate_image=request.generate_image,
            image_prompt=request.image_prompt,
            image_style=request.image_style,
            max_iterations=request.max_iterations,
        )
        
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
        
        response_data = {
            "success": bool(generated_content),
            "content": generated_content,
            "image_path": generated_image_path,
            "research_sources": [
                {"title": r.get("title", ""), "url": r.get("url", "")}
                for r in research_results[:5]
            ] if research_results else [],
            "errors": errors or [],
        }
        
        # If not dry run, post to platforms
        if not request.dry_run and generated_content:
            agent = get_agent()
            post_results = agent.post(
                content=generated_content,
                platforms=request.platforms,
                image_path=generated_image_path,
            )
            
            response_data["post_results"] = {
                platform: {
                    "success": r.success,
                    "post_url": r.post_url,
                    "error": r.error_message
                }
                for platform, r in post_results.items()
            }
        
        return response_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/upload-image")
async def upload_image(file: UploadFile = File(...)):
    """Upload an image file."""
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Generate unique filename
        ext = Path(file.filename or "image.png").suffix or ".png"
        filename = f"{uuid.uuid4().hex}{ext}"
        file_path = UPLOAD_DIR / filename
        
        # Save the file
        content = await file.read()
        file_path.write_bytes(content)
        
        return {
            "success": True,
            "filename": filename,
            "path": str(file_path),
            "size": len(content),
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze-image")
async def analyze_image(request: ImageAnalysisRequest):
    """Analyze an uploaded image and generate description/caption."""
    try:
        image_path = Path(request.image_path)
        
        if not image_path.exists():
            raise HTTPException(status_code=404, detail="Image not found")
        
        # Read and encode the image
        image_data = base64.b64encode(image_path.read_bytes()).decode("utf-8")
        
        # Determine mime type
        ext = image_path.suffix.lower()
        mime_types = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".gif": "image/gif",
            ".webp": "image/webp",
        }
        mime_type = mime_types.get(ext, "image/png")
        
        # Use OpenAI Vision to analyze the image
        config = get_config()
        client = OpenAI(api_key=config.llm.openai_api_key)
        
        context_prompt = ""
        if request.context:
            context_prompt = f"\n\nAdditional context from user: {request.context}"
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": """You are an expert social media content analyst. 
Analyze images and provide detailed descriptions suitable for creating engaging social media posts.
Your response must be in valid JSON format with these exact fields:
{
    "description": "A detailed description of the image content",
    "suggested_caption": "An engaging social media caption (under 200 chars)",
    "hashtags": ["relevant", "hashtags", "without", "hash", "symbol"],
    "mood": "The overall mood/feeling of the image (e.g., 'joyful', 'peaceful', 'energetic')",
    "colors": ["primary", "colors", "in", "image"]
}"""
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"Analyze this image for a social media post. Provide a detailed description, suggest an engaging caption, relevant hashtags, the mood, and dominant colors.{context_prompt}"
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{image_data}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=500,
        )
        
        # Parse the response
        import json
        content = response.choices[0].message.content
        
        # Try to parse as JSON
        try:
            # Clean up the response if it's wrapped in markdown code blocks
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            analysis = json.loads(content.strip())
        except json.JSONDecodeError:
            # If JSON parsing fails, create a structured response
            analysis = {
                "description": content,
                "suggested_caption": content[:200] if len(content) > 200 else content,
                "hashtags": [],
                "mood": "neutral",
                "colors": []
            }
        
        return {
            "success": True,
            "description": analysis.get("description", ""),
            "suggested_caption": analysis.get("suggested_caption", ""),
            "hashtags": analysis.get("hashtags", []),
            "mood": analysis.get("mood", ""),
            "colors": analysis.get("colors", []),
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate-image")
async def generate_image(
    prompt: str = Form(...),
    style: str = Form("natural"),
):
    """Generate an AI image using DALL-E."""
    try:
        generator = ImageGenerator()
        result = generator.generate(prompt=prompt, style=style)
        
        if result.success:
            return {
                "success": True,
                "path": result.file_path,
                "revised_prompt": result.revised_prompt,
            }
        else:
            raise HTTPException(status_code=500, detail=result.error_message)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/history")
async def get_history():
    """Get recent post history."""
    return {"posts": recent_posts}


@app.get("/api/images/{filename}")
async def get_uploaded_image(filename: str):
    """Serve an uploaded image."""
    file_path = UPLOAD_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(file_path)


@app.delete("/api/images/{filename}")
async def delete_uploaded_image(filename: str):
    """Delete an uploaded image."""
    file_path = UPLOAD_DIR / filename
    if file_path.exists():
        file_path.unlink()
        return {"success": True, "message": "Image deleted"}
    raise HTTPException(status_code=404, detail="Image not found")


def start_server(host: str = "0.0.0.0", port: int = 8000):
    """Start the FastAPI server."""
    import uvicorn
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    start_server()
