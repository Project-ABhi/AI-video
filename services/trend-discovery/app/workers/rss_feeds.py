import httpx
import xml.etree.ElementTree as ET
from shared.utils.logger import get_logger

logger = get_logger("trends.rss")

RSS_FEEDS = {
    "AI": ["https://feeds.feedburner.com/AITopics", "https://news.mit.edu/rss/topic/artificial-intelligence2"],
    "DevOps": ["https://www.techrepublic.com/rssfeeds/topic/developer/"],
    "Technology News": ["https://techcrunch.com/feed/", "https://feeds.arstechnica.com/arstechnica/technology-lab"],
    "Cyber Security": ["https://feeds.feedburner.com/TheHackersNews"],
    "Cloud Computing": ["https://aws.amazon.com/blogs/aws/feed/"],
    "Programming": ["https://dev.to/feed"],
}


async def fetch_rss_trends(niche: str = None) -> list[dict]:
    """Fetch latest articles from RSS feeds."""
    trends = []
    feeds = RSS_FEEDS.get(niche, []) if niche else [f for feeds in RSS_FEEDS.values() for f in feeds[:1]]

    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
        for feed_url in feeds:
            try:
                resp = await client.get(feed_url)
                if resp.status_code != 200:
                    continue
                root = ET.fromstring(resp.text)
                for item in root.findall(".//item")[:5]:
                    title = item.findtext("title", "")
                    if title:
                        trends.append({
                            "title": title,
                            "source": "rss",
                            "score": 5.0,
                            "url": item.findtext("link", ""),
                            "metadata": {"feed": feed_url, "pubDate": item.findtext("pubDate", "")}
                        })
            except Exception as e:
                logger.warning(f"RSS feed {feed_url} failed: {e}")

    logger.info(f"Fetched {len(trends)} trends from RSS feeds")
    return trends
