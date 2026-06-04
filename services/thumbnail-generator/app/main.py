import sys
sys.path.insert(0, "/app")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from app.api.routes import router

app = FastAPI(title="AutoContentAI - Thumbnail Generator", version="1.0.0", docs_url="/docs")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"service": "thumbnail-generator", "status": "healthy", "timestamp": datetime.utcnow()}
