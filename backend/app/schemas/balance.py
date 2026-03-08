from datetime import datetime


def balance_schema(
    account_id: str,
    current: float | None,
    available: float | None,
    limit: float | None,
    iso_currency_code: str | None,
) -> dict:
    return {
        "account_id": account_id,
        "current": current,
        "available": available,
        "limit": limit,
        "iso_currency_code": iso_currency_code,
        "snapshot_date": datetime.utcnow().strftime("%Y-%m-%d"),
        "created_at": datetime.utcnow(),
    }
