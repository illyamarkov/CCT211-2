import json as json
import os as os

folder = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(folder, "game_config.json")

file = open(config_path, "r", encoding="utf-8")
CONFIG = json.load(file)
file.close()

TITLE = CONFIG["title"]
SUBTITLE = CONFIG["subtitle"]

START_PLANET = CONFIG["starting_planet"]
GOAL = CONFIG["goal"]
GOAL_ITEM = GOAL["item"]
GOAL_PRICE = GOAL["price"]
GOAL_PLANET = GOAL["planet"]

START = CONFIG["start"]
START_CASH = START["cash"]
START_CARGO = START["cargo"]
START_FUEL = START["fuel"]
MAX_FUEL = START["max_fuel"]
START_CARE = START["care"]
START_DAYS = START["days"]

LOAN = CONFIG["loan"]
LOAN_AMOUNT = LOAN["amount"]
LOAN_INTEREST = LOAN["interest"]
LOAN_LIMIT = LOAN["limit"]

BANK = CONFIG["bank"]
BANK_SAVINGS_RATE = BANK["savings_rate"]
BANK_LOAN_RATE = BANK["loan_rate"]
BANK_MAX_LOAN = BANK["max_loan"]

CARE = CONFIG["care"]
CARE_DECAY = CARE["decay"]
EAT_COST = CARE["eat_cost"]
EAT_AMOUNT = CARE["eat_amount"]
REST_COST = CARE["rest_cost"]
REST_AMOUNT = CARE["rest_amount"]

INSURANCE_COST = CONFIG["insurance"]["cost"]

MARKET = CONFIG["market"]
EVENT_CHANCE = MARKET["event_chance"]
AI_TRADES = MARKET["ai_trades"]
AI_SIZE = MARKET["ai_size"]
STOCK_REGEN = MARKET["regen"]
PRICE_NOISE = MARKET["noise"]
TARGET_STOCK = MARKET["stock"]

GOODS = CONFIG["goods"]
GOOD_IDS = list(GOODS)

PLANETS = CONFIG["planets"]
PLANET_IDS = list(PLANETS)

RACES = CONFIG["races"]
RACE_IDS = list(RACES)

PANTS = CONFIG["pants"]
PANTS_IDS = list(PANTS)

SHIPS = CONFIG["ships"]
SHIP_IDS = list(SHIPS)

EVENTS = CONFIG["events"]
AI_TRADERS = CONFIG["ai_traders"]

SPRITE_FOLDER = os.path.join(folder, "sprites")
SAVE_FOLDER = os.path.join(folder, "saves")
AUDIO_FOLDER = os.path.join(folder, "audio")
