from pydantic import BaseModel


class ProfileRequest(BaseModel):
    monthly_income: float
    income_source: str | None = None
    income_pay_date: int | None = None


class ProfileResponse(BaseModel):
    monthly_income: float
    income_source: str | None = None
    income_pay_date: int | None = None


class FixedExpenseRequest(BaseModel):
    name: str
    amount: float
    due_day: int | None = None
    category: str | None = None


class FixedExpenseResponse(BaseModel):
    id: str
    name: str
    amount: float
    due_day: int | None = None
    category: str | None = None


class BudgetCategoryRequest(BaseModel):
    name: str
    monthly_limit: float
    plaid_categories: list[str] = []


class BudgetCategoryResponse(BaseModel):
    id: str
    name: str
    monthly_limit: float
    plaid_categories: list[str] = []


class GoalRequest(BaseModel):
    name: str
    goal_type: str
    target_amount: float
    current_amount: float = 0.0
    target_date: str | None = None
    priority: int = 1


class GoalResponse(BaseModel):
    id: str
    name: str
    type: str
    target_amount: float
    current_amount: float
    target_date: str | None = None
    priority: int
