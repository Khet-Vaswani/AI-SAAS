from backend.database import get_user_by_id, update_credits

PLAN_CREDITS = {
    'free': 10,
    'basic': 100,
    'pro': 500
}

def check_credits(user_id: int) -> int:
    user = get_user_by_id(user_id)
    if not user:
        return 0
    return user[5]  # credits column

def deduct_credit(user_id: int) -> bool:
    credits = check_credits(user_id)
    if credits <= 0:
        return False
    update_credits(user_id, credits - 1)
    return True

def add_credits(user_id: int, amount: int):
    current = check_credits(user_id)
    update_credits(user_id, current + amount)

def upgrade_plan(user_id: int, plan: str):
    if plan not in PLAN_CREDITS:
        return False
    credits = PLAN_CREDITS[plan]
    add_credits(user_id, credits)
    return True