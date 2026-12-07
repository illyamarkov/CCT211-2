import random as random
from config import *
from market import Market, market_from_dict
from events import run_ai_traders, maybe_event

RUMORS = [
    "A man says kitse is worth more than water on Pluke. He says it with a straight face. Then he asks for water.",
    "Someone saw a Gravitsappa in a shop on Chatlan. It was in a box. The box was not for sale.",
    "The Ecilop are buying medicine again. The Ecilop know why. They are not telling.",
    "A Potsak says the sand is softer on Ten. He is lying. The sand on Ten is hotter.",
    "The bank pays two percent a day and the loan costs five. The banker says this is normal. The banker has yellow trousers.",
    "Never wear crimson trousers neat an Ecilop. They will ask where you got them. Then they will ask for the receipt.",
    "The guy who lent you his pepelats is in the Etsikh for thirty days. He says it is not his fault. It is his fault.",
    "Fuel is cheap on Kyu. Everything else is not. The man at the pump says Kyu when you ask a question. The man has yellow trousers.",
    "Pluke is 215 in the tenture. That is what the Potsak said. Then he asked for some water.",
    "A Gravitsappa costs half a kitse box. Do not ask what the other half is used for. The other half is in the box.",
    "Potsak doesn't cheat Potsak. That is what the Potsak said. Then he counted the kitse again.",
    "Kitse buys kitse. Do not say it too loudly. A Potsak will hear you and offer to buy some.",
    "A man in yellow trousers says chatl is the only real language. He says it twice. He says it slowly.",
    "The Etsikh is a box for prisoners. The guy is in one for thirty days. He says the food is fine. He is lying."
]

class Player():
    def __init__(self, race_id, pants_id):
        race = RACES[race_id]
        pants = PANTS[pants_id]

        self.race_id = race_id
        self.pants_id = pants_id
        self.race_name = race["name"]
        self.pants_name = pants["name"]

        self.cash = START_CASH + race["cash"] + pants["cash"]
        self.bank = 0
        self.debt = LOAN_AMOUNT
        self.bank_loan = 0
        self.interest = LOAN_INTEREST + race["interest"] + pants["interest"]
        if self.interest < 20: # no interest rate below 20
            self.interest = 20

        self.cargo_capacity = START_CARGO
        self.fuel = START_FUEL
        self.care = START_CARE

        # Dictionaries to keep track of how many goods the player owns
        # and how much they paid for them
        self.inventory = {}
        self.paid = {}
        self.taxes = 0

        self.insurance = False
        self.own_ship = False
        self.ship_name = "The guy's pepelats"
        self.has_gravitsappa = False

    def cargo_used(self):
        total = 0
        for good_id in self.inventory:
            total += self.inventory[good_id]
        return total

    def cargo_space(self):
        return self.cargo_capacity - self.cargo_used()

    def owned(self, good_id):
        if good_id in self.inventory:
            return self.inventory[good_id]
        return 0

    def add_good(self, good_id, amount):
        self.inventory[good_id] = self.owned(good_id) + amount
        if self.inventory[good_id] <= 0:
            del self.inventory[good_id]

    def remove_good(self, good_id, amount):
        left = self.owned(good_id) - amount
        if left <= 0:
            if good_id in self.inventory:
                del self.inventory[good_id]
        else:
            self.inventory[good_id] = left

    def add_paid(self, good_id, amount, total):
        # Get how many of the goods the player owned before purchase
        old_amount = self.owned(good_id) - amount
        if old_amount < 0:
            old_amount = 0

        # Get previous avg price paid for the good
        old_paid = 0
        if good_id in self.paid:
            old_paid = self.paid[good_id]

        # Get new avg price using old amount and amount being purchased now
        new_amount = old_amount + amount
        if new_amount > 0:
            self.paid[good_id] = (old_paid * old_amount + total) / new_amount

    def average_paid(self, good_id):
        if good_id in self.paid:
            return int(round(self.paid[good_id]))
        return 0


