from datetime import datetime


def transaction_schema(
    account_id: str,
    transaction_id: str,
    amount: float,
    date: str,
    name: str,
    merchant_name: str | None,
    category: list[str] | None,
    personal_finance_category: dict | None,
    pending: bool,
    iso_currency_code: str | None,
) -> dict:
    return {
        "account_id": account_id,
        "transaction_id": transaction_id,
        "amount": amount,
        "date": date,
        "name": name,
        "merchant_name": merchant_name,
        "category": category or [],
        "personal_finance_category": personal_finance_category,
        "pending": pending,
        "iso_currency_code": iso_currency_code,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
