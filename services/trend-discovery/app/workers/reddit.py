import httpx
from shared.utils.logger import get_logger

logger = get_logger("trends.reddit")

SUBREDDITS = {
    "AI": ["artificial", "MachineLearning", "ChatGPT"],
    "DevOps": ["devops", "docker", "kubernetes"],
    "AWS": ["aws", "amazonwebservices"],
    "Linux": ["linux", "linuxadmin"],
    "Kubernetes": ["kubernetes"],
    "Cyber Security": ["netsec", "cybersecurity"],
    "Programming": ["programming", "Python", "golang"],
    "Technology News": ["technology", "tech"],
    "Cloud Computing": ["cloudcomputing", "serverless"],
    "Finance": ["investing", "stocks"],
    "Motivation": ["getmotivated", "productivity"],
    "Health": ["fitness", "nutrition"],
    "Education": ["learnprogramming", "education"],
}


async def fetch_reddit_trends(niche: str = None, client_id: str = "", client_secret: str = "") -> list[dict]:
    """Fetch hot posts from relevant subreddits."""
    trends = []
    subreddits = SUBREDDITS.get(niche, [s for subs in SUBREDDITS.values() for s in subs[:1]]) if niche else ["technology", "programming"]

    headers = {"User-Agent": "AutoContentAI/1.0"}
    auth = None
    if client_id and client_secret:
        # Get OAuth token
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                token_resp = await client.post(
                    "https://www.reddit.com/api/v1/access_token",
                    data={"grant_type": "client_credentials"},
                    auth=(client_id, client_secret),
                    headers=headers,
                )
                if token_resp.status_code == 200:
                    token = token_resp.json().get("access_token")
                    headers["Authorization"] = f"Bearer {token}"
        except Exception:
            pass

    try:
        async with httpx.AsyncClient(timeout=15, headers=headers) as client:
            for sub in subreddits[:3]:
                url = f"https://www.reddit.com/r/{sub}/hot.json?limit=10"
                resp = await client.get(url)
                if resp.status_code == 200:
                    posts = resp.json().get("data", {}).get("children", [])
                    for post in posts:
                        d = post["data"]
                        score = d.get("score", 0)
                        trends.append({
                            "title": d.get("title", ""),
                            "source": "reddit",
                            "score": min(score / 1000, 10.0),
                            "url": f"https://reddit.com{d.get('permalink', '')}",
                            "metadata": {"subreddit": sub, "upvotes": score, "comments": d.get("num_comments", 0)}
                        })
        logger.info(f"Fetched {len(trends)} trends from Reddit")
    except Exception as e:
        logger.error(f"Reddit fetch failed: {e}")
    return trends