class Game():
    def __init__(self, race_id, pants_id):
        if race_id not in RACES:
            race_id = RACE_IDS[0]
        if pants_id not in PANTS:
            pants_id = PANTS_IDS[0]

        self.player = Player(race_id, pants_id)
        self.planet = START_PLANET
        self.day = 1
        self.max_days = START_DAYS
        self.market = Market()
        self.news = [
            "A man in a heavy coat lends you his pepelats. He says he is going to the Etsikh for thirty days. He says the food is fine.",
            "Pluke is 215 in the tenture. You owe him " + str(self.player.debt) + " chatl. He says do not worry. The debt grows by " + str(self.player.interest) + " every day. You worry."
        ]
        self.last_event = None
        self.ending = None
        self.ending_text = ""

    def day_number(self):
        return self.day

    def days_left(self):
        left = self.max_days - self.day + 1
        if left < 0:
            left = 0
        return left

    def prices(self):
        result = {}
        for good_id in GOOD_IDS:
            result[good_id] = self.market.price(self.planet, good_id)
        return result

    def price(self, good_id):
        return self.market.price(self.planet, good_id)

    def buy(self, good_id, amount):
        if good_id not in GOODS:
            return False, ["Unknown good. The trader says he has never heard of it. He says it like a question."]
        if amount <= 0:
            return False, ["Choose a positive amount. The trader says zero is not a trade. He says it slowly."]
        if amount > self.player.cargo_space():
            return False, ["There is no room. The hold is full. A Potsak looks in and says it is a nice hold. It is full."]

        available = self.market.stock[self.planet][good_id]
        if amount > available:
            return False, ["Only " + str(available) + " " + GOODS[good_id]["name"] + " here. The trader shrugs and says come back tomorrow. He says maybe."]

        total = self.market.buy_cost(self.planet, good_id, amount)
        if total > self.player.cash:
            return False, ["You do not have enough chatl. The trader says that is okay. He says he will wait. He does not wait."]

        self.player.cash -= total
        self.player.add_good(good_id, amount)
        self.player.add_paid(good_id, amount, total)
        self.market.change_stock(self.planet, good_id, -amount)

        tax = amount * 2
        self.player.taxes += tax
        return True, [
            "You buy " + str(amount) + " " + GOODS[good_id]["name"] + " for " + str(total) + " chatl. The trader counts it twice and says it is correct. It is correct.",
            "Tax added: " + str(tax) + " chatl. The tax collector is already writing."
        ]

    def sell(self, good_id, amount):
        if good_id not in GOODS:
            return False, ["Unknown good. The trader says he has never heard of it. He says it like a question."]
        if amount <= 0:
            return False, ["Choose a positive amount. Zero is not an amount. It is a zero."]

        owned = self.player.owned(good_id)
        if owned <= 0:
            return False, ["You do not own any " + GOODS[good_id]["name"] + ". The trader says that is a shame. He says it like a question."]
        if amount > owned:
            return False, ["You only own " + str(owned) + " " + GOODS[good_id]["name"] + ". The trader says he can wait. You can wait too."]

        total = self.market.sell_value(self.planet, good_id, amount)
        self.player.cash += total
        self.player.remove_good(good_id, amount)
        self.market.change_stock(self.planet, good_id, amount)

        tax = amount * 2
        self.player.taxes += tax
        self.check_ending()
        return True, [
            "You sell " + str(amount) + " " + GOODS[good_id]["name"] + " for " + str(total) + " chatl. The buyer looks at it for a long time. Then he pays and asks if you have more.",
            "Tax added: " + str(tax) + " chatl. The tax collector is already writing."
        ]

    def max_buy(self, good_id):
        if good_id not in GOODS:
            return 0

        amount = 0
        total = 0
        stock = self.market.stock[self.planet][good_id]

        # keep checking price of next item until player runs out of space, stock or money
        while amount < self.player.cargo_space() and amount < stock:
            next_price = self.market.unit_price(self.planet, good_id, stock - amount)
            if total + next_price > self.player.cash:
                break # Next item is too expensive
            total += next_price
            amount += 1
        return amount

    def max_sell(self, good_id):
        return self.player.owned(good_id)

    def travel(self, destination):
        if destination not in PLANETS:
            return False, ["Unknown destination. The pepelats says it has never heard of it. The pepelats is old."]
        if destination == self.planet:
            return False, ["You are already there. The pepelats says it knows. The pepelats is old."]

        cost = PLANETS[destination]["fuel"]
        if cost > self.player.fuel:
            return False, ["You need " + str(cost) + " fuel. You have " + str(self.player.fuel) + ". The pepelats will not move. The pepelats says it is not its fault."]

        self.player.fuel -= cost
        self.planet = destination

        messages = [
            "You travel to " + PLANETS[destination]["name"] + " and burn " + str(cost) + " fuel. The engine says it is fine. The engine is old."
        ]
        messages.extend(self.advance_day())
        return True, messages

    def wait(self):
        messages = ["You wait. The market moves. The sun moves. A Potsak asks if you are waiting for something. You say yes. He nods."]
        messages.extend(self.advance_day())
        return True, messages

    def advance_day(self):
        messages = []

        # the loan only grows while there is a loan
        if self.player.debt > 0:
            self.player.debt += self.player.interest
            messages.append("The guy's debt grows by " + str(self.player.interest) + " chatl. He is in the Etsikh. He still knows.")

        # get interest on the bank account
        old_bank = self.player.bank
        self.player.bank = int(self.player.bank * (1 + BANK_SAVINGS_RATE))
        if self.player.bank > old_bank:
            messages.append("The bank pays you " + str(self.player.bank - old_bank) + " chatl. The banker says it is a gift. It is not a gift.")

        # increase loan
        if self.player.bank_loan > 0:
            old_loan = self.player.bank_loan
            self.player.bank_loan = int(self.player.bank_loan * (1 + BANK_LOAN_RATE))
            messages.append("The bank loan grows by " + str(self.player.bank_loan - old_loan) + " chatl. The bank says it is normal. The bank has yellow trousers.")

        # decay player's self care
        self.player.care -= CARE_DECAY
        if self.player.care < 0:
            self.player.care = 0
        messages.append("Your self care drops by " + str(CARE_DECAY) + ". You feel it. The sand does not.")

        # new day new market
        self.market.regen()
        self.market.refresh()

        ai_news = run_ai_traders(self) # let traders collect their news messages first
        if len(ai_news) == 0:
            ai_news = ["No trader moves today. The market waits. The Potsak says it is a good day for waiting."]
        self.news = ai_news[-5:]
        messages.extend(ai_news)


        # Check if an event occurs today
        self.last_event = maybe_event(self)
        if self.last_event != None:
            messages.append(self.last_event["text"])

        self.day += 1
        self.check_ending()
        return messages

    def check_ending(self):
        if self.ending != None: # Don't replace ending if the game is already done
            return

        time_up = False
        if self.day > self.max_days:
            time_up = True
            self.day = self.max_days

        # Check ending conditions before time limit -> other endings take priority over time limit reached

        if self.player.care <= 0:
            self.set_ending("dead", "Your self care is gone. You sit in the sand. A Potsak asks if you are okay. You do not answer. He says the food is fine. He says it twice. The sun does not move for you.")
        elif self.player.debt > LOAN_LIMIT:
            self.set_ending("arrested", "Your debt passes " + str(LOAN_LIMIT) + " chatl. The Ecilop come. They say it is a report. They say you can explain at the Etsikh. The Etsikh is a box for prisoners. You go in the box. The guy is already there. He says the food is fine. He says it like a question.")
        elif self.player.cash >= 5000000:
            self.set_ending("king", "You have five million chatl. The people of Pluke make you king. The Potsak say it is a good day. The Ecilop say it is a report. The banker says it is a good day for the bank. The guy says he knew you would do it. He says it from his box.")
        
        elif time_up: 
            # Check player's debts and cargo
            if self.player.debt > 0:
                self.set_ending("arrested", "Thirty days are gone and you still owe the guy. The Etsikh doors close. The guy says he is sorry, and he says it like a question. He says he will get out. He says it from inside his own box. The food is fine, he says.")
            elif self.player.taxes > 0:
                self.set_ending("arrested", "Thirty days are gone and your taxes are unpaid. The Ecilop take the ship. They say it is for the report. The tax collector stamps another paper. He says it is the final paper. It is not.")
            elif self.player.bank_loan > 0:
                self.set_ending("bank", "Thirty days are gone. The bank takes the ship. The banker says it is a good ship, and he says it with yellow trousers. He says the ship will be sold. He says it is a good ship. He says it twice.")
            elif not self.player.own_ship:
                self.set_ending("ku", "You paid the guy, but you never bought your own ship. Mama, mama, what am I gonna do? Ku! You become a street performer with a borrowed violin. A Potsak throws a chatl. It is a clean chatl. You play another song. The sand does not care. The Potsak ask for one more.")
            else:
                self.set_ending("free", "You paid the guy and kept your own ship. You are free. The sand is still there and you are still on Pluke. You have no Gravitsappa. You have a ship and a debt paid. It is not the good ending. It is an ending.")

    def set_ending(self, ending, text):
        self.ending = ending
        self.ending_text = text

    def explore(self):
        text = PLANETS[self.planet]["lore"]
        roll = random.randint(1, 10)
        if roll == 1:
            self.player.cash += 50
            text += "\n\nYou find 50 chatl in the sand. A Potsak sees you. He says he saw nothing. He says it twice."
        else:
            text += "\n\n" + random.choice(RUMORS)
        return text

    def refuel(self):
        missing = MAX_FUEL - self.player.fuel
        if missing <= 0:
            return False, ["The tank is full. The pump man says that is a good tank. He says it with a straight face."]

        cost = 3    # Base cost
        can_buy = self.player.cash // cost
        amount = missing
        if amount > can_buy:
            amount = can_buy

        if amount <= 0:
            return False, ["You cannot afford any fuel. The pump man says that is a shame. He says it like a question."]

        self.player.cash -= amount * cost
        self.player.fuel += amount
        return True, ["You buy " + str(amount) + " fuel for " + str(amount * cost) + " chatl. The pump man says it is good fuel. He says it with a straight face."]

    def pay_debt(self, amount):
        if amount <= 0:
            return False, ["Choose a positive amount. Zero is not an amount. It is a zero."]
        if self.player.debt <= 0:
            return False, ["You already paid the guy. He says thank you. He says it like a report."]

        if amount > self.player.debt:
            amount = self.player.debt
        if amount > self.player.cash:
            return False, ["You do not have that much chatl. The guy says he can wait. He does not wait."]

        self.player.cash -= amount
        self.player.debt -= amount
        return True, ["You pay " + str(amount) + " chatl to the guy. He counts it. He says it is not enough. It is enough. He counts it again. Debt left: " + str(self.player.debt) + "."]


    def pay_bank_loan(self, amount):
        if amount <= 0:
            return False, ["Choose a positive amount. Zero is not an amount. It is a zero."]
        if self.player.bank_loan <= 0:
            return False, ["You do not owe the bank anything. The banker says that is a good loan. He says it with yellow trousers."]

        if amount > self.player.bank_loan:
            amount = self.player.bank_loan
        
        if amount > self.player.cash:
            return False, ["You do not have that much chatl. The banker says the report will be short. The report is never short."]

        self.player.cash -= amount
        self.player.bank_loan -= amount

        return True, ["You pay " + str(amount) + " chatl to the bank. The banker says thank you. The banker says it like a report. Loan left: " + str(self.player.bank_loan) + "."]


    def bank_deposit(self, amount):
        if amount <= 0:
            return False, ["Choose a positive amount. Zero is not an amount. It is a zero."]
        
        if amount > self.player.cash:
            return False, ["You do not have that much chatl. The banker says the bank is not a charity. The bank is not."]
        
        self.player.cash -= amount
        self.player.bank += amount
        return True, ["You put " + str(amount) + " chatl in the bank. The banker writes it down. He writes slowly."]


    def bank_withdraw(self, amount):
        if amount <= 0:
            return False, ["Choose a positive amount. Zero is not an amount. It is a zero."]
        if amount > self.player.bank:
            return False, ["You do not have that much in the bank. The banker says the bank is not a charity. The bank is not."]
       
        self.player.bank -= amount
        self.player.cash += amount
        return True, ["You take " + str(amount) + " chatl out of the bank. The banker asks if you are sure. You are sure. He writes it down anyway."]


    def bank_borrow(self, amount):
        if amount <= 0:
            return False, ["Choose a positive amount. Zero is not an amount. It is a zero."]
        
        # make sure new loan is not more than max limit
        if self.player.bank_loan + amount > BANK_MAX_LOAN:
            return False, ["The bank will only lend " + str(BANK_MAX_LOAN) + " chatl. The banker says it is a good limit. He says it with yellow trousers."]
        
        self.player.bank_loan += amount
        self.player.cash += amount

        return True, ["The bank lends you " + str(amount) + " chatl. The banker says it is a good loan. The interest says otherwise."]


    def pay_taxes(self, amount):
        if amount <= 0:
            return False, ["Choose a positive amount. Zero is not an amount. It is a zero."]
       
        if self.player.taxes <= 0:
            return False, ["You do not owe any taxes. The tax collector says that is a good citizen. He says it like a report."]
       
        if amount > self.player.taxes:
            amount = self.player.taxes
        
        if amount > self.player.cash:
            return False, ["You do not have that much chatl. The tax collector says the report will be longer."]
       
        self.player.cash -= amount
        self.player.taxes -= amount
        return True, ["You pay " + str(amount) + " chatl in taxes. The tax collector stamps a paper and says it is important. It is a paper. Left: " + str(self.player.taxes) + "."]

    def buy_insurance(self):
        if self.player.insurance:
            return False, ["You already have insurance. The droid says you are covered. It says it once."]
        if self.player.cash < INSURANCE_COST:
            return False, ["Insurance costs " + str(INSURANCE_COST) + " chatl. The droid says it is a good deal. It says it once."]
       
        self.player.cash -= INSURANCE_COST
        self.player.insurance = True
        return True, ["You buy insurance for " + str(INSURANCE_COST) + " chatl. The droid says you are covered. It says it once and does not say it again."]

    def pay_care(self, cost, amount):
        if self.player.care >= 100:
            return False, ["You are already fine. The doctor says you should save your chatl. The doctor says it once."]
        if self.player.cash < cost:
            return False, ["That costs " + str(cost) + " chatl. The doctor says rest is free. Rest is not free."]
        
        self.player.cash -= cost
        self.player.care += amount
        
        if self.player.care > 100:
            self.player.care = 100
        return True, ["You pay " + str(cost) + " chatl. You feel a little better. The doctor says it is normal. The doctor is not from here. Self care is now " + str(self.player.care) + "."]

    def buy_ship(self, ship_id):
        if ship_id not in SHIPS:
            return False, ["Unknown ship. The seller says he has never heard of it. He says it like a question."]
        ship = SHIPS[ship_id]
        
        if self.player.own_ship:
            return False, ["You already own a ship. The seller says one is enough. He says it twice."]
        
        if self.player.cash < ship["price"]:
            return False, ["That ship costs " + str(ship["price"]) + " chatl. The seller says he can wait. He does not wait."]

        self.player.cash -= ship["price"]
        self.player.own_ship = True
        self.player.ship_name = ship["name"]
        self.player.cargo_capacity = ship["cargo"]
        
        return True, ["You buy the " + ship["name"] + ". It has cargo space and a smell. The seller says the smell is normal, and you do not ask. Cargo space is now " + str(ship["cargo"]) + "."]

    def buy_gravitsappa(self):
        if self.planet != GOAL_PLANET:
            return False, ["The " + GOAL_ITEM + " is sold on " + PLANETS[GOAL_PLANET]["name"] + ". The dealer says it is a good planet. He says it with yellow trousers."]
        
        if self.player.has_gravitsappa:
            return False, ["You already have a " + GOAL_ITEM + ". It hums. It says nothing else."]
        
        if self.player.cash < GOAL_PRICE:
            return False, ["The " + GOAL_ITEM + " costs " + str(GOAL_PRICE) + " chatl. The dealer says it is half a kitse. He says it with a straight face."]

        self.player.cash -= GOAL_PRICE
        self.player.has_gravitsappa = True
        return True, ["You buy the " + GOAL_ITEM + ". It hums. The dealer says that is normal. He says it costs half a match. You paid chatl. He says that is also normal."]


    def use_gravitsappa(self):
        if not self.player.has_gravitsappa:
            return False, ["You do not have a " + GOAL_ITEM + ". The engine says it is fine. The engine is old."]

        if self.player.debt > 0:
            roll = random.randint(1, 2)
            if roll == 1:
                self.set_ending("kyu", "Kyu! You jump without paying the guy. The Ecilop catch you at the edge of the system. They say Kyu is an oath and you said it in company. They say you can explain at the Etsikh. The Etsikh is a box for prisoners. The box is waiting.")
            else:
                self.set_ending("kyu", "Kyu! You jump without paying the guy. You escape. Your name is dirt on Pluke and the Potsak say it is a good name for dirt. You fly. The engine says it is fine. The engine is old. You do not look back.")
        
        elif self.player.own_ship:
            self.set_ending("good", "You paid the guy and you bought your own ship. You use the Gravitsappa. You fly home. The engine says it is fine. For once it is right. The Earth is there. The supermarket is still open. You are late. You do not care.")
        
        else:
            self.set_ending("ku", "You have a Gravitsappa, but no ship of your own. Mama, mama, what am I gonna do? Ku! You become a street performer with a borrowed violin. A Potsak throws a kitse. It is a good kitse.")

        return True, [self.ending_text]

    def total_debt(self):
        return self.player.debt + self.player.bank_loan

    def to_dict(self):
        # convert game state to a dictionary for saving and loading
        player = self.player
        return {
            "race_id": player.race_id,
            "pants_id": player.pants_id,
            "cash": player.cash,
            "bank": player.bank,
            "debt": player.debt,
            "bank_loan": player.bank_loan,
            "interest": player.interest,
            "cargo_capacity": player.cargo_capacity,
            "fuel": player.fuel,
            "care": player.care,
            "inventory": player.inventory,
            "paid": player.paid,
            "taxes": player.taxes,
            "insurance": player.insurance,
            "own_ship": player.own_ship,
            "ship_name": player.ship_name,
            "has_gravitsappa": player.has_gravitsappa,
            "planet": self.planet,
            "day": self.day,
            "max_days": self.max_days,
            "news": self.news,
            "ending": self.ending,
            "ending_text": self.ending_text,
            "market": self.market.to_dict()
        }


