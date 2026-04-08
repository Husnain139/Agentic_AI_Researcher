import asyncio
import os
from typing import Dict, List

from aiolimiter import AsyncLimiter
from tenacity import retry, stop_after_attempt, wait_exponential
from dotenv import load_dotenv

from utils import (
    scrape_with_brightdata,
    clean_html_to_text,
    summarize_with_anthropic_news_script,
)

load_dotenv()

_rate_limiter = AsyncLimiter(5, 1)  # 5 requests/second


def _generate_reddit_url(topic: str) -> str:
    """Generate a Reddit search URL for a topic."""
    from urllib.parse import quote_plus
    q = quote_plus(topic)
    return f"https://www.reddit.com/search/?q={q}&sort=new"


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10)
)
async def scrape_reddit_topics(topics: List[str]) -> Dict[str, str]:
    """Scrape and analyze Reddit discussions for a list of topics."""
    results = {}

    for topic in topics:
        async with _rate_limiter:
            try:
                url = _generate_reddit_url(topic)
                html = scrape_with_brightdata(url)
                clean_text = clean_html_to_text(html)
                summary = summarize_with_anthropic_news_script(
                    api_key=os.getenv("GROQ_API_KEY"),
                    headlines=clean_text
                )
                results[topic] = summary
            except Exception as e:
                results[topic] = f"Error: {str(e)}"
            await asyncio.sleep(1)

    return {"reddit_analysis": results}