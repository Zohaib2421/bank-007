import logging

from fastapi import APIRouter, HTTPException

from app.services.agent import get_agent_status, get_run_history, run_agent_pipeline

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agent", tags=["agent"])


@router.get("/status")
async def agent_status():
    return await get_agent_status()


@router.get("/history")
async def agent_history(limit: int = 10):
    return await get_run_history(limit)


@router.post("/run")
async def trigger_agent_run():
    """Manually trigger the agent pipeline."""
    try:
        result = await run_agent_pipeline()
        return result
    except Exception as e:
        logger.error("Manual agent run failed", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
