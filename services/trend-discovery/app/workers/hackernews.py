import httpx

try:
    from shared.utils.logger import get_logger
    logger = get_logger("trends.hackernews")
except ImportError:
    import logging
    logger = logging.getLogger("trends.hackernews")

HN_TOP = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM = "https://hacker-news.firebaseio.com/v0/item/{}.json"


async def fetch_hackernews_trends(limit: int = 20) -> list[dict]:
    """Fetch top stories from Hacker News."""
    trends = []
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(HN_TOP)
            if resp.status_code != 200:
                return trends
            story_ids = resp.json()[:limit]
            for sid in story_ids:
                item_resp = await client.get(HN_ITEM.format(sid))
                if item_resp.status_code == 200:
                    item = item_resp.json()
                    if item and item.get("title"):
                        score = item.get("score", 0)
                        trends.append({
                            "title": item["title"],
                            "source": "hackernews",
                            "score": min(score / 100, 10.0),
                            "url": item.get("url", f"https://news.ycombinator.com/item?id={sid}"),
                            "metadata": {"hn_id": sid, "points": score, "comments": item.get("descendants", 0)}
                        })
        logger.info(f"Fetched {len(trends)} trends from HackerNews")
    except Exception as e:
        logger.error(f"HackerNews fetch failed: {e}")
    return trends
