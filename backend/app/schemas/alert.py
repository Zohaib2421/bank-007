from datetime import datetime


def alert_schema(
    alert_type: str,
    severity: str,
    title: str,
    message: str,
    metadata: dict | None = None,
) -> dict:
    """
    alert_type: budget_warning | spending_spike | goal_behind | surplus_available | large_transaction
    severity: info | warning | critical
    """
    return {
        "user_id": "default_user",
        "type": alert_type,
        "severity": severity,
        "title": title,
        "message": message,
        "metadata": metadata or {},
        "read": False,
        "created_at": datetime.utcnow(),
    }
