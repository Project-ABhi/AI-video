"""
Celery tasks for the AutoContentAI pipeline.
Run worker: celery -A shared.config.celery_tasks worker --loglevel=info
Run beat:   celery -A shared.config.celery_tasks beat --loglevel=info
"""
import asyncio
from shared.config.celery_app import celery_app
from shared.utils.logger import get_logger

logger = get_logger("celery.tasks")


def run_async(coro):
    """Helper to run async code in sync Celery tasks."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(name="tasks.fetch_all_trends")
def fetch_all_trends():
    """Fetch trends from all sources for all active niches."""
    from services.trend_discovery.app.workers.google_trends import fetch_google_trends
    from services.trend_discovery.app.workers.reddit import fetch_reddit_trends
    from services.trend_discovery.app.workers.hackernews import fetch_hackernews_trends
    from services.trend_discovery.app.workers.rss_feeds import fetch_rss_trends

    async def _fetch():
        all_trends = []
        all_trends.extend(await fetch_google_trends())
        all_trends.extend(await fetch_reddit_trends())
        all_trends.extend(await fetch_hackernews_trends())
        all_trends.extend(await fetch_rss_trends())
        return all_trends

    trends = run_async(_fetch())
    logger.info(f"Celery: Fetched {len(trends)} total trends")
    return {"count": len(trends)}


@celery_app.task(name="tasks.auto_generate_scripts")
def auto_generate_scripts():
    """Pick top unused trends and generate scripts for them."""
    from services.script_generation.app.workers.generator import generate_script

    async def _generate():
        # In production, query DB for top "new" trends
        # For now, this is a placeholder that shows the flow
        logger.info("Auto script generation triggered - requires DB integration")
        return {"generated": 0}

    result = run_async(_generate())
    return result


@celery_app.task(name="tasks.full_pipeline")
def full_pipeline(topic: str, niche: str = "Technology News", video_type: str = "short", duration: int = 60):
    """
    Full content creation pipeline:
    Trend → Script → Voice → Images → Video → Thumbnail → SEO → Publish
    """
    from services.script_generation.app.workers.generator import generate_script

    async def _pipeline():
        logger.info(f"Pipeline started: {topic} ({niche})")

        # Step 1: Generate script
        script = await generate_script(topic, niche, video_type, duration)
        if not script:
            logger.error("Pipeline failed at script generation")
            return {"status": "failed", "step": "script"}

        logger.info(f"Script generated: {script.get('title')}")
        # Steps 2-7 will be added in Phase 3
        return {"status": "script_ready", "title": script.get("title")}

    return run_async(_pipeline())
