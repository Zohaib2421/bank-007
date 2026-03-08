"""
Autonomous financial agent — the core daily pipeline.

This module orchestrates the complete agent cycle:
  1. Sync financial data from all linked Plaid accounts
  2. Recalculate budget status for the current month
  3. Update goal progress projections
  4. Calculate surplus and allocation recommendations
  5. Generate alerts based on the updated financial state
  6. Persist a run log for observability

The pipeline runs daily via APScheduler but can also be triggered manually
through the /api/agent/run endpoint.
"""

import asyncio
import logging
from datetime import datetime

from app.database import get_db
from app.services.plaid_service import sync_all_items
from app.services.budget_service import get_budget_overview
from app.services.goal_service import get_goal_progress
from app.services.allocation_service import get_allocation_recommendations
from app.services.alert_service import generate_alerts

logger = logging.getLogger(__name__)


async def run_agent_pipeline() -> dict:
    """
    Execute the full agent pipeline. Returns a summary of what was done.
    """
    db = get_db()
    run_start = datetime.utcnow()
    run_log: dict = {
        "started_at": run_start,
        "status": "running",
        "steps": {},
    }

    try:
        # Step 1: Sync all linked accounts
        logger.info("Agent: syncing financial data from Plaid...")
        sync_results = await sync_all_items()
        run_log["steps"]["plaid_sync"] = {
            "items_synced": len(sync_results),
            "results": _summarize_sync(sync_results),
        }
        logger.info(f"Agent: synced {len(sync_results)} item(s)")

        # Step 2: Recalculate budget overview
        logger.info("Agent: recalculating budget...")
        budget = await get_budget_overview()
        run_log["steps"]["budget"] = {
            "total_spent": budget["total_spent"],
            "discretionary_remaining": budget["discretionary_remaining"],
            "categories_tracked": len(budget["categories"]),
        }

        # Step 3: Update goal progress
        logger.info("Agent: updating goal progress...")
        goals = await get_goal_progress()
        goals_behind = [g for g in goals if not g["on_track"]]
        run_log["steps"]["goals"] = {
            "total_goals": len(goals),
            "goals_on_track": len(goals) - len(goals_behind),
            "goals_behind": len(goals_behind),
        }

        # Step 4: Calculate surplus allocation
        logger.info("Agent: calculating surplus allocation...")
        allocation = await get_allocation_recommendations()
        run_log["steps"]["allocation"] = {
            "total_surplus": allocation["total_surplus"],
            "allocations_count": len(allocation["allocations"]),
        }

        # Step 5: Generate alerts
        logger.info("Agent: generating alerts...")
        new_alerts = await generate_alerts()
        run_log["steps"]["alerts"] = {
            "alerts_generated": len(new_alerts),
        }

        run_log["status"] = "completed"

    except Exception as e:
        logger.error("Agent pipeline failed", exc_info=True)
        run_log["status"] = "failed"
        run_log["error"] = str(e)

    run_log["finished_at"] = datetime.utcnow()
    run_log["duration_seconds"] = (
        run_log["finished_at"] - run_start
    ).total_seconds()

    await db.agent_runs.insert_one(run_log)

    logger.info(
        f"Agent pipeline {run_log['status']} in {run_log['duration_seconds']:.1f}s"
    )

    return _serialize_run(run_log)


def _summarize_sync(sync_results: list[dict]) -> dict:
    total_txns = sum(r.get("transactions_added", 0) for r in sync_results)
    total_balances = sum(r.get("balances_updated", 0) for r in sync_results)
    errors = sum(1 for r in sync_results if r.get("error"))
    return {
        "transactions_added": total_txns,
        "balances_updated": total_balances,
        "errors": errors,
    }


def _serialize_run(run_log: dict) -> dict:
    """Convert a run log to a JSON-safe dict."""
    result = {}
    for k, v in run_log.items():
        if k == "_id":
            result["id"] = str(v)
        elif isinstance(v, datetime):
            result[k] = v.isoformat()
        else:
            result[k] = v
    return result


async def get_agent_status() -> dict:
    """Get the current agent status and last run info."""
    db = get_db()

    last_run = await db.agent_runs.find_one(
        sort=[("started_at", -1)]
    )

    total_runs = await db.agent_runs.count_documents({})
    successful_runs = await db.agent_runs.count_documents({"status": "completed"})
    failed_runs = await db.agent_runs.count_documents({"status": "failed"})

    from app.services.scheduler import get_next_run_time
    next_run = get_next_run_time()

    return {
        "agent_active": True,
        "last_run": _serialize_run(last_run) if last_run else None,
        "next_scheduled_run": next_run,
        "total_runs": total_runs,
        "successful_runs": successful_runs,
        "failed_runs": failed_runs,
    }


async def get_run_history(limit: int = 10) -> list[dict]:
    db = get_db()
    runs = []
    cursor = db.agent_runs.find().sort("started_at", -1).limit(limit)
    async for doc in cursor:
        runs.append(_serialize_run(doc))
    return runs


def run_agent_sync():
    """
    Synchronous wrapper for APScheduler.
    APScheduler calls this, which creates a new event loop iteration
    to run the async pipeline.
    """
    loop = asyncio.get_event_loop()
    if loop.is_running():
        asyncio.ensure_future(run_agent_pipeline())
    else:
        loop.run_until_complete(run_agent_pipeline())
