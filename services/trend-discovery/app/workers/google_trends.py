import httpx
from shared.utils.logger import get_logger

logger = get_logger("trends.google")

GOOGLE_TRENDS_URL = "https://trends.google.com/trending/rss?geo=US"


async def fetch_google_trends(keywords: list[str] = None) -> list[dict]:
    """Fetch trending topics from Google Trends RSS."""
    trends = []
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(GOOGLE_TRENDS_URL)
            if resp.status_code == 200:
                import xml.etree.ElementTree as ET
                root = ET.fromstring(resp.text)
                for item in root.findall(".//item"):
                    title = item.findtext("title", "")
                    traffic = item.findtext("{https://trends.google.com/trending/rss}approx_traffic", "0")
                    traffic_num = int(traffic.replace("+", "").replace(",", "")) if traffic.replace("+", "").replace(",", "").isdigit() else 0
                    trends.append({
                        "title": title,
                        "source": "google_trends",
                        "score": min(traffic_num / 10000, 10.0),
                        "url": item.findtext("link", ""),
                        "metadata": {"traffic": traffic}
                    })
        logger.info(f"Fetched {len(trends)} trends from Google Trends")
    except Exception as e:
        logger.error(f"Google Trends fetch failed: {e}")
    return trends
