from fastapi import APIRouter, HTTPException

from app.models.budget import (
    BudgetOverview,
    GoalProgress,
    SurplusAllocation,
)
from app.services.budget_service import get_budget_overview
from app.services.goal_service import get_goal_progress
from app.services.allocation_service import get_allocation_recommendations

router = APIRouter(prefix="/api/budget", tags=["budget"])


@router.get("/overview", response_model=BudgetOverview)
async def budget_overview(year: int | None = None, month: int | None = None):
    try:
        return await get_budget_overview(year, month)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/goals/progress", response_model=list[GoalProgress])
async def goals_progress():
    try:
        return await get_goal_progress()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/surplus", response_model=SurplusAllocation)
async def surplus_allocation(year: int | None = None, month: int | None = None):
    try:
        return await get_allocation_recommendations(year, month)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
