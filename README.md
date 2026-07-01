# Tech News Summariser Agent

A ToolCallingAgent built with [smolagents](https://github.com/huggingface/smolagents) that autonomously searches, fetches, and summarises today's top tech news into a clean digest — printed to terminal and saved to a file.

## What it does

1. Searches for latest news across 5 tech topics: AI, Software Engineering, Cybersecurity, Cloud Computing, Robotics
2. Picks the 5 most interesting stories
3. Fetches each article and strips noise
4. Writes a clean digest with summaries and a final takeaway
5. Prints to terminal and saves to a timestamped `.txt` file

## Architecture

`ToolCallingAgent` orchestrating 3 tools:

| Tool | Purpose |
|---|---|
| `search_news` | Searches DuckDuckGo News for last 24 hours |
| `fetch_article` | Fetches and cleans article text |
| `save_summary` | Saves digest to a timestamped .txt file |

## Why ToolCallingAgent?

This task is sequential and single-action per step — search, fetch, summarise, save. No loops or complex logic needed. `ToolCallingAgent` handles this cleanly with one JSON tool call per step, which is exactly what it's designed for.

## Setup

### 1. Get HuggingFace token

Register at [huggingface.co](https://huggingface.co/join) → Settings → Tokens → New token (read access, free)

### 2. Install dependencies

```bash
git clone https://github.com/<your-username>/tech-news-agent.git
cd tech-news-agent
python -m venv venv

# Mac/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Set environment variable

**Windows:**
```
set HF_TOKEN=your_hf_token
```

**Mac/Linux:**
```bash
export HF_TOKEN=your_hf_token
```

### 4. Run

```bash
python news_agent.py
```

## Example output

```
========================================
TECH NEWS DIGEST — July 01, 2026
========================================

1. OpenAI Releases New Model With Improved Reasoning
Category : Artificial Intelligence
Summary  : OpenAI has announced a new model that significantly improves
           multi-step reasoning tasks. The model outperforms previous
           versions on standard benchmarks.
Source   : https://...

----------------------------------------

QUICK TAKEAWAY: AI model releases continue to dominate tech news, with
major labs pushing reasoning capabilities as the next frontier.
```

## Stack

- [smolagents](https://github.com/huggingface/smolagents)
- [Llama-3.3-70B-Instruct](https://huggingface.co/meta-llama/Llama-3.3-70B-Instruct) via HF Inference API
- [DuckDuckGo Search](https://pypi.org/project/duckduckgo-search/)
- Python 3.11+

## License

MIT
