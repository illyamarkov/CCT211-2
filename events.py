import random as random
from config import *


# a fairly simple implementation of AI trading
# they follow similar behavior to the AIs in Gazillionaire!

def run_ai_traders(game):
    messages = []
    count = random.randint(AI_TRADES[0], AI_TRADES[1])

    for i in range(count):
        good_id = random.choice(GOOD_IDS)

        # The trader looks for the cheapest and the dearest planet.
        low_planet = None
        low_price = 0
        high_planet = None
        high_price = 0
        for planet_id in PLANET_IDS:
            if game.market.stock[planet_id][good_id] <= 0:
                continue
            price = game.market.price(planet_id, good_id)
            if low_planet == None or price < low_price:
                low_planet = planet_id
                low_price = price
            if high_planet == None or price > high_price:
                high_planet = planet_id
                high_price = price

        if low_planet == None or high_planet == None:
            continue
        if low_planet == high_planet:
            continue

        amount = random.randint(AI_SIZE[0], AI_SIZE[1])
        if amount > game.market.stock[low_planet][good_id]:
            amount = game.market.stock[low_planet][good_id]
        if amount <= 0:
            continue

        game.market.change_stock(low_planet, good_id, -amount)
        game.market.change_stock(high_planet, good_id, amount)
        trader = random.choice(AI_TRADERS)
        messages.append(
            trader + " buys " + str(amount) + " " + GOODS[good_id]["name"] +
            " on " + PLANETS[low_planet]["name"] + " and sells it on " +
            PLANETS[high_planet]["name"] + ". He says it is a good price. He says it twice."
        )
    return messages


def maybe_event(game):
    # adding some randomness to event decisions
    if random.random() >= EVENT_CHANCE:
        return None

    pool = []
    for event in EVENTS:
        weight = event["weight"]
        for i in range(weight):
            pool.append(event)

    event = random.choice(pool)
    result = {
        "title": event["title"],
        "sprite": event["sprite"],
        "text": event["text"]
    }

    extra = apply_event(game, event)
    if extra != "":
        result["text"] = result["text"] + " " + extra
    return result


def apply_event(game, event):
    effect = event["effect"]
    kind = effect["type"]
    player = game.player

    # conditional outcomes
    if kind == "money":
        amount = effect["amount"]
        player.cash += amount
        if player.cash < 0:
            player.cash = 0
        if amount >= 0:
            return "(" + str(amount) + " chatl. The purse is heavier. The sand does not care.)"
        return "(" + str(amount) + " chatl. The purse is lighter. The sand maybe cares.)"

    if kind == "money_percent":
        amount = int(player.cash * effect["percent"])
        player.cash += amount
        if player.cash < 0:
            player.cash = 0
        return "(" + str(amount) + " chatl. The tax collector says it is a small amount. He makes a face.)"

    if kind == "cargo_loss":
        if player.insurance:
            player.insurance = False
            return "Your insurance covers the loss. The droid says you are covered."
        lost = remove_random_cargo(player, effect["amount"])
        if len(lost) == 0:
            return "Your hold was empty. The pirates say that is a shame. They say it like a question."
        return "Lost " + ", ".join(lost) + ". The pirates say it is a toll."

    if kind == "gain_good":
        good_id = random.choice(GOOD_IDS)
        amount = effect["amount"]
        if amount > player.cargo_space():
            amount = player.cargo_space()
        if amount > 0:
            player.add_good(good_id, amount)
            return "Gained " + str(amount) + " " + GOODS[good_id]["name"] + ". A trader says it is a gift. It is not a gift."
        return "Your hold was full. The trader says that is a good hold. It is full."

    if kind == "fuel":
        player.fuel += effect["amount"]
        if player.fuel < 0:
            player.fuel = 0
        if player.fuel > MAX_FUEL:
            player.fuel = MAX_FUEL
        return "(" + str(effect["amount"]) + " fuel. The tank says it is fine. The tank is old.)"

    if kind == "care":
        player.care += effect["amount"]
        if player.care < 0:
            player.care = 0
        if player.care > 100:
            player.care = 100
        return "(" + str(effect["amount"]) + " self care. The doctor says it is normal. The doctor is not from here.)"

    if kind == "stock":
        good_id = effect["good"]
        if good_id == "random":
            good_id = random.choice(GOOD_IDS)
        game.market.change_stock(game.planet, good_id, effect["amount"])
        return "Local " + GOODS[good_id]["name"] + " stock changes by " + str(effect["amount"]) + ". The market says it is normal."

    return ""


def remove_random_cargo(player, maximum):
    # simple idea for cargo loss
    lost = []
    left = maximum

    owned = []
    for good_id in player.inventory:
        if player.owned(good_id) > 0:
            owned.append(good_id)

    while left > 0 and len(owned) > 0:
        good_id = random.choice(owned)
        amount = player.owned(good_id)
        if amount > left:
            amount = left
        player.remove_good(good_id, amount)
        lost.append(str(amount) + " " + GOODS[good_id]["name"])
        left -= amount

        new_owned = []
        for g in owned:
            if player.owned(g) > 0:
                new_owned.append(g)
        owned = new_owned

    return lost
