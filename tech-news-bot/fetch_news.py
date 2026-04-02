#!/usr/bin/env python3
"""
Morning Tech News Digest Bot
Fetches top 3 hottest tech topics from multiple sources and posts to Slack
"""

import os
import json
import requests
from datetime import datetime
from typing import List, Dict, Optional
from collections import defaultdict


class NewsAggregator:
    """Aggregates tech news from multiple sources"""

    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        self.news_items = []

    def _load_config(self, config_path: str) -> dict:
        """Load configuration from file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Default config if file doesn't exist
            return {
                "keywords": ["AI", "machine learning", "open source", "automation",
                           "supply chain", "food tech", "logistics", "developer tools"],
                "sources": {
                    "hacker_news": True,
                    "github_trending": True,
                    "product_hunt": True
                }
            }

    def fetch_hacker_news(self) -> List[Dict]:
        """Fetch top stories from Hacker News"""
        items = []
        try:
            # Get top stories
            top_stories_url = "https://hacker-news.firebaseio.com/v0/topstories.json"
            response = requests.get(top_stories_url, timeout=10)
            story_ids = response.json()[:30]  # Get top 30 stories

            for story_id in story_ids[:15]:  # Process first 15 for speed
                item_url = f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json"
                item_response = requests.get(item_url, timeout=5)
                story = item_response.json()

                if story and story.get('type') == 'story':
                    items.append({
                        'title': story.get('title', ''),
                        'url': story.get('url', f"https://news.ycombinator.com/item?id={story_id}"),
                        'score': story.get('score', 0),
                        'source': 'Hacker News',
                        'comments': story.get('descendants', 0)
                    })
        except Exception as e:
            print(f"Error fetching Hacker News: {e}")

        return items

    def fetch_github_trending(self) -> List[Dict]:
        """Fetch trending repositories from GitHub"""
        items = []
        try:
            # Using GitHub trending scraper approach
            url = "https://api.github.com/search/repositories"
            # Search for repos created in last 7 days, sorted by stars
            from datetime import timedelta
            week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

            params = {
                'q': f'created:>{week_ago}',
                'sort': 'stars',
                'order': 'desc',
                'per_page': 10
            }

            response = requests.get(url, params=params, timeout=10)
            repos = response.json().get('items', [])

            for repo in repos:
                items.append({
                    'title': f"{repo['full_name']}: {repo['description'] or 'No description'}",
                    'url': repo['html_url'],
                    'score': repo['stargazers_count'],
                    'source': 'GitHub Trending',
                    'language': repo.get('language', 'N/A')
                })
        except Exception as e:
            print(f"Error fetching GitHub trending: {e}")

        return items

    def calculate_relevance_score(self, item: Dict) -> float:
        """Calculate relevance score based on keywords and engagement"""
        title_lower = item['title'].lower()
        keyword_matches = sum(1 for keyword in self.config['keywords']
                            if keyword.lower() in title_lower)

        # Base score from source engagement
        base_score = item.get('score', 0)

        # Boost score for keyword matches
        relevance_boost = keyword_matches * 50

        # Add comment engagement if available
        comment_boost = item.get('comments', 0) * 2

        return base_score + relevance_boost + comment_boost

    def aggregate_news(self) -> List[Dict]:
        """Aggregate news from all enabled sources"""
        all_items = []

        if self.config['sources'].get('hacker_news', True):
            print("Fetching from Hacker News...")
            all_items.extend(self.fetch_hacker_news())

        if self.config['sources'].get('github_trending', True):
            print("Fetching from GitHub Trending...")
            all_items.extend(self.fetch_github_trending())

        # Calculate relevance scores
        for item in all_items:
            item['relevance_score'] = self.calculate_relevance_score(item)

        # Sort by relevance score
        all_items.sort(key=lambda x: x['relevance_score'], reverse=True)

        return all_items[:3]  # Return top 3

    def format_slack_message(self, top_items: List[Dict]) -> dict:
        """Format news items as Slack message"""
        current_date = datetime.now().strftime("%B %d, %Y")

        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"🔥 Top 3 Tech Topics - {current_date}",
                    "emoji": True
                }
            },
            {
                "type": "divider"
            }
        ]

        emojis = ["🥇", "🥈", "🥉"]

        for idx, item in enumerate(top_items):
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*{emojis[idx]} {item['title']}*\n"
                           f"📊 Score: {item['score']} | 📰 Source: {item['source']}\n"
                           f"<{item['url']}|Read more>"
                }
            })

            if idx < len(top_items) - 1:
                blocks.append({"type": "divider"})

        blocks.append({
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": "_Automated digest powered by Claude Code_ 🤖"
                }
            ]
        })

        return {"blocks": blocks}

    def post_to_slack(self, message: dict):
        """Post message to Slack using webhook"""
        webhook_url = os.environ.get('SLACK_WEBHOOK_URL')

        if not webhook_url:
            raise ValueError("SLACK_WEBHOOK_URL environment variable not set")

        response = requests.post(
            webhook_url,
            json=message,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )

        if response.status_code != 200:
            raise Exception(f"Slack API error: {response.status_code} - {response.text}")

        print("✅ Successfully posted to Slack!")


def main():
    """Main execution function"""
    print("🚀 Starting Morning Tech News Digest...")

    aggregator = NewsAggregator()

    # Fetch and aggregate news
    print("📡 Fetching news from sources...")
    top_items = aggregator.aggregate_news()

    if not top_items:
        print("⚠️  No news items found")
        return

    print(f"✅ Found {len(top_items)} top items")

    # Format message
    slack_message = aggregator.format_slack_message(top_items)

    # Post to Slack
    print("📤 Posting to Slack...")
    aggregator.post_to_slack(slack_message)

    print("🎉 Done!")


if __name__ == "__main__":
    main()
