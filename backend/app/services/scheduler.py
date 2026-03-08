"""
APScheduler configuration for the daily agent pipeline.

The scheduler runs inside the FastAPI process and triggers the agent
pipeline at a configurable time each day (default: 6:00 AM UTC).
"""

import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from app.config import settings

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def _run_pipeline():
    from app.services.agent import run_agent_pipeline
    await run_agent_pipeline()


def start_scheduler():
    """Start the scheduler with the daily agent job."""
    scheduler.add_job(
        _run_pipeline,
        trigger=CronTrigger(
            hour=settings.agent_schedule_hour,
            minute=settings.agent_schedule_minute,
        ),
        id="daily_agent_pipeline",
        name="Daily Financial Agent Pipeline",
        replace_existing=True,
    )

    scheduler.start()
    logger.info(
        f"Scheduler started — agent will run daily at "
        f"{settings.agent_schedule_hour:02d}:{settings.agent_schedule_minute:02d} UTC"
    )


def stop_scheduler():
    """Gracefully shut down the scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped")


def get_next_run_time() -> str | None:
    """Get the next scheduled run time as an ISO string."""
    job = scheduler.get_job("daily_agent_pipeline")
    if job and job.next_run_time:
        return job.next_run_time.isoformat()
    return None
