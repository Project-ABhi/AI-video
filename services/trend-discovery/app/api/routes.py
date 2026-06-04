from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from shared.db.database import get_db
from shared.schemas.base import APIResponse
from app.models.trend import Trend, Niche
from app.schemas.trend import TrendOut, TrendFetchRequest, NicheOut
from app.workers.google_trends import fetch_google_trends
from app.workers.reddit import fetch_reddit_trends
from app.workers.hackernews import fetch_hackernews_trends
from app.workers.rss_feeds import fetch_rss_trends
from shared.utils.logger import get_logger

logger = get_logger("trends.api")
router = APIRouter(tags=["trends"])


@router.get("/trends", response_model=APIResponse)
async def get_trends(
    niche: str = None,
    status: str = "new",
    limit: int = Query(20, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get discovered trends, optionally filtered by niche."""
    query = select(Trend).order_by(desc(Trend.score)).limit(limit)
    if status:
        query = query.where(Trend.status == status)
    if niche:
        niche_row = (await db.execute(select(Niche).where(Niche.name == niche))).scalar_one_or_none()
        if niche_row:
            query = query.where(Trend.niche_id == niche_row.id)
    result = await db.execute(query)
    trends = [TrendOut.model_validate(t) for t in result.scalars().all()]
    return APIResponse(data=[t.model_dump(mode="json") for t in trends])


@router.post("/trends/fetch", response_model=APIResponse)
async def fetch_trends(req: TrendFetchRequest = None, db: AsyncSession = Depends(get_db)):
    """Fetch trends from all sources and store in DB."""
    if req is None:
        req = TrendFetchRequest()

    sources = req.sources or ["google_trends", "reddit", "hackernews", "rss"]
    all_trends = []

    # Get niche_id if specified
    niche_id = None
    if req.niche:
        niche_row = (await db.execute(select(Niche).where(Niche.name == req.niche))).scalar_one_or_none()
        if niche_row:
            niche_id = niche_row.id

    # Fetch from sources
    if "google_trends" in sources:
        all_trends.extend(await fetch_google_trends())
    if "reddit" in sources:
        all_trends.extend(await fetch_reddit_trends(niche=req.niche))
    if "hackernews" in sources:
        all_trends.extend(await fetch_hackernews_trends())
    if "rss" in sources:
        all_trends.extend(await fetch_rss_trends(niche=req.niche))

    # Deduplicate by title similarity
    seen = set()
    unique = []
    for t in all_trends:
        key = t["title"].lower().strip()[:50]
        if key not in seen:
            seen.add(key)
            unique.append(t)

    # Store in DB
    stored = 0
    for t in unique:
        # Check if already exists
        existing = (await db.execute(select(Trend).where(Trend.title == t["title"]))).scalar_one_or_none()
        if not existing:
            trend = Trend(
                title=t["title"],
                source=t["source"],
                score=t["score"],
                url=t.get("url"),
                metadata_=t.get("metadata", {}),
                niche_id=niche_id,
            )
            db.add(trend)
            stored += 1
    await db.commit()

    logger.info(f"Fetched {len(all_trends)} trends, stored {stored} new")
    return APIResponse(message=f"Fetched {len(all_trends)} trends, stored {stored} new", data={"total_fetched": len(all_trends), "stored": stored})


@router.get("/niches", response_model=APIResponse)
async def get_niches(db: AsyncSession = Depends(get_db)):
    """Get all configured niches."""
    result = await db.execute(select(Niche).where(Niche.is_active == True))
    niches = [NicheOut.model_validate(n) for n in result.scalars().all()]
    return APIResponse(data=[n.model_dump() for n in niches])


@router.patch("/trends/{trend_id}/status")
async def update_trend_status(trend_id: str, status: str = Query(...), db: AsyncSession = Depends(get_db)):
    """Mark trend as used/rejected."""
    trend = (await db.execute(select(Trend).where(Trend.id == trend_id))).scalar_one_or_none()
    if not trend:
        return APIResponse(success=False, message="Trend not found")
    trend.status = status
    await db.commit()
    return APIResponse(message=f"Trend status updated to {status}")
