"""Confidence, warping, and inventory: the economies every close touches."""

import unittest

from ledger import store, model
from ledger.tests.test_store_model import Harness

SNAPSHOT = {
    "name": "Test Character",
    "abilities": {"Ride": {"score": 4, "xp": 7}},
    "confidence": 3,
    "inventory": {"crossbow": 1},
}

SNAPSHOT_MIGHT = {
    "name": "Aethon (the familiar)",
    "abilities": {},
    "might": {"max": 13, "pool": 13},
}


class TestConfidence(unittest.TestCase):
    def setUp(self):
        self.h = Harness()
        self.append = self.h.append
        self.append("build_snapshot", "rothar", SNAPSHOT)

    def tearDown(self):
        self.h.close()

    def test_gain_and_spend(self):
        self.append("confidence_gain", "rothar",
                    {"points": 3, "reason": "the close's award"})
        state = self.h.fold()["rothar"]
        self.assertEqual(state.confidence, 6)
        self.append("confidence_spend", "rothar",
                    {"points": 2, "reason": "a reroll"})
        state = self.h.fold()["rothar"]
        self.assertEqual(state.confidence, 4)

    def test_overspend_rejected_at_write_time(self):
        state = self.h.fold()["rothar"]
        model.check_spend(state, "confidence_spend", {"points": 3})
        with self.assertRaises(store.LedgerError):
            model.check_spend(state, "confidence_spend", {"points": 4})

    def test_negative_pool_is_model_error(self):
        self.append("build_snapshot", "bird",
                    dict(SNAPSHOT, name="Another", confidence=0))
        self.append("confidence_spend", "bird",
                    {"points": 1, "reason": "too much"})
        with self.assertRaises(model.ModelError):
            self.h.fold()


class TestWarping(unittest.TestCase):
    def setUp(self):
        self.h = Harness()
        self.append = self.h.append
        self.append("build_snapshot", "rothar", SNAPSHOT)

    def tearDown(self):
        self.h.close()

    def test_gain_for_a_human(self):
        self.append("warping_gain", "rothar",
                    {"points": 1, "cause": "the ritual's annual drip"})
        state = self.h.fold()["rothar"]
        self.assertEqual(state.warping, 1)

    def test_might_creatures_immune_at_write_time(self):
        self.append("build_snapshot", "aethon", SNAPSHOT_MIGHT)
        states = self.h.fold()
        with self.assertRaises(store.LedgerError) as ctx:
            model.check_spend(states["aethon"], "warping_gain",
                              {"points": 1, "cause": "an aura"})
        self.assertIn("immune to warping", str(ctx.exception))


class TestInventory(unittest.TestCase):
    def setUp(self):
        self.h = Harness()
        self.append = self.h.append
        self.append("build_snapshot", "rothar", SNAPSHOT)

    def tearDown(self):
        self.h.close()

    def test_gain_and_lose(self):
        self.append("item_gain", "rothar",
                    {"item": "the hearing", "quantity": 1})
        state = self.h.fold()["rothar"]
        self.assertEqual(state.inventory["the hearing"], 1)
        self.assertEqual(state.inventory["crossbow"], 1)
        self.append("item_lose", "rothar",
                    {"item": "crossbow", "quantity": 1})
        state = self.h.fold()["rothar"]
        self.assertEqual(state.inventory["crossbow"], 0)

    def test_overlose_rejected_at_write_time(self):
        state = self.h.fold()["rothar"]
        model.check_spend(state, "item_lose", {"item": "crossbow",
                                               "quantity": 1})
        with self.assertRaises(store.LedgerError):
            model.check_spend(state, "item_lose", {"item": "crossbow",
                                                   "quantity": 2})


if __name__ == "__main__":
    unittest.main()
