import logging
from datetime import datetime

from app.database import get_db
from app.schemas.alert import alert_schema
from app.services.budget_service import get_budget_overview
from app.services.goal_service import get_goal_progress
from app.services.allocation_service import calculate_surplus

logger = logging.getLogger(__name__)

BUDGET_WARNING_THRESHOLD = 80
SPENDING_SPIKE_MULTIPLIER = 2.0
LARGE_TRANSACTION_THRESHOLD = 500


async def generate_alerts() -> list[dict]:
    """
    Run all alert checks and persist new alerts.
    Returns the list of newly created alerts.
    """
    new_alerts = []

    budget_alerts = await _check_budget_warnings()
    new_alerts.extend(budget_alerts)

    spike_alerts = await _check_spending_spikes()
    new_alerts.extend(spike_alerts)

    goal_alerts = await _check_goal_status()
    new_alerts.extend(goal_alerts)

    surplus_alerts = await _check_surplus()
    new_alerts.extend(surplus_alerts)

    large_txn_alerts = await _check_large_transactions()
    new_alerts.extend(large_txn_alerts)

    if new_alerts:
        db = get_db()
        await db.alerts.insert_many(new_alerts)

    return new_alerts


async def get_alerts(
    alert_type: str | None = None,
    read: bool | None = None,
    limit: int = 50,
) -> list[dict]:
    db = get_db()
    query: dict = {"user_id": "default_user"}
    if alert_type:
        query["type"] = alert_type
    if read is not None:
        query["read"] = read

    alerts = []
    cursor = db.alerts.find(query).sort("created_at", -1).limit(limit)
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        doc["created_at"] = doc["created_at"].isoformat() if isinstance(doc["created_at"], datetime) else str(doc["created_at"])
        alerts.append(doc)
    return alerts


async def mark_alert_read(alert_id: str) -> bool:
    from bson import ObjectId

    db = get_db()
    result = await db.alerts.update_one(
        {"_id": ObjectId(alert_id)},
        {"$set": {"read": True}},
    )
    return result.modified_count > 0


async def _check_budget_warnings() -> list[dict]:
    """Generate alerts for categories approaching or exceeding budget."""
    alerts = []
    try:
        overview = await get_budget_overview()
    except Exception:
        logger.warning("Could not compute budget overview for alerts", exc_info=True)
        return alerts

    for cat in overview["categories"]:
        if cat["status"] == "over_budget":
            alerts.append(alert_schema(
                alert_type="budget_warning",
                severity="critical",
                title=f"{cat['category_name']} over budget",
                message=f"You've spent ${cat['amount_spent']:.2f} of your ${cat['monthly_limit']:.2f} budget for {cat['category_name']} — ${abs(cat['remaining']):.2f} over limit.",
                metadata={"category": cat["category_name"], "spent": cat["amount_spent"], "limit": cat["monthly_limit"]},
            ))
        elif cat["status"] == "warning":
            alerts.append(alert_schema(
                alert_type="budget_warning",
                severity="warning",
                title=f"{cat['category_name']} approaching limit",
                message=f"You've used {cat['percentage_used']:.0f}% of your {cat['category_name']} budget (${cat['amount_spent']:.2f} of ${cat['monthly_limit']:.2f}).",
                metadata={"category": cat["category_name"], "spent": cat["amount_spent"], "limit": cat["monthly_limit"]},
            ))

    return alerts


async def _check_spending_spikes() -> list[dict]:
    """Detect daily spending that exceeds 2x the category's daily average."""
    alerts = []
    db = get_db()
    now = datetime.utcnow()
    today = now.strftime("%Y-%m-%d")
    month_start = f"{now.year:04d}-{now.month:02d}-01"
    days_elapsed = max(now.day - 1, 1)

    monthly_spending: dict[str, float] = {}
    today_spending: dict[str, float] = {}

    cursor = db.transactions.find({
        "date": {"$gte": month_start},
        "pending": False,
    })

    async for txn in cursor:
        if txn["amount"] <= 0:
            continue
        pfc = txn.get("personal_finance_category")
        category = pfc.get("primary", "OTHER") if pfc else "OTHER"

        monthly_spending[category] = monthly_spending.get(category, 0) + txn["amount"]
        if txn["date"] == today:
            today_spending[category] = today_spending.get(category, 0) + txn["amount"]

    for category, today_total in today_spending.items():
        monthly_total = monthly_spending.get(category, 0)
        daily_avg = (monthly_total - today_total) / days_elapsed if days_elapsed > 0 else 0
        if daily_avg > 0 and today_total > daily_avg * SPENDING_SPIKE_MULTIPLIER:
            alerts.append(alert_schema(
                alert_type="spending_spike",
                severity="warning",
                title=f"Unusual spending in {category}",
                message=f"Today's spending of ${today_total:.2f} in {category} is {today_total / daily_avg:.1f}x your daily average of ${daily_avg:.2f}.",
                metadata={"category": category, "today": today_total, "daily_avg": daily_avg},
            ))

    return alerts


async def _check_goal_status() -> list[dict]:
    """Alert on goals that are behind schedule."""
    alerts = []
    try:
        goals = await get_goal_progress()
    except Exception:
        return alerts

    for goal in goals:
        if not goal["on_track"] and goal.get("target_date"):
            alerts.append(alert_schema(
                alert_type="goal_behind",
                severity="warning",
                title=f"Goal \"{goal['name']}\" falling behind",
                message=f"At the current pace, you may not reach your ${goal['target_amount']:.0f} target by {goal['target_date']}. You're at {goal['percentage_complete']:.0f}% (${goal['current_amount']:.0f} of ${goal['target_amount']:.0f}).",
                metadata={"goal_id": goal["id"], "goal_name": goal["name"]},
            ))

    return alerts


async def _check_surplus() -> list[dict]:
    """Alert when there's allocatable surplus."""
    alerts = []
    try:
        surplus = await calculate_surplus()
    except Exception:
        return alerts

    if surplus > 100:
        alerts.append(alert_schema(
            alert_type="surplus_available",
            severity="info",
            title="Surplus funds available",
            message=f"You have ${surplus:.2f} in surplus this month that could be allocated to your financial goals.",
            metadata={"surplus": surplus},
        ))

    return alerts


async def _check_large_transactions() -> list[dict]:
    """Alert on transactions exceeding the large transaction threshold."""
    alerts = []
    db = get_db()
    now = datetime.utcnow()
    today = now.strftime("%Y-%m-%d")

    cursor = db.transactions.find({
        "date": today,
        "amount": {"$gte": LARGE_TRANSACTION_THRESHOLD},
        "pending": False,
    })

    async for txn in cursor:
        alerts.append(alert_schema(
            alert_type="large_transaction",
            severity="info",
            title=f"Large transaction: ${txn['amount']:.2f}",
            message=f"A transaction of ${txn['amount']:.2f} was detected at {txn.get('merchant_name') or txn['name']}.",
            metadata={"transaction_id": txn["transaction_id"], "amount": txn["amount"], "merchant": txn.get("merchant_name")},
        ))

    return alerts
