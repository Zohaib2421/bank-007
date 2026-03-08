from fastapi import APIRouter

from app.database import get_db

router = APIRouter(prefix="/api/transactions", tags=["transactions"])


@router.get("")
async def list_transactions(
    search: str | None = None,
    category: str | None = None,
    limit: int = 100,
    offset: int = 0,
):
    db = get_db()
    query: dict = {"pending": False}

    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"merchant_name": {"$regex": search, "$options": "i"}},
        ]

    if category:
        query["personal_finance_category.primary"] = category

    cursor = (
        db.transactions.find(query)
        .sort("date", -1)
        .skip(offset)
        .limit(limit)
    )

    transactions = []
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        transactions.append(doc)

    total = await db.transactions.count_documents(query)

    return {"transactions": transactions, "total": total}


@router.get("/recent")
async def recent_transactions(limit: int = 5):
    db = get_db()
    cursor = (
        db.transactions.find({"pending": False})
        .sort("date", -1)
        .limit(limit)
    )
    transactions = []
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        transactions.append(doc)
    return transactions
