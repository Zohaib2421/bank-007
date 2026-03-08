from datetime import datetime

from app.database import get_db


async def get_all_goals() -> list[dict]:
    db = get_db()
    goals = []
    async for doc in db.goals.find({"user_id": "default_user"}):
        doc["id"] = str(doc.pop("_id"))
        goals.append(doc)
    return goals


async def get_goal_progress() -> list[dict]:
    """Calculate progress and projections for all goals."""
    goals = await get_all_goals()
    now = datetime.utcnow()

    results = []
    for goal in goals:
        target = goal["target_amount"]
        current = goal["current_amount"]
        pct = (current / target * 100) if target > 0 else 0

        target_date_str = goal.get("target_date")
        monthly_needed = None
        projected_date = None
        on_track = True

        if target_date_str:
            try:
                target_dt = datetime.strptime(target_date_str, "%Y-%m-%d")
                months_left = _months_between(now, target_dt)
                remaining = target - current

                if remaining <= 0:
                    on_track = True
                    monthly_needed = 0
                elif months_left <= 0:
                    on_track = False
                    monthly_needed = remaining
                else:
                    monthly_needed = round(remaining / months_left, 2)
                    on_track = monthly_needed > 0
            except ValueError:
                pass

        if current > 0 and target > current:
            months_of_history = await _get_contribution_months(goal.get("id", ""))
            if months_of_history and months_of_history > 0:
                avg_monthly = current / months_of_history
                if avg_monthly > 0:
                    remaining_months = (target - current) / avg_monthly
                    proj = datetime(
                        now.year + int((now.month + remaining_months - 1) // 12),
                        int((now.month + remaining_months - 1) % 12) + 1,
                        1,
                    )
                    projected_date = proj.strftime("%Y-%m-%d")

                    if target_date_str:
                        try:
                            target_dt = datetime.strptime(target_date_str, "%Y-%m-%d")
                            on_track = proj <= target_dt
                        except ValueError:
                            pass

        results.append({
            "id": goal.get("id", ""),
            "name": goal["name"],
            "type": goal["type"],
            "target_amount": target,
            "current_amount": current,
            "percentage_complete": round(pct, 1),
            "target_date": target_date_str,
            "projected_completion_date": projected_date,
            "monthly_contribution_needed": monthly_needed,
            "on_track": on_track,
            "priority": goal.get("priority", 1),
        })

    return results


async def update_goal_amount(goal_id: str, amount: float) -> bool:
    """Add amount to a goal's current_amount."""
    from bson import ObjectId

    db = get_db()
    result = await db.goals.update_one(
        {"_id": ObjectId(goal_id)},
        {"$inc": {"current_amount": amount}, "$set": {"updated_at": datetime.utcnow()}},
    )
    return result.modified_count > 0


def _months_between(start: datetime, end: datetime) -> float:
    return (end.year - start.year) * 12 + (end.month - start.month)


async def _get_contribution_months(goal_id: str) -> float | None:
    """Estimate how many months a goal has been active based on created_at."""
    from bson import ObjectId

    db = get_db()
    try:
        goal = await db.goals.find_one({"_id": ObjectId(goal_id)})
    except Exception:
        return None
    if not goal or "created_at" not in goal:
        return None
    created = goal["created_at"]
    now = datetime.utcnow()
    months = _months_between(created, now)
    return max(months, 1)
