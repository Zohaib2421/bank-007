from app.database import get_db
from app.services.budget_service import get_budget_overview
from app.services.goal_service import get_goal_progress


async def calculate_surplus(
    year: int | None = None, month: int | None = None
) -> float:
    """
    Surplus = income - fixed expenses - total discretionary spending.
    A positive value means the user has money left to allocate.
    """
    overview = await get_budget_overview(year, month)
    return overview["discretionary_remaining"]


async def get_allocation_recommendations(
    year: int | None = None, month: int | None = None
) -> dict:
    """
    Distribute surplus across goals based on priority and urgency.

    Allocation strategy:
    1. Goals behind schedule get priority regardless of user-set priority
    2. Remaining surplus is split by priority weight (lower number = higher priority)
    3. No goal receives more than its remaining amount
    """
    surplus = await calculate_surplus(year, month)
    goals = await get_goal_progress()

    if surplus <= 0 or not goals:
        return {
            "total_surplus": round(max(surplus, 0), 2),
            "allocations": [],
        }

    active_goals = [g for g in goals if g["current_amount"] < g["target_amount"]]
    if not active_goals:
        return {
            "total_surplus": round(surplus, 2),
            "allocations": [{
                "goal_id": "",
                "goal_name": "Unallocated",
                "recommended_amount": round(surplus, 2),
                "reason": "All goals are fully funded",
            }],
        }

    allocations = []
    remaining_surplus = surplus

    behind_goals = [g for g in active_goals if not g["on_track"] and g.get("target_date")]
    if behind_goals:
        behind_goals.sort(key=lambda g: g.get("target_date", "9999"))

        behind_share = min(remaining_surplus * 0.6, remaining_surplus)
        per_behind = behind_share / len(behind_goals) if behind_goals else 0

        for goal in behind_goals:
            remaining_for_goal = goal["target_amount"] - goal["current_amount"]
            amount = min(per_behind, remaining_for_goal, remaining_surplus)
            if amount > 0:
                allocations.append({
                    "goal_id": goal["id"],
                    "goal_name": goal["name"],
                    "recommended_amount": round(amount, 2),
                    "reason": f"Behind schedule — needs ${goal.get('monthly_contribution_needed', 0):.0f}/month to reach target by {goal['target_date']}",
                })
                remaining_surplus -= amount

    on_track_goals = [g for g in active_goals if g not in behind_goals if g["current_amount"] < g["target_amount"]]
    if on_track_goals and remaining_surplus > 0:
        total_weight = sum(1.0 / g["priority"] for g in on_track_goals)

        for goal in on_track_goals:
            weight = (1.0 / goal["priority"]) / total_weight
            amount = remaining_surplus * weight
            remaining_for_goal = goal["target_amount"] - goal["current_amount"]
            amount = min(amount, remaining_for_goal)
            if amount > 0:
                allocations.append({
                    "goal_id": goal["id"],
                    "goal_name": goal["name"],
                    "recommended_amount": round(amount, 2),
                    "reason": f"Priority {goal['priority']} — {goal['percentage_complete']:.0f}% complete",
                })

    return {
        "total_surplus": round(surplus, 2),
        "allocations": allocations,
    }
