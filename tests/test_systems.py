""" Author: Sissi Lin / Date: 2026-12-06
    Boundary tests for banking, taxes, insurance, fuel, endings,
    and save-file CRUD.
"""

import os
import unittest

from config import BANK_MAX_LOAN, INSURANCE_COST, LOAN_LIMIT, SAVE_FOLDER
from game import Game
import savegame


class SystemAndPersistenceTests(unittest.TestCase):
    def setUp(self):
        self.game = Game("potsak", "unranked")

    def test_bank_deposit_and_withdraw(self):
        ok, _ = self.game.bank_deposit(500)
        self.assertTrue(ok)
        self.assertEqual(self.game.player.cash, 700)
        self.assertEqual(self.game.player.bank, 500)

        ok, _ = self.game.bank_withdraw(9999)
        self.assertFalse(ok)
        self.assertEqual(self.game.player.cash, 700)
        self.assertEqual(self.game.player.bank, 500)

        ok, _ = self.game.bank_withdraw(200)
        self.assertTrue(ok)
        self.assertEqual(self.game.player.bank, 300)
        self.assertEqual(self.game.player.cash, 900)

    def test_bank_borrow_limit_and_repay(self):
        ok, _ = self.game.bank_borrow(1000)
        self.assertTrue(ok)
        self.assertEqual(self.game.player.bank_loan, 1000)

        ok, _ = self.game.bank_borrow(BANK_MAX_LOAN)
        self.assertFalse(ok)
        self.assertEqual(self.game.player.bank_loan, 1000)

        ok, _ = self.game.pay_bank_loan(400)
        self.assertTrue(ok)
        self.assertEqual(self.game.player.bank_loan, 600)

    def test_pay_taxes_caps_at_owed(self):
        self.game.player.taxes = 300

        ok, _ = self.game.pay_taxes(0)
        self.assertFalse(ok)
        self.assertEqual(self.game.player.taxes, 300)

        ok, _ = self.game.pay_taxes(500)
        self.assertTrue(ok)
        self.assertEqual(self.game.player.taxes, 0)
        self.assertEqual(self.game.player.cash, 900)

    def test_buy_insurance_only_once(self):
        ok, _ = self.game.buy_insurance()
        self.assertTrue(ok)
        self.assertTrue(self.game.player.insurance)
        self.assertEqual(self.game.player.cash, 1200 - INSURANCE_COST)

        ok, _ = self.game.buy_insurance()
        self.assertFalse(ok)
        self.assertEqual(self.game.player.cash, 1200 - INSURANCE_COST)

    def test_refuel_full_and_partial(self):
        ok, _ = self.game.refuel()
        self.assertFalse(ok)
        self.assertEqual(self.game.player.cash, 1200)

        self.game.player.fuel = 90
        ok, _ = self.game.refuel()
        self.assertTrue(ok)
        self.assertEqual(self.game.player.fuel, 100)
        self.assertEqual(self.game.player.cash, 1170)

    def test_ending_dead_and_arrested(self):
        self.game.player.care = 0
        self.game.check_ending()
        self.assertEqual(self.game.ending, "dead")

        g2 = Game("potsak", "unranked")
        g2.player.debt = LOAN_LIMIT + 1
        g2.check_ending()
        self.assertEqual(g2.ending, "arrested")

    def test_ending_king_at_five_million(self):
        self.game.player.cash = 5_000_000
        self.game.check_ending()
        self.assertEqual(self.game.ending, "king")

    def test_use_gravitsappa_good_and_ku_endings(self):
        self.game.player.has_gravitsappa = True
        self.game.player.debt = 0
        self.game.player.own_ship = True

        ok, _ = self.game.use_gravitsappa()
        self.assertTrue(ok)
        self.assertEqual(self.game.ending, "good")

        g2 = Game("potsak", "unranked")
        g2.player.has_gravitsappa = True
        g2.player.debt = 0
        g2.player.own_ship = False

        ok, _ = g2.use_gravitsappa()
        self.assertTrue(ok)
        self.assertEqual(g2.ending, "ku")

    def test_save_invalid_names_and_full_crud(self):
        for bad_name in ("", "bad name", "../bad"):
            ok, _ = savegame.save_game(self.game, bad_name)
            self.assertFalse(ok)

        name = "unit_crud_test"
        self.assertFalse(savegame.save_exists(name))

        try:
            # Create and read.
            self.game.player.cash = 2222
            ok, _ = savegame.save_game(self.game, name)
            self.assertTrue(ok)
            self.assertTrue(savegame.save_exists(name))

            loaded_game = savegame.load_game(name)
            self.assertIsNotNone(loaded_game)
            self.assertEqual(loaded_game.player.cash, 2222)

            # Update.
            self.game.player.cash = 8888
            ok, _ = savegame.save_game(self.game, name)
            self.assertTrue(ok)

            loaded_game = savegame.load_game(name)
            self.assertIsNotNone(loaded_game)
            self.assertEqual(loaded_game.player.cash, 8888)

            # Delete.
            self.assertTrue(savegame.delete_save(name))
            self.assertFalse(savegame.save_exists(name))
            self.assertIsNone(savegame.load_game(name))
        finally:
            savegame.delete_save(name)

    def test_load_corrupted_json_returns_none(self):
        savegame.make_folder()
        name = "corrupt_unit_test"
        path = os.path.join(SAVE_FOLDER, name + ".json")
        self.assertFalse(os.path.exists(path))

        try:
            with open(path, "w", encoding="utf-8") as save_file:
                save_file.write("{broken json")

            self.assertIsNone(savegame.load_game(name))
        finally:
            if os.path.exists(path):
                os.remove(path)


if __name__ == "__main__":
    unittest.main()