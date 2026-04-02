# 🔥 Morning Tech News Digest Bot

Automated bot that fetches the **top 3 hottest tech topics** every morning at 9am and posts them to your Slack channel.

## Features

- 📰 Aggregates news from multiple sources:
  - Hacker News (top stories)
  - GitHub Trending (new popular repos)
  - Configurable for more sources
- 🎯 Smart relevance scoring based on:
  - Keywords matching (AI, supply chain, food tech, etc.)
  - Engagement metrics (upvotes, stars, comments)
- 🤖 Fully automated via GitHub Actions
- ⚙️ Easy configuration via JSON file
- 📊 Beautiful Slack formatting with rich blocks

## Setup Instructions

### 1. Create New GitHub Repository

First, create a new repository for this bot:

```bash
# Create a new repository on GitHub (via web UI or gh CLI)
# Repository name suggestion: tech-news-digest-bot

# Copy the contents of this directory to your new repository
cd tech-news-bot
git init
git add .
git commit -m "Initial commit: Morning tech news digest bot"
git remote add origin https://github.com/YOUR_USERNAME/tech-news-digest-bot.git
git push -u origin main
```

### 2. Set Up Slack Webhook

1. Go to your Slack workspace
2. Navigate to **Settings & administration** → **Manage apps**
3. Search for "Incoming Webhooks" and add it to your workspace
4. Click **Add to Slack**
5. Select the channel: `#internal-tech-innovation-team`
6. Click **Add Incoming Webhooks integration**
7. Copy the **Webhook URL** (it looks like `https://hooks.slack.com/services/...`)

### 3. Add GitHub Secret

1. Go to your GitHub repository
2. Navigate to **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret**
4. Name: `SLACK_WEBHOOK_URL`
5. Value: Paste the webhook URL from step 2
6. Click **Add secret**

### 4. Test the Workflow

You can test the workflow manually before waiting for the scheduled run:

1. Go to **Actions** tab in your GitHub repository
2. Click on **Morning Tech News Digest** workflow
3. Click **Run workflow** button
4. Select the branch and click **Run workflow**

You should see a message posted to your Slack channel within 1-2 minutes!

## Configuration

Edit `config.json` to customize:

### Keywords
Add or remove keywords to match your interests:

```json
{
  "keywords": [
    "AI",
    "machine learning",
    "supply chain",
    "food tech",
    "your-custom-keyword"
  ]
}
```

### Enable/Disable Sources

```json
{
  "sources": {
    "hacker_news": true,
    "github_trending": false
  }
}
```

### Change Schedule Time

Edit `.github/workflows/morning-tech-digest.yml`:

```yaml
schedule:
  # Current: 9:00 AM Bangkok time (2:00 AM UTC)
  - cron: '0 2 * * *'
  
  # Change to 8:00 AM Bangkok time (1:00 AM UTC)
  - cron: '0 1 * * *'
```

**Cron format**: `minute hour day month weekday`

Common Bangkok times:
- 7am Bangkok = `0 0 * * *` (midnight UTC)
- 8am Bangkok = `0 1 * * *` (1am UTC)
- 9am Bangkok = `0 2 * * *` (2am UTC)
- 10am Bangkok = `0 3 * * *` (3am UTC)

## File Structure

```
.
├── .github/
│   └── workflows/
│       └── morning-tech-digest.yml  # GitHub Actions workflow
├── fetch_news.py                     # Main Python script
├── config.json                       # Configuration file
├── requirements.txt                  # Python dependencies
└── README.md                         # This file
```

## How It Works

1. **GitHub Actions** triggers the workflow every day at 9am Bangkok time
2. **Python script** runs and:
   - Fetches top stories from Hacker News
   - Fetches trending repos from GitHub
   - Calculates relevance scores based on keywords and engagement
   - Selects top 3 items
3. **Slack webhook** posts formatted message to your channel

## Troubleshooting

### Workflow not running?
- Check if the repository has Actions enabled
- Verify the cron schedule is correct
- Check Actions tab for any errors

### Message not posting to Slack?
- Verify `SLACK_WEBHOOK_URL` secret is set correctly
- Test the webhook URL manually with curl
- Check workflow logs in Actions tab

### Want different topics?
- Edit `config.json` keywords array
- Restart the workflow or wait for next scheduled run

## Manual Testing

Test locally before pushing:

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variable
export SLACK_WEBHOOK_URL="your-webhook-url-here"

# Run the script
python fetch_news.py
```

## Contributing

Feel free to:
- Add more news sources
- Improve relevance scoring algorithm
- Enhance Slack message formatting
- Add filtering options

## Created By

This bot was created using Claude Code in response to a Slack request.

Slack thread: https://freshketworkspace.slack.com/archives/C0AGA7QQ6A3/p1775131196125519?thread_ts=1775129937.681089&cid=C0AGA7QQ6A3

---

**Note**: This runs entirely on GitHub's infrastructure - no need to keep your computer on! 🎉
