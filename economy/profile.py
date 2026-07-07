from database.mongo import get_economy

def get_profile(guild_id: int, user_id: int):
    economy = get_economy()

    profile = economy.find_one({
        "guild_id": str(guild_id),
        "user_id": str(user_id)
    })

    if profile:
        return profile

    new_profile = {
        "guild_id": str(guild_id),
        "user_id": str(user_id),
        "balance": 0
    }

    economy.insert_one(new_profile)
    return new_profile