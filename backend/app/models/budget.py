from pydantic import BaseModel


class CategorySpending(BaseModel):
    category_name: str
    monthly_limit: float
    amount_spent: float
    percentage_used: float
    status: str  # on_track | warning | over_budget
    remaining: float


class BudgetOverview(BaseModel):
    month: str
    total_income: float
    total_fixed_expenses: float
    total_budget_allocated: float
    total_spent: float
    discretionary_remaining: float
    categories: list[CategorySpending]


class GoalProgress(BaseModel):
    id: str
    name: str
    type: str
    target_amount: float
    current_amount: float
    percentage_complete: float
    target_date: str | None = None
    projected_completion_date: str | None = None
    monthly_contribution_needed: float | None = None
    on_track: bool
    priority: int


class SurplusAllocation(BaseModel):
    total_surplus: float
    allocations: list["AllocationItem"]


class AllocationItem(BaseModel):
    goal_id: str
    goal_name: str
    recommended_amount: float
    reason: str


class AlertResponse(BaseModel):
    id: str
    type: str
    severity: str
    title: str
    message: str
    metadata: dict = {}
    read: bool
    created_at: str
