# Social Media Agent 🚀

A powerful LangGraph-based agent that intelligently posts content to multiple social media platforms including LinkedIn, Twitter/X, Facebook, and Instagram.

## Features

- 🤖 **AI-Powered Content Adaptation**: Automatically tailors your content for each platform's best practices
- 📱 **Multi-Platform Support**: Post to LinkedIn, Twitter/X, Facebook, and Instagram from a single interface
- 🔄 **Parallel Processing**: Posts to multiple platforms simultaneously for efficiency
- 🛡️ **Error Handling**: Robust error handling with retry logic
- 📊 **Status Tracking**: Track the status of each post across platforms
- 🎨 **Media Support**: Upload images and videos with your posts

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Social Media Agent                        │
│                      (LangGraph)                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────┐    ┌──────────────┐    ┌─────────────────┐   │
│  │  Input   │───▶│  Content     │───▶│  Platform       │   │
│  │  Handler │    │  Optimizer   │    │  Selector       │   │
│  └──────────┘    └──────────────┘    └─────────────────┘   │
│                                              │              │
│                         ┌────────────────────┴──────────┐  │
│                         ▼                               ▼   │
│  ┌─────────────┐ ┌─────────────┐ ┌───────────┐ ┌─────────┐ │
│  │  LinkedIn   │ │  Twitter/X  │ │  Facebook │ │Instagram│ │
│  │  Poster     │ │  Poster     │ │  Poster   │ │ Poster  │ │
│  └─────────────┘ └─────────────┘ └───────────┘ └─────────┘ │
│         │               │              │            │       │
│         └───────────────┴──────────────┴────────────┘       │
│                              │                              │
│                    ┌─────────▼─────────┐                   │
│                    │  Result Aggregator │                   │
│                    └───────────────────┘                    │
└─────────────────────────────────────────────────────────────┘
```

## Installation

1. **Clone the repository**:
   ```bash
   cd social-agent
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -e .
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your API credentials
   ```

## Configuration

### Twitter/X Setup
1. Go to [Twitter Developer Portal](https://developer.twitter.com/)
2. Create a new project and app
3. Generate API keys and access tokens
4. Add credentials to `.env`

### LinkedIn Setup
1. Go to [LinkedIn Developers](https://www.linkedin.com/developers/)
2. Create a new app
3. Request the `w_member_social` scope
4. Generate an access token
5. Add credentials to `.env`

### Facebook Setup
1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Create a new app
3. Add the Pages API product
4. Generate a Page Access Token
5. Add credentials to `.env`

### Instagram Setup

**Option 1: Instagram Graph API (Business Account)**
1. Connect your Instagram account to a Facebook Page
2. Use the Facebook Graph API to post
3. Use the same Facebook credentials

**Option 2: Instagrapi (Personal Account)**
1. Just add your Instagram username and password
2. Note: This uses unofficial API and may have limitations

## Usage

### Web Interface (Recommended) 🌐

Start the modern web interface for the best experience:

```bash
# Start the web server
social-agent web

# Or specify a custom port
social-agent web --port 8080

# With auto-reload for development
social-agent web --reload
```

Then open [http://localhost:8000](http://localhost:8000) in your browser.

#### Web Interface Features:

1. **Create Post Tab** ✍️
   - Write and preview your content
   - Add hashtags
   - Upload images via drag & drop
   - Select target platforms
   - AI content enhancement

2. **Research & Generate Tab** 🔍
   - Enter any topic
   - AI researches the web for current information
   - Generates optimized social media content
   - Optional AI image generation
   - Configurable refinement iterations

3. **Image Analysis Tab** 🖼️
   - Upload any image
   - AI analyzes the image using GPT-4 Vision
   - Suggests captions and hashtags
   - Identifies mood and colors
   - Use analysis directly in posts

4. **History Tab** 📜
   - View recent posts
   - Track success/failure status
   - Quick access to post URLs

### Command Line

```bash
# Post to all platforms
social-agent post "Check out our new product launch! 🚀"

# Post to specific platforms
social-agent post "Hello Twitter!" --platforms twitter

# Post with an image
social-agent post "Beautiful sunset! 🌅" --image /path/to/image.jpg

# Research a topic and create content
social-agent create "AI trends in 2024" --platforms facebook instagram

# Dry run (generate content without posting)
social-agent create "sustainable living tips" --dry-run

# Interactive mode
social-agent interactive

# Check configuration status
social-agent status
```

### Python API

```python
from social_agent import SocialMediaAgent

# Initialize the agent
agent = SocialMediaAgent()

# Post to all platforms
result = agent.post(
    content="Check out our new product launch! 🚀",
    platforms=["linkedin", "twitter", "facebook", "instagram"],
    image_path="/path/to/image.jpg"  # Optional
)

# Check results
for platform, status in result.items():
    print(f"{platform}: {status}")
```

### Async Usage

```python
import asyncio
from social_agent import SocialMediaAgent

async def main():
    agent = SocialMediaAgent()
    result = await agent.apost(
        content="Async posting works great!",
        platforms=["twitter", "linkedin"]
    )
    print(result)

asyncio.run(main())
```

## Platform-Specific Features

### Twitter/X
- Character limit: 280 characters
- Supports images and videos
- Thread support for longer content

### LinkedIn
- Character limit: 3,000 characters
- Supports rich media
- Professional tone optimization

### Facebook
- Character limit: 63,206 characters
- Supports various media types
- Page posting

### Instagram
- Caption limit: 2,200 characters
- Image/Video required for feed posts
- Hashtag optimization

## Development

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black src/
ruff check src/ --fix
```

### Type Checking

```bash
mypy src/
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Contributing

Contributions are welcome! Please read our [Contributing Guide](CONTRIBUTING.md) for details.
