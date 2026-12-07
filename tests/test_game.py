import unittest
from game import Game
from config import GOAL_PRICE
import savegame
import events


# It's not trivial to add comments to these
# I treaded the names like comments, so, it should be pretty obvious

class GameTests(unittest.TestCase):
    def setUp(self):
        self.game = Game("potsak", "unranked")

    def test_start_values(self):
        self.assertEqual(self.game.player.cash, 1200)
        self.assertEqual(self.game.player.debt, 1000)
        self.assertEqual(self.game.player.fuel, 100)
        self.assertEqual(self.game.player.care, 100)
        self.assertEqual(self.game.planet, "pluke")

    def test_buy_and_sell(self):
        cash_before = self.game.player.cash
        ok, messages = self.game.buy("water", 1)
        self.assertTrue(ok)
        self.assertEqual(self.game.player.owned("water"), 1)
        self.assertLess(self.game.player.cash, cash_before)

        cash_after_buy = self.game.player.cash
        ok, messages = self.game.sell("water", 1)
        self.assertTrue(ok)
        self.assertEqual(self.game.player.owned("water"), 0)
        self.assertGreater(self.game.player.cash, cash_after_buy)

    def test_travel_uses_fuel_and_day(self):
        # no events so travel is predictable
        old_chance = events.EVENT_CHANCE
        events.EVENT_CHANCE = 0

        ok, messages = self.game.travel("potsak")
        self.assertTrue(ok)
        self.assertEqual(self.game.planet, "potsak")
        self.assertEqual(self.game.player.fuel, 94)
        self.assertEqual(self.game.day, 2)

        # put it back
        events.EVENT_CHANCE = old_chance

    def test_supply_varies_and_caps(self):
        low = self.game.market.percent("pluke", "water")
        high = self.game.market.percent("potsak", "water")
        self.assertLess(low, high)
        self.assertLessEqual(high, 100)

        self.game.market.stock["pluke"]["water"] = 999
        self.assertEqual(self.game.market.percent("pluke", "water"), 100)

    def test_debt_grows(self):
        debt_before = self.game.player.debt
        self.game.wait()
        self.assertGreater(self.game.player.debt, debt_before)

    def test_debt_stops_at_zero(self):
        self.game.player.debt = 0
        self.game.wait()
        self.assertEqual(self.game.player.debt, 0)

    def test_ship_cannot_buy_twice(self):
        self.game.player.cash = 50000
        ok, messages = self.game.buy_ship("hauler")
        self.assertTrue(ok)
        cash_after_first = self.game.player.cash
        ok, messages = self.game.buy_ship("courier")
        self.assertFalse(ok)
        self.assertEqual(self.game.player.cash, cash_after_first)
        self.assertEqual(self.game.player.ship_name, "Potsak Hauler")

    def test_full_care_costs_nothing(self):
        self.game.player.care = 100
        cash_before = self.game.player.cash
        ok, messages = self.game.pay_care(40, 20)
        self.assertFalse(ok)
        self.assertEqual(self.game.player.cash, cash_before)

    def test_ai_traders_move_stock(self):
        # force one trade
        old_trades = events.AI_TRADES
        old_size = events.AI_SIZE
        events.AI_TRADES = [1, 1]
        events.AI_SIZE = [5, 5]

        before = 0
        for planet_id in events.PLANET_IDS:
            for good_id in events.GOOD_IDS:
                before += self.game.market.stock[planet_id][good_id]

        messages = events.run_ai_traders(self.game)

        after = 0
        for planet_id in events.PLANET_IDS:
            for good_id in events.GOOD_IDS:
                after += self.game.market.stock[planet_id][good_id]

        self.assertEqual(len(messages), 1)
        # total stock should stay the same
        self.assertEqual(before, after)

        # put globals back
        events.AI_TRADES = old_trades
        events.AI_SIZE = old_size

    def test_gravitsappa(self):
        self.game.planet = "chatlan"
        self.game.player.cash = GOAL_PRICE
        ok, messages = self.game.buy_gravitsappa()
        self.assertTrue(ok)
        self.assertTrue(self.game.player.has_gravitsappa)
        self.assertEqual(self.game.player.cash, 0)

    def test_save_and_load(self):
        # known values for the roundtrip
        self.game.player.cash = 4321
        self.game.planet = "chatlan"
        ok, message = savegame.save_game(self.game, "test_save_unit")
        self.assertTrue(ok)

        loaded = savegame.load_game("test_save_unit")
        self.assertNotEqual(loaded, None)
        self.assertEqual(loaded.player.cash, 4321)
        self.assertEqual(loaded.planet, "chatlan")

        # clean up
        savegame.delete_save("test_save_unit")


if __name__ == "__main__":
    unittest.main()