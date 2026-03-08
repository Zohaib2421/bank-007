from datetime import datetime


def profile_schema(
    monthly_income: float,
    income_source: str | None = None,
    income_pay_date: int | None = None,
) -> dict:
    return {
        "user_id": "default_user",
        "monthly_income": monthly_income,
        "income_source": income_source,
        "income_pay_date": income_pay_date,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }


def fixed_expense_schema(
    name: str,
    amount: float,
    due_day: int | None = None,
    category: str | None = None,
) -> dict:
    return {
        "user_id": "default_user",
        "name": name,
        "amount": amount,
        "due_day": due_day,
        "category": category,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }


def budget_category_schema(
    name: str,
    monthly_limit: float,
    plaid_categories: list[str] | None = None,
) -> dict:
    """
    plaid_categories: list of Plaid personal_finance_category primary values
    that map to this budget category (e.g. ["FOOD_AND_DRINK", "ENTERTAINMENT"])
    """
    return {
        "user_id": "default_user",
        "name": name,
        "monthly_limit": monthly_limit,
        "plaid_categories": plaid_categories or [],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }


def goal_schema(
    name: str,
    goal_type: str,
    target_amount: float,
    current_amount: float = 0.0,
    target_date: str | None = None,
    priority: int = 1,
) -> dict:
    return {
        "user_id": "default_user",
        "name": name,
        "type": goal_type,
        "target_amount": target_amount,
        "current_amount": current_amount,
        "target_date": target_date,
        "priority": priority,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
