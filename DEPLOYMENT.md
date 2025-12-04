# 🚀 Free Deployment Guide for Social Media Agent

This guide covers free deployment options for your Social Media Agent.

## 📋 Quick Comparison

| Platform | Free Tier | Sleep on Inactivity | Best For |
|----------|-----------|---------------------|----------|
| **Railway** | $5 credit/month | No | Best overall experience |
| **Render** | 750 hrs/month | Yes (15 min) | Easy setup |
| **Fly.io** | 3 VMs free | Yes | Global deployment |
| **Koyeb** | 1 nano instance | Yes | Simple apps |

---

## 🚂 Option 1: Railway (Recommended)

**Best for**: Reliable hosting with generous free tier

### Steps:

1. **Push your code to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/social-agent.git
   git push -u origin main
   ```

2. **Deploy on Railway**
   - Go to [railway.app](https://railway.app)
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway auto-detects the configuration

3. **Add Environment Variables**
   - Go to your project → Variables
   - Add all your API keys:
     ```
     OPENAI_API_KEY=your_key
     TAVILY_API_KEY=your_key
     FACEBOOK_ACCESS_TOKEN=your_token
     FACEBOOK_PAGE_ID=your_page_id
     INSTAGRAM_USE_GRAPH_API=false
     INSTAGRAM_USERNAME=your_username
     INSTAGRAM_PASSWORD=your_password
     ```

4. **Get your URL**
   - Go to Settings → Domains
   - Generate a domain or add custom domain

---

## 🎨 Option 2: Render

**Best for**: Simple deployment with auto-deploy from GitHub

### Steps:

1. **Push to GitHub** (same as above)

2. **Deploy on Render**
   - Go to [render.com](https://render.com)
   - Click "New" → "Web Service"
   - Connect your GitHub repo
   - Render detects `render.yaml` automatically

3. **Configure**
   - Add environment variables in the Render dashboard
   - Set Build Command: `pip install -r requirements.txt && pip install -e .`
   - Set Start Command: `uvicorn social_agent.web.api:app --host 0.0.0.0 --port $PORT`

4. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment (~5-10 minutes)

> ⚠️ **Note**: Free tier sleeps after 15 min inactivity. First request after sleep takes ~30 seconds.

---

## ✈️ Option 3: Fly.io

**Best for**: Global edge deployment

### Steps:

1. **Install Fly CLI**
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. **Login and Deploy**
   ```bash
   fly auth login
   fly launch
   # Follow prompts, select free tier
   ```

3. **Set Secrets**
   ```bash
   fly secrets set OPENAI_API_KEY=your_key
   fly secrets set TAVILY_API_KEY=your_key
   fly secrets set FACEBOOK_ACCESS_TOKEN=your_token
   fly secrets set FACEBOOK_PAGE_ID=your_page_id
   fly secrets set INSTAGRAM_USE_GRAPH_API=false
   fly secrets set INSTAGRAM_USERNAME=your_username
   fly secrets set INSTAGRAM_PASSWORD=your_password
   ```

4. **Deploy**
   ```bash
   fly deploy
   ```

---

## 🐳 Option 4: Docker (Any Platform)

Build and run with Docker anywhere:

```bash
# Build the image
docker build -t social-media-agent .

# Run locally
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=your_key \
  -e TAVILY_API_KEY=your_key \
  -e FACEBOOK_ACCESS_TOKEN=your_token \
  -e FACEBOOK_PAGE_ID=your_page_id \
  -e INSTAGRAM_USE_GRAPH_API=false \
  -e INSTAGRAM_USERNAME=your_username \
  -e INSTAGRAM_PASSWORD=your_password \
  social-media-agent
```

---

## 🔐 Environment Variables Reference

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | ✅ Yes | For AI content generation and image analysis |
| `TAVILY_API_KEY` | ✅ Yes | For web research |
| `FACEBOOK_ACCESS_TOKEN` | For FB | Facebook Page access token |
| `FACEBOOK_PAGE_ID` | For FB | Your Facebook Page ID |
| `INSTAGRAM_USE_GRAPH_API` | For IG | Set to `false` for username/password auth |
| `INSTAGRAM_USERNAME` | For IG | Instagram username |
| `INSTAGRAM_PASSWORD` | For IG | Instagram password |
| `TWITTER_API_KEY` | For Twitter | Twitter API Key |
| `TWITTER_API_SECRET` | For Twitter | Twitter API Secret |
| `TWITTER_ACCESS_TOKEN` | For Twitter | Twitter Access Token |
| `TWITTER_ACCESS_TOKEN_SECRET` | For Twitter | Twitter Access Token Secret |
| `LINKEDIN_ACCESS_TOKEN` | For LinkedIn | LinkedIn Access Token |
| `LINKEDIN_PERSON_URN` | For LinkedIn | LinkedIn Person URN |

---

## 🔄 Auto-Deploy from GitHub

All platforms support automatic deployments when you push to GitHub:

1. **Railway**: Auto-deploys on every push to main
2. **Render**: Auto-deploys on every push to main
3. **Fly.io**: Set up GitHub Actions (see `.github/workflows/fly.yml`)

---

## 💡 Tips

1. **Keep secrets safe**: Never commit `.env` to GitHub
2. **Use `.env.example`**: Create a template without actual values
3. **Monitor usage**: Check your free tier limits
4. **Cold starts**: Free tiers may have slow initial loads

---

## 🆘 Troubleshooting

### App won't start
- Check logs in your platform's dashboard
- Verify all environment variables are set
- Ensure `requirements.txt` is complete

### Instagram login fails
- Instagram may require 2FA verification
- Try logging in via browser first to approve new device
- Consider using Instagram Graph API for business accounts

### Out of memory
- Free tiers have limited RAM (~256-512MB)
- Reduce concurrent operations if needed

---

## 📞 Support

- Railway: [docs.railway.app](https://docs.railway.app)
- Render: [render.com/docs](https://render.com/docs)
- Fly.io: [fly.io/docs](https://fly.io/docs)
