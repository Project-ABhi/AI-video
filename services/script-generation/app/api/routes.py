from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from shared.db.database import get_db
from shared.schemas.base import APIResponse
from app.models.script import Script
from app.schemas.script import ScriptGenerateRequest, ScriptOut
from app.workers.generator import generate_script
from shared.utils.logger import get_logger

logger = get_logger("script.api")
router = APIRouter(tags=["scripts"])


@router.post("/scripts/generate", response_model=APIResponse)
async def create_script(req: ScriptGenerateRequest, db: AsyncSession = Depends(get_db)):
    """Generate a new script using AI."""
    result = await generate_script(
        topic=req.topic, niche=req.niche, video_type=req.video_type,
        duration=req.duration, use_ollama=req.use_ollama,
    )
    if not result:
        raise HTTPException(status_code=500, detail="Script generation failed. Check AI provider.")

    script = Script(
        title=result.get("title", req.topic),
        hook=result.get("hook", ""),
        body=result.get("body", ""),
        cta=result.get("cta", ""),
        video_type=req.video_type,
        duration_seconds=req.duration,
        model_used=result.get("model_used", "unknown"),
        trend_id=req.trend_id,
        metadata_={"hashtags": result.get("hashtags", []), "tags": result.get("tags", []), "description": result.get("description", "")},
    )
    db.add(script)
    await db.commit()
    await db.refresh(script)

    logger.info(f"Generated script: {script.title} (model: {script.model_used})")
    return APIResponse(message="Script generated", data={
        "id": str(script.id),
        "title": script.title,
        "hook": script.hook,
        "body": script.body,
        "cta": script.cta,
        "hashtags": result.get("hashtags", []),
        "description": result.get("description", ""),
        "model_used": script.model_used,
    })


@router.get("/scripts", response_model=APIResponse)
async def list_scripts(status: str = None, limit: int = Query(20, le=100), db: AsyncSession = Depends(get_db)):
    """List generated scripts."""
    query = select(Script).order_by(desc(Script.created_at)).limit(limit)
    if status:
        query = query.where(Script.status == status)
    result = await db.execute(query)
    scripts = [ScriptOut.model_validate(s).model_dump(mode="json") for s in result.scalars().all()]
    return APIResponse(data=scripts)


@router.get("/scripts/{script_id}", response_model=APIResponse)
async def get_script(script_id: str, db: AsyncSession = Depends(get_db)):
    """Get a single script by ID."""
    script = (await db.execute(select(Script).where(Script.id == script_id))).scalar_one_or_none()
    if not script:
        raise HTTPException(status_code=404, detail="Script not found")
    return APIResponse(data=ScriptOut.model_validate(script).model_dump(mode="json"))


@router.patch("/scripts/{script_id}/status")
async def update_script_status(script_id: str, status: str = Query(...), db: AsyncSession = Depends(get_db)):
    """Approve/reject a script."""
    script = (await db.execute(select(Script).where(Script.id == script_id))).scalar_one_or_none()
    if not script:
        raise HTTPException(status_code=404, detail="Script not found")
    script.status = status
    await db.commit()
    return APIResponse(message=f"Script status updated to {status}")
