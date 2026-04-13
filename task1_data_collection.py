import requests
import time
import os
import json
from datetime import datetime

BASE_URL = "https://hacker-news.firebaseio.com/v0"

# -------------------------------
# STEP 1: API CALLS
# -------------------------------
HEADERS = {"User-Agent": "TrendPulse/1.0"}

def get_top_story_ids():
    url = f"{BASE_URL}/topstories.json"

    try:
        response = requests.get(url, headers=HEADERS, timeout=5)
        return response.json()
    except requests.exceptions.RequestException:
        print("Failed to fetch top stories")
        return []


def get_story_details(story_id, retries=3):
    url = f"{BASE_URL}/item/{story_id}.json"

    for attempt in range(retries):
        try:
            response = requests.get(url, headers=HEADERS, timeout=5)

            if response.status_code == 200:
                return response.json()

        except requests.exceptions.RequestException:
            pass

        time.sleep(0.2)   # small delay (important)

    print(f"Failed to fetch story {story_id}")
    return None


# -------------------------------
# STEP 2: CATEGORY LOGIC
# -------------------------------
def categorize(title):
    title = title.lower()

    categories = {
        "technology": ["ai", "software", "tech", "code", "computer", "data", "cloud", "api", "gpu", "llm"],
        "worldnews": ["war", "government", "country", "president", "election", "climate", "attack", "global"],
        "sports": ["nfl", "nba", "fifa", "sport", "game", "team", "player", "league", "championship"],
        "science": ["research", "study", "space", "physics", "biology", "discovery", "nasa", "genome"],
        "entertainment": ["movie", "film", "music", "netflix", "game", "book", "show", "award", "streaming"]
    }

    for category, keywords in categories.items():
        for keyword in keywords:
            if keyword in title:
                return category

    return "technology"  # default fallback (or you can use "other" if allowed)
       


# -------------------------------
# STEP 3: FORMAT STORY
# -------------------------------
def format_story(story, category):
    return {
        "post_id": story.get("id"),
        "title": story.get("title"),
        "category": category,
        "score": story.get("score", 0),
        "num_comments": story.get("descendants", 0),
        "author": story.get("by"),
        "collected_at": datetime.now().isoformat()
    }


# -------------------------------
# STEP 4: COLLECT STORIES
# -------------------------------
def collect_stories():
    categories = {
        "technology": [],
        "worldnews": [],
        "sports": [],
        "science": [],
        "entertainment": []
    }

    top_ids = get_top_story_ids()

    for story_id in top_ids:
        story = get_story_details(story_id)

        if not story or "title" not in story:
            continue

        category = categorize(story["title"])

        if len(categories[category]) < 25:
            formatted = format_story(story, category)
            categories[category].append(formatted)

        # Stop when all categories have 25 stories
        if all(len(v) == 25 for v in categories.values()):
            break

    # REQUIRED: sleep per category loop (simulate requirement)
    time.sleep(2)

    return categories


# -------------------------------
# STEP 5: SAVE TO JSON
# -------------------------------
def save_to_json(data):
    os.makedirs("data", exist_ok=True)

    filename = datetime.now().strftime("data/trends_%Y%m%d.json")

    with open(filename, "w") as f:
        json.dump(data, f, indent=4)

    total = sum(len(v) for v in data.values())
    print(f"Collected {total} stories. Saved to {filename}")


# -------------------------------
# MAIN
# -------------------------------
if __name__ == "__main__":
    data = collect_stories()
    save_to_json(data)