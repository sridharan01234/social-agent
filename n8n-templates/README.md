# n8n Social Media Content Creator Templates

This folder contains n8n workflow templates that replicate the functionality of the social-agent Python tool for creating and posting content to various social media platforms.

## Available Workflows

| File | Platform | Description |
|------|----------|-------------|
| `social-agent-facebook-workflow.json` | Facebook | Post to Facebook Pages with AI content & images |
| `social-agent-instagram-workflow.json` | Instagram | Post to Instagram Business accounts with AI content & images (Official API) |
| `social-agent-instagram-unofficial-workflow.json` | Instagram | Post to Instagram with username/password authentication (Unofficial API) |
| `social-agent-multi-platform-workflow.json` | Both | Post to both Facebook and Instagram simultaneously |

## Features

- 🔍 **Research**: Uses Tavily API to research the topic
- ✍️ **Content Generation**: Uses OpenAI GPT-4 to create platform-optimized posts
- ✅ **Quality Evaluation**: Automatically evaluates content quality (score 1-10)
- 🎨 **Image Generation**: Uses DALL-E 3 to create relevant images
- 📱 **Multi-Platform Posting**: Posts to Facebook and/or Instagram
- 🔐 **Flexible Authentication**: Support for both official APIs and unofficial username/password login

---

## Facebook Workflow

### Workflow Overview

```
Webhook → Research (Tavily) → Generate Content (GPT-4) → Evaluate Quality
                                                              ↓
                                              ┌───────── Quality OK? ─────────┐
                                              ↓                               ↓
                                    Generate Image?                     Return Error
                                    ↓           ↓
                              With Image    Text Only
                                    ↓           ↓
                              DALL-E 3    Post to FB
                                    ↓
                              Post to FB with Image
                                    ↓
                              Return Success Response
```

### Usage

```bash
curl -X POST "https://your-n8n-instance/webhook/social-agent" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "morning meditation and mindfulness",
    "generate_image": true
  }'
```

---

## Instagram Workflow

### Workflow Overview

```
Webhook → Research (Tavily) → Generate Content (GPT-4) → Evaluate Quality
                                                              ↓
                                              ┌───────── Quality OK? ─────────┐
                                              ↓                               ↓
                                    Generate Image                      Return Error
                                          ↓
                                    DALL-E 3 (HD)
                                          ↓
                                    Create Container
                                          ↓
                                    Wait 10 seconds
                                          ↓
                                    Check Status ←──┐
                                          ↓         │
                                    Ready? ────No───┘
                                          ↓ Yes
                                    Publish Post
                                          ↓
                                    Return Success
```

### Usage

```bash
curl -X POST "https://your-n8n-instance/webhook/social-agent-instagram" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "healthy breakfast ideas"
  }'
```

### Note
Instagram Graph API requires:
- A Business or Creator Instagram account
- Connected to a Facebook Page
- Image must be accessible via public URL (DALL-E provides this)

---

## Instagram Unofficial Workflow

### Workflow Overview

```
Webhook → Research (Tavily) → Generate Content (GPT-4) → Evaluate Quality
                                                              ↓
                                              ┌───────── Quality OK? ─────────┐
                                              ↓                               ↓
                                    Generate Image                      Return Error
                                          ↓
                                    DALL-E 3 (HD)
                                          ↓
                                    Download Image
                                          ↓
                                    Post via Instagrapi (Python)
                                          ↓
                                    Return Success Response
```

### Usage

```bash
curl -X POST "https://your-n8n-instance/webhook/social-agent-instagram-unofficial" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "healthy breakfast ideas"
  }'
```

### Note
Instagram Unofficial API (Instagrapi) requires:
- Regular Instagram account (Personal/Business/Creator)
- Username and password authentication
- No Facebook Page connection needed
- Uses Python code node with instagrapi library

---

## Multi-Platform Workflow

### Workflow Overview

```
Webhook → Research → Generate Content (Both platforms) → Parse Content
                                                              ↓
                                                    Generate Image (DALL-E)
                                                              ↓
                                              ┌───────────────┴───────────────┐
                                              ↓                               ↓
                                    Post to Facebook?              Post to Instagram?
                                    ↓           ↓                  ↓           ↓
                                  Post      Skip                 Post       Skip
                                    ↓           ↓                  ↓           ↓
                                    └───────────┴──────────────────┴───────────┘
                                                              ↓
                                                    Collect Results
                                                              ↓
                                                    Return Response
```

### Usage

```bash
# Post to both platforms
curl -X POST "https://your-n8n-instance/webhook/social-agent-multi" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "productivity tips for remote workers",
    "platforms": ["facebook", "instagram"]
  }'

# Post to Facebook only
curl -X POST "https://your-n8n-instance/webhook/social-agent-multi" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "productivity tips",
    "platforms": ["facebook"]
  }'
```

---

## Setup Instructions

### 1. Import the Workflow

1. Open your n8n instance
2. Go to **Workflows** → **Import from File**
3. Select the desired workflow JSON file

### 2. Configure Environment Variables

In n8n, go to **Settings** → **Variables** and add:

