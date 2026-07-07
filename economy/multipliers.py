def get_best_multiplier(inventory: dict, item_list: list, default: float = 1):
    best = default

    for item in item_list:
        name = item["name"]

        if name in inventory and inventory[name] > 0:
            best = max(best, item["multiplier"])

    return best