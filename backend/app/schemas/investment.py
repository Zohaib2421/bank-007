from datetime import datetime


def holding_schema(
    account_id: str,
    security_id: str,
    quantity: float,
    institution_price: float,
    institution_value: float,
    cost_basis: float | None,
    iso_currency_code: str | None,
) -> dict:
    return {
        "account_id": account_id,
        "security_id": security_id,
        "quantity": quantity,
        "institution_price": institution_price,
        "institution_value": institution_value,
        "cost_basis": cost_basis,
        "iso_currency_code": iso_currency_code,
        "snapshot_date": datetime.utcnow().strftime("%Y-%m-%d"),
        "created_at": datetime.utcnow(),
    }


def security_schema(
    security_id: str,
    name: str | None,
    ticker_symbol: str | None,
    security_type: str | None,
    close_price: float | None,
    iso_currency_code: str | None,
) -> dict:
    return {
        "security_id": security_id,
        "name": name,
        "ticker_symbol": ticker_symbol,
        "type": security_type,
        "close_price": close_price,
        "iso_currency_code": iso_currency_code,
        "updated_at": datetime.utcnow(),
    }