| Variable | Description | Required For |
|----------|-------------|--------------|
| `TAVILY_API_KEY` | Your Tavily API key for research | All |
| `FACEBOOK_PAGE_ID` | Your Facebook Page ID | Facebook |
| `FACEBOOK_ACCESS_TOKEN` | Your Facebook Page Access Token | Facebook + Instagram (Official) |
| `INSTAGRAM_BUSINESS_ACCOUNT_ID` | Your Instagram Business Account ID | Instagram (Official) |
| `INSTAGRAM_USERNAME` | Your Instagram username | Instagram (Unofficial) |
| `INSTAGRAM_PASSWORD` | Your Instagram password | Instagram (Unofficial) |

### 3. Configure OpenAI Credentials

1. Go to **Credentials** → **Add Credential**
2. Search for **OpenAI API**
3. Add your OpenAI API key
4. Name it `OpenAI API` (must match the credential name in the workflow)

### 4. Activate the Workflow

1. Click on the workflow
2. Toggle the **Active** switch to enable it
3. Copy the webhook URL

---

## Getting Credentials

### Facebook Page Access Token

1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Go to **Tools** → **Graph API Explorer**
3. Select your app
4. Add permissions: `pages_manage_posts`, `pages_read_engagement`
5. Click **Generate Access Token** and select your Page
6. Use the **Page Access Token** (not User Access Token!)

### Instagram Business Account ID

1. Connect your Instagram Business/Creator account to a Facebook Page
2. In Graph API Explorer, run:
   ```
   GET /{page-id}?fields=instagram_business_account
   ```
3. Copy the `instagram_business_account.id` value

### Instagram Username/Password (Unofficial)

For the unofficial workflow, simply use your regular Instagram login credentials:
- `INSTAGRAM_USERNAME`: Your Instagram username (without @)
- `INSTAGRAM_PASSWORD`: Your Instagram password

**⚠️ Security Warning**: Store these credentials securely. Consider using n8n's credential system instead of environment variables for sensitive data.

### Tavily API Key

1. Sign up at [Tavily](https://tavily.com/)
2. Get your API key from the dashboard

---

## Request Parameters

### Facebook Workflow

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `topic` | string | Yes | The topic to create content about |
| `generate_image` | boolean | No | Whether to generate an AI image (default: true) |

### Instagram Workflow

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `topic` | string | Yes | The topic to create content about |

### Instagram Unofficial Workflow

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `topic` | string | Yes | The topic to create content about |

### Multi-Platform Workflow

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `topic` | string | Yes | The topic to create content about |
| `platforms` | array | No | Platforms to post to (default: ["facebook", "instagram"]) |

---

## Response Examples

### Success Response

```json
{
  "status": "success",
  "post_id": "914126401780149_122101231581145382",
  "post_url": "https://www.facebook.com/914126401780149_122101231581145382",
  "content": "🌅 Start your day with clarity and calm through morning meditation..."
}
```

### Multi-Platform Response

```json
{
  "status": "success",
  "topic": "morning meditation",
  "platforms": {
    "facebook": {
      "success": true,
      "post_id": "914126401780149_122101231581145382",
      "post_url": "https://www.facebook.com/914126401780149_122101231581145382",
      "content": "🌅 Start your day with clarity..."
    },
    "instagram": {
      "success": true,
      "post_id": "17923456789012345",
      "post_url": "https://www.instagram.com/p/17923456789012345/",
      "content": "🌅 Start your day with clarity and peace...\n\n#Meditation #Mindfulness..."
    }
  }
}
```

---

## Troubleshooting

### "Quality check failed"
- The generated content scored below 7/10
- Try a different or more specific topic

### "Facebook API error"
- Check your Page Access Token is valid
- Ensure you have `pages_manage_posts` permission
- Verify the Page ID is correct

### "Instagram container creation failed"
- Ensure your Instagram account is a Business/Creator account
- Verify it's connected to a Facebook Page
- Check the `INSTAGRAM_BUSINESS_ACCOUNT_ID` is correct
- Make sure the image URL is publicly accessible

### "Instagram login failed" (Unofficial)
- Check your `INSTAGRAM_USERNAME` and `INSTAGRAM_PASSWORD`
- Ensure 2FA is disabled or use an app password
- Instagram may require additional verification for new logins
- Try logging in manually first to accept any terms/privacy updates

### "Instagrapi not available"
- The workflow requires the `instagrapi` Python package
- In n8n, install it in the Python environment or use a Docker image with it pre-installed

### "Tavily error"
- Check your Tavily API key
- Ensure you have API credits remaining

---

## Customization

### Modify Content Style

Edit the prompts in the **Generate Content (OpenAI)** nodes to change:
- Character limits
- Emoji usage
- Hashtag count
- Tone and voice

### Change Quality Threshold

In the **Quality Check** node, modify the condition to change the minimum quality score (default: 7).

### Adjust Image Quality

In the **Generate Image (DALL-E)** node:
- Change `quality` from "standard" to "hd" for higher quality
- Modify `style` between "natural" and "vivid"

---

## License

MIT License - Feel free to modify and use as needed!
