import random
from economy.balance import add_balance

WORK_JOBS = [
    ("Cashier", 50),
    ("Delivery Driver", 80),
    ("Mechanic", 120),
    ("Developer", 200)
]

async def work(guild_id: int, user_id: int):
    job, base_pay = random.choice(WORK_JOBS)

    bonus = random.randint(-10, 50)
    payout = max(10, base_pay + bonus)

    await add_balance(guild_id, user_id, payout)

    return job, payout