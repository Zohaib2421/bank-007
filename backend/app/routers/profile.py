from datetime import datetime

from bson import ObjectId
from fastapi import APIRouter, HTTPException

from app.database import get_db
from app.models.profile import (
    BudgetCategoryRequest,
    BudgetCategoryResponse,
    FixedExpenseRequest,
    FixedExpenseResponse,
    GoalRequest,
    GoalResponse,
    ProfileRequest,
    ProfileResponse,
)
from app.schemas.profile import (
    budget_category_schema,
    fixed_expense_schema,
    goal_schema,
    profile_schema,
)

router = APIRouter(prefix="/api/profile", tags=["profile"])


# --- Profile (income) ---

@router.get("", response_model=ProfileResponse)
async def get_profile():
    db = get_db()
    doc = await db.profiles.find_one({"user_id": "default_user"})
    if not doc:
        raise HTTPException(status_code=404, detail="Profile not found. Create one first.")
    return doc


@router.post("", response_model=ProfileResponse)
async def upsert_profile(body: ProfileRequest):
    db = get_db()
    doc = profile_schema(
        monthly_income=body.monthly_income,
        income_source=body.income_source,
        income_pay_date=body.income_pay_date,
    )
    await db.profiles.update_one(
        {"user_id": "default_user"}, {"$set": doc}, upsert=True
    )
    return doc


# --- Fixed Expenses ---

@router.get("/fixed-expenses", response_model=list[FixedExpenseResponse])
async def list_fixed_expenses():
    db = get_db()
    expenses = []
    async for doc in db.fixed_expenses.find({"user_id": "default_user"}):
        doc["id"] = str(doc.pop("_id"))
        expenses.append(doc)
    return expenses


@router.post("/fixed-expenses", response_model=FixedExpenseResponse)
async def add_fixed_expense(body: FixedExpenseRequest):
    db = get_db()
    doc = fixed_expense_schema(
        name=body.name,
        amount=body.amount,
        due_day=body.due_day,
        category=body.category,
    )
    result = await db.fixed_expenses.insert_one(doc)
    doc["id"] = str(result.inserted_id)
    return doc


@router.delete("/fixed-expenses/{expense_id}")
async def delete_fixed_expense(expense_id: str):
    db = get_db()
    result = await db.fixed_expenses.delete_one({"_id": ObjectId(expense_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"status": "deleted"}


# --- Budget Categories ---

@router.get("/budget-categories", response_model=list[BudgetCategoryResponse])
async def list_budget_categories():
    db = get_db()
    categories = []
    async for doc in db.budget_categories.find({"user_id": "default_user"}):
        doc["id"] = str(doc.pop("_id"))
        categories.append(doc)
    return categories


@router.post("/budget-categories", response_model=BudgetCategoryResponse)
async def add_budget_category(body: BudgetCategoryRequest):
    db = get_db()
    doc = budget_category_schema(
        name=body.name,
        monthly_limit=body.monthly_limit,
        plaid_categories=body.plaid_categories,
    )
    result = await db.budget_categories.insert_one(doc)
    doc["id"] = str(result.inserted_id)
    return doc


@router.put("/budget-categories/{category_id}", response_model=BudgetCategoryResponse)
async def update_budget_category(category_id: str, body: BudgetCategoryRequest):
    db = get_db()
    result = await db.budget_categories.update_one(
        {"_id": ObjectId(category_id)},
        {"$set": {
            "name": body.name,
            "monthly_limit": body.monthly_limit,
            "plaid_categories": body.plaid_categories,
            "updated_at": datetime.utcnow(),
        }},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Category not found")
    doc = await db.budget_categories.find_one({"_id": ObjectId(category_id)})
    doc["id"] = str(doc.pop("_id"))
    return doc


@router.delete("/budget-categories/{category_id}")
async def delete_budget_category(category_id: str):
    db = get_db()
    result = await db.budget_categories.delete_one({"_id": ObjectId(category_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Category not found")
    return {"status": "deleted"}


# --- Goals ---

@router.get("/goals", response_model=list[GoalResponse])
async def list_goals():
    db = get_db()
    goals = []
    async for doc in db.goals.find({"user_id": "default_user"}):
        doc["id"] = str(doc.pop("_id"))
        goals.append(doc)
    return goals


@router.post("/goals", response_model=GoalResponse)
async def add_goal(body: GoalRequest):
    db = get_db()
    doc = goal_schema(
        name=body.name,
        goal_type=body.goal_type,
        target_amount=body.target_amount,
        current_amount=body.current_amount,
        target_date=body.target_date,
        priority=body.priority,
    )
    result = await db.goals.insert_one(doc)
    doc["id"] = str(result.inserted_id)
    return doc


@router.put("/goals/{goal_id}", response_model=GoalResponse)
async def update_goal(goal_id: str, body: GoalRequest):
    db = get_db()
    result = await db.goals.update_one(
        {"_id": ObjectId(goal_id)},
        {"$set": {
            "name": body.name,
            "type": body.goal_type,
            "target_amount": body.target_amount,
            "current_amount": body.current_amount,
            "target_date": body.target_date,
            "priority": body.priority,
            "updated_at": datetime.utcnow(),
        }},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Goal not found")
    doc = await db.goals.find_one({"_id": ObjectId(goal_id)})
    doc["id"] = str(doc.pop("_id"))
    return doc


@router.delete("/goals/{goal_id}")
async def delete_goal(goal_id: str):
    db = get_db()
    result = await db.goals.delete_one({"_id": ObjectId(goal_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Goal not found")
    return {"status": "deleted"}
