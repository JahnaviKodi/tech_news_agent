"""
Tech News Summariser Agent
ToolCallingAgent built with smolagents.

Tools:
  - search_news       : searches for latest tech news headlines via DuckDuckGo
  - fetch_article     : fetches and cleans a news article page
  - save_summary      : saves the final digest to a .txt file

Setup:
    1. Register free at huggingface.co → Settings → Tokens → New token (read access)

    Windows:
        set HF_TOKEN=your_hf_token

    Mac/Linux:
        export HF_TOKEN=your_hf_token

    python news_agent.py
"""

import os
import re
import requests
from datetime import datetime
from smolagents import ToolCallingAgent, tool, InferenceClientModel, DuckDuckGoSearchTool


# ─────────────────────────────────────────────────────────────────────
# Tool 1 — News search
# ─────────────────────────────────────────────────────────────────────
@tool
def search_news(topic: str, max_results: int = 5) -> str:
    """Searches for the latest news headlines on a given tech topic using
    DuckDuckGo and returns titles and URLs, one per line in the format:
    title | url

    Args:
        topic: The tech topic to search news for, e.g. 'artificial intelligence'.
        max_results: Maximum number of news results to return.
    """
    from duckduckgo_search import DDGS

    try:
        with DDGS() as ddgs:
            results = list(ddgs.news(
                keywords=topic,
                region="wt-wt",
                safesearch="off",
                timelimit="d",      # last 24 hours only
                max_results=max_results,
            ))
    except Exception as e:
        return f"SEARCH_ERROR: {e}"

    if not results:
        return f"No news found for topic: {topic}"

    lines = []
    for r in results:
        title = (r.get("title") or "").strip()
        url   = (r.get("url") or "").strip()
        body  = (r.get("body") or "").strip()
        lines.append(f"{title} | {url} | {body[:200]}")

    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────
# Tool 2 — Article fetcher with noise stripping
# ─────────────────────────────────────────────────────────────────────
@tool
def fetch_article(url: str) -> str:
    """Fetches a news article URL and returns the cleaned article text,
    stripping navigation, ads, and footer noise. Returns FETCH_ERROR:<reason>
    if the page cannot be fetched or is too short to be useful.

    Args:
        url: The full URL of the news article.
    """
    try:
        resp = requests.get(
            url, timeout=10,
            headers={"User-Agent": "Mozilla/5.0"},
            allow_redirects=True,
        )
        resp.raise_for_status()
        html = resp.text
    except Exception as e:
        return f"FETCH_ERROR: {e}"

    # Strip HTML tags
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()

    if len(text) < 100:
        return "FETCH_ERROR: article too short or unreadable"

    # Return first 2000 chars — enough for summarisation
    return text[:2000]


# ─────────────────────────────────────────────────────────────────────
# Tool 3 — Save digest to file
# ─────────────────────────────────────────────────────────────────────
@tool
def save_summary(content: str) -> str:
    """Saves the final news digest to a timestamped .txt file in the
    current directory.

    Args:
        content: The full news digest text to save.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    filename  = f"tech_news_{timestamp}.txt"

    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Saved to {filename}"
    except Exception as e:
        return f"SAVE_ERROR: {e}"


# ─────────────────────────────────────────────────────────────────────
# Agent setup
# ─────────────────────────────────────────────────────────────────────
def build_agent() -> ToolCallingAgent:
    model = InferenceClientModel(
        model_id="meta-llama/Llama-3.3-70B-Instruct",
        timeout=180,
    )

    agent = ToolCallingAgent(
        tools=[
            search_news,
            fetch_article,
            save_summary,
        ],
        model=model,
        max_steps=10,
    )
    return agent


# ─────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────
def main():
    agent = build_agent()

    today = datetime.now().strftime("%B %d, %Y")

    task = f"""
    Today is {today}. Your job is to create a clean tech news digest.

    Step 1: Call search_news for each of these topics one at a time:
      - "artificial intelligence"
      - "software engineering"
      - "cybersecurity"
      - "cloud computing"
      - "robotics"

    Each call returns results as: title | url | snippet
    Collect all results across all topics.

    Step 2: Pick the 5 most interesting and recent stories across all topics.
    For each, call fetch_article(url) to get the full article text.
    If fetch_article returns FETCH_ERROR, use the snippet from Step 1 instead.

    Step 3: Write a clean digest in this format:

    ========================================
    TECH NEWS DIGEST — {today}
    ========================================

    For each story:
    [NUMBER]. [TITLE]
    Category : [topic category]
    Summary  : [2-3 sentence summary in plain English]
    Source   : [url]

    ----------------------------------------

    At the end add:
    QUICK TAKEAWAY: [2-3 sentences on the biggest overall trend across today's stories]

    Step 4: Print the full digest to terminal using print().
    Step 5: Call save_summary with the full digest text to save it to a file.
    Step 6: Call final_answer with the digest text.
    """

    result = agent.run(task)

    print("\n" + "=" * 60)
    print("FINAL DIGEST")
    print("=" * 60)
    print(result)


if __name__ == "__main__":
    main()
