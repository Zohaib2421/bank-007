from fastapi import APIRouter, HTTPException

from app.models.budget import AlertResponse
from app.services.alert_service import generate_alerts, get_alerts, mark_alert_read

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertResponse])
async def list_alerts(
    type: str | None = None,
    read: bool | None = None,
    limit: int = 50,
):
    return await get_alerts(alert_type=type, read=read, limit=limit)


@router.patch("/{alert_id}/read")
async def mark_read(alert_id: str):
    updated = await mark_alert_read(alert_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"status": "marked_read"}


@router.post("/generate")
async def trigger_alert_generation():
    """Manually trigger alert generation (normally called by the daily job)."""
    alerts = await generate_alerts()
    return {"alerts_generated": len(alerts)}
