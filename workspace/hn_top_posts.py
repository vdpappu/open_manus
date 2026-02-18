"""
Hacker News Top Posts Fetcher

Fetches and displays the top posts from Hacker News using their API.
"""

import requests
import json

def get_top_posts(num_posts=5):
    """
    Fetch top posts from Hacker News.
    
    Args:
        num_posts (int): Number of top posts to fetch (default: 5)
    """
    try:
        # Get list of top story IDs
        print("Fetching top stories from Hacker News...\n")
        response = requests.get('https://hacker-news.firebaseio.com/v0/topstories.json')
        top_story_ids = response.json()[:num_posts]
        
        print("=" * 80)
        print(f"TOP {num_posts} POSTS ON HACKER NEWS")
        print("=" * 80)
        
        # Fetch details for each story
        for i, story_id in enumerate(top_story_ids, 1):
            story_response = requests.get(f'https://hacker-news.firebaseio.com/v0/item/{story_id}.json')
            story = story_response.json()
            
            print(f"\n{i}. {story.get('title', 'N/A')}")
            print("-" * 80)
            print(f"   By: {story.get('by', 'Unknown')}")
            print(f"   Points: {story.get('score', 0)} | Comments: {story.get('descendants', 0)}")
            
            if 'url' in story:
                print(f"   Link: {story['url']}")
            else:
                print(f"   Discussion: https://news.ycombinator.com/item?id={story_id}")
            
            # Show text preview if it's a text post
            if 'text' in story and story['text']:
                text_preview = story['text'][:150].replace('<p>', '').replace('</p>', '')
                print(f"   Preview: {text_preview}...")
        
        print("\n" + "=" * 80)
        
    except Exception as e:
        print(f"Error fetching Hacker News data: {e}")
        print("\nMake sure you have 'requests' installed: pip install requests")


if __name__ == "__main__":
    # You can change the number of posts to fetch
    get_top_posts(10)
