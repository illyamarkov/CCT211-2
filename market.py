import random as random
from config import *

class Market():
    def __init__(self):
        self.stock = {}
        self.target = {}
        self.noise = {}
        for planet_id in PLANET_IDS:
            self.stock[planet_id] = {}
            self.target[planet_id] = {}
            self.noise[planet_id] = {}
            for good_id in GOOD_IDS:
                target = self.target_stock(planet_id, good_id)
                self.target[planet_id][good_id] = target
                self.stock[planet_id][good_id] = target
                self.noise[planet_id][good_id] = 1.0
        self.refresh()

    def target_stock(self, planet_id, good_id):
        mod = PLANETS[planet_id]["mods"].get(good_id, 1.0)

        # increasing cheap vs expensive
        ratio = 0.5 / mod
        if ratio > 1.0:
            ratio = 1.0
        if ratio < 0.2:
            ratio = 0.2

        target = int(TARGET_STOCK * ratio)
        if target < 1:
            target = 1
        return target

    def refresh(self):
        # produces random noise for the planet, used for generating goods
        # idea found on StackOverflow
        low = PRICE_NOISE[0]
        high = PRICE_NOISE[1]
        for planet_id in PLANET_IDS:
            for good_id in GOOD_IDS:
                self.noise[planet_id][good_id] = random.uniform(low, high)

    def unit_price(self, planet_id, good_id, stock):
        base = GOODS[good_id]["price"]
        mod = PLANETS[planet_id]["mods"].get(good_id, 1.0)
        target = self.target[planet_id][good_id]

        if stock < 1:
            stock = 1

        # prices go up when the planet is empty
        scarcity = 1 + 0.35 * (target - stock) / target
        if scarcity < 0.5:
            scarcity = 0.5

        noise = self.noise[planet_id][good_id]
        price = base * mod * scarcity * noise
        price = int(round(price))
        if price < 1:
            price = 1
        return price

    def price(self, planet_id, good_id):
        stock = self.stock[planet_id][good_id]
        return self.unit_price(planet_id, good_id, stock)

    def buy_cost(self, planet_id, good_id, amount):
        stock = self.stock[planet_id][good_id]
        total = 0
        for i in range(amount):
            total += self.unit_price(planet_id, good_id, stock - i)
        return total

    def sell_value(self, planet_id, good_id, amount):
        stock = self.stock[planet_id][good_id]
        total = 0
        for i in range(amount):
            total += self.unit_price(planet_id, good_id, stock + i + 1)
        return total

    def change_stock(self, planet_id, good_id, amount):
        value = self.stock[planet_id][good_id] + amount
        if value < 0:
            value = 0
        self.stock[planet_id][good_id] = value

    def regen(self):
        # regenerates stock
        for planet_id in PLANET_IDS:
            for good_id in GOOD_IDS:
                stock = self.stock[planet_id][good_id]
                target = self.target[planet_id][good_id]
                gap = target - stock
                step = int(round(gap * STOCK_REGEN))
                if step == 0 and gap != 0:
                    if gap > 0:
                        step = 1
                    else:
                        step = -1
                self.stock[planet_id][good_id] = stock + step

    def typical(self, planet_id, good_id):
        base = GOODS[good_id]["price"]
        mod = PLANETS[planet_id]["mods"].get(good_id, 1.0)
        # typical prices determines by planet modifier
        low = int(base * mod * 0.8)
        high = int(base * mod * 1.2)
        return low, high

    def percent(self, planet_id, good_id):
        stock = self.stock[planet_id][good_id]
        percent = int(stock / TARGET_STOCK * 100)
        if percent > 100:
            percent = 100
        if percent < 0:
            percent = 0
        return percent

    def global_percent(self, good_id):
        total = 0
        for planet_id in PLANET_IDS:
            total += self.stock[planet_id][good_id]
        maximum = TARGET_STOCK * len(PLANET_IDS)
        percent = int(total / maximum * 100)
        if percent > 100:
            percent = 100
        if percent < 0:
            percent = 0
        return percent

    def to_dict(self):
        return {
            "stock": self.stock,
            "target": self.target,
            "noise": self.noise
        }


def market_from_dict(data):
    market = Market()
    if not data:
        return market

    saved_stock = data.get("stock", {})
    saved_target = data.get("target", None)
    saved_noise = data.get("noise", {})

    # use dictionary data to initialize the market
    for planet_id in PLANET_IDS:
        for good_id in GOOD_IDS:
            if planet_id in saved_stock:
                if good_id in saved_stock[planet_id]:
                    value = saved_stock[planet_id][good_id]
                    if saved_target != None:
                        market.stock[planet_id][good_id] = value
                    elif value != TARGET_STOCK:
                        market.stock[planet_id][good_id] = value
            if saved_target != None:
                if planet_id in saved_target:
                    if good_id in saved_target[planet_id]:
                        market.target[planet_id][good_id] = saved_target[planet_id][good_id]
            if planet_id in saved_noise:
                if good_id in saved_noise[planet_id]:
                    market.noise[planet_id][good_id] = saved_noise[planet_id][good_id]

    return market