def game_from_dict(data):
    # unpack all the data, if not there, use default values
    race_id = data.get("race_id", RACE_IDS[0])
    pants_id = data.get("pants_id", PANTS_IDS[0])

    game = Game(race_id, pants_id)  # create new game to add saved info
    player = game.player

    player.cash = data.get("cash", player.cash)
    player.bank = data.get("bank", player.bank)
    player.debt = data.get("debt", player.debt)
    player.bank_loan = data.get("bank_loan", player.bank_loan)
    player.interest = data.get("interest", player.interest)
    player.cargo_capacity = data.get("cargo_capacity", player.cargo_capacity)
    player.fuel = data.get("fuel", player.fuel)
    player.care = data.get("care", player.care)
    player.inventory = data.get("inventory", {})
    player.paid = data.get("paid", {})
    player.taxes = data.get("taxes", 0)
    player.insurance = data.get("insurance", False)
    player.own_ship = data.get("own_ship", False)
    player.ship_name = data.get("ship_name", player.ship_name)
    player.has_gravitsappa = data.get("has_gravitsappa", False)

    game.planet = data.get("planet", START_PLANET)
    # if game.planet == "patsak":
    #     game.planet = "potsak"

    if game.planet not in PLANETS:
        game.planet = START_PLANET

    game.day = data.get("day", 1)
    game.max_days = data.get("max_days", START_DAYS)
    game.news = data.get("news", game.news)
    game.ending = data.get("ending", None)
    game.ending_text = data.get("ending_text", "")
    game.market = market_from_dict(data.get("market"))

    return game
