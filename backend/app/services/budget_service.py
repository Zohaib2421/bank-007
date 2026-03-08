from datetime import datetime

from app.database import get_db

PLAID_CATEGORY_MAP = {
    "FOOD_AND_DRINK": "Dining & Groceries",
    "GENERAL_MERCHANDISE": "Shopping",
    "TRANSPORTATION": "Transportation",
    "ENTERTAINMENT": "Entertainment",
    "PERSONAL_CARE": "Personal Care",
    "MEDICAL": "Healthcare",
    "TRAVEL": "Travel",
    "RENT_AND_UTILITIES": "Rent & Utilities",
    "HOME_IMPROVEMENT": "Home",
    "GENERAL_SERVICES": "Services",
    "GOVERNMENT_AND_NON_PROFIT": "Government & Taxes",
    "EDUCATION": "Education",
}


def _get_month_boundaries(year: int | None = None, month: int | None = None):
    now = datetime.utcnow()
    y = year or now.year
    m = month or now.month
    start = f"{y:04d}-{m:02d}-01"
    if m == 12:
        end = f"{y + 1:04d}-01-01"
    else:
        end = f"{y:04d}-{m + 1:02d}-01"
    days_in_month = (datetime(y, m + 1, 1) - datetime(y, m, 1)).days if m < 12 else 31
    day_of_month = now.day
    month_progress = day_of_month / days_in_month
    return start, end, month_progress, f"{y:04d}-{m:02d}"


def _map_plaid_category(personal_finance_category: dict | None) -> str | None:
    """Map a Plaid personal_finance_category to a human-readable category."""
    if not personal_finance_category:
        return None
    primary = personal_finance_category.get("primary")
    return PLAID_CATEGORY_MAP.get(primary)


async def get_spending_by_category(
    year: int | None = None, month: int | None = None
) -> dict[str, float]:
    """
    Aggregate transaction amounts by budget category for a given month.
    Plaid amounts are positive for debits (money out), negative for credits.
    """
    db = get_db()
    start, end, _, _ = _get_month_boundaries(year, month)

    spending: dict[str, float] = {}
    cursor = db.transactions.find({
        "date": {"$gte": start, "$lt": end},
        "pending": False,
    })

    async for txn in cursor:
        if txn["amount"] <= 0:
            continue

        matched_category = None
        pfc = txn.get("personal_finance_category")
        if pfc:
            primary = pfc.get("primary")
            budget_cats = db.budget_categories.find({
                "user_id": "default_user",
                "plaid_categories": primary,
            })
            async for cat in budget_cats:
                matched_category = cat["name"]
                break

        if not matched_category:
            mapped = _map_plaid_category(pfc)
            if mapped:
                matched_category = mapped

        if not matched_category:
            matched_category = "Other"

        spending[matched_category] = spending.get(matched_category, 0) + txn["amount"]

    return spending


async def get_budget_overview(
    year: int | None = None, month: int | None = None
) -> dict:
    """Build a complete budget overview for the given month."""
    db = get_db()
    start, end, month_progress, month_label = _get_month_boundaries(year, month)

    profile = await db.profiles.find_one({"user_id": "default_user"})
    monthly_income = profile["monthly_income"] if profile else 0

    fixed_expenses = []
    total_fixed = 0
    async for exp in db.fixed_expenses.find({"user_id": "default_user"}):
        fixed_expenses.append(exp)
        total_fixed += exp["amount"]

    budget_categories = []
    total_allocated = 0
    async for cat in db.budget_categories.find({"user_id": "default_user"}):
        cat["id"] = str(cat.pop("_id"))
        budget_categories.append(cat)
        total_allocated += cat["monthly_limit"]

    spending = await get_spending_by_category(year, month)

    categories = []
    total_spent = 0
    for cat in budget_categories:
        spent = spending.get(cat["name"], 0)
        total_spent += spent
        limit = cat["monthly_limit"]
        pct = (spent / limit * 100) if limit > 0 else 0

        if pct > 100:
            status = "over_budget"
        elif pct > 75 or (pct > month_progress * 100 * 0.9):
            status = "warning"
        else:
            status = "on_track"

        categories.append({
            "category_name": cat["name"],
            "monthly_limit": limit,
            "amount_spent": round(spent, 2),
            "percentage_used": round(pct, 1),
            "status": status,
            "remaining": round(limit - spent, 2),
        })

    uncategorized = sum(
        v for k, v in spending.items()
        if k not in {c["name"] for c in budget_categories}
    )
    total_spent += uncategorized
    if uncategorized > 0:
        categories.append({
            "category_name": "Other",
            "monthly_limit": 0,
            "amount_spent": round(uncategorized, 2),
            "percentage_used": 0,
            "status": "on_track",
            "remaining": 0,
        })

    return {
        "month": month_label,
        "total_income": monthly_income,
        "total_fixed_expenses": round(total_fixed, 2),
        "total_budget_allocated": round(total_allocated, 2),
        "total_spent": round(total_spent, 2),
        "discretionary_remaining": round(
            monthly_income - total_fixed - total_spent, 2
        ),
        "categories": categories,
    }
