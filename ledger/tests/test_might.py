"""The Might pool: spend, recover, and the write-time bounds."""

import unittest

from ledger import store, model
from ledger.tests.test_store_model import Harness

SNAPSHOT_MIGHT = {
    "name": "Aethon (the familiar)",
    "abilities": {"Second Sight": {"score": 3, "xp": 4}},
    "might": {"max": 13, "pool": 13},
}


class TestMightPool(unittest.TestCase):
    def setUp(self):
        self.h = Harness()
        self.append = self.h.append
        self.append("build_snapshot", "aethon", SNAPSHOT_MIGHT)

    def tearDown(self):
        self.h.close()

    def test_snapshot_sets_pool(self):
        state = self.h.fold()["aethon"]
        self.assertEqual((state.might_max, state.might_pool), (13, 13))

    def test_snapshot_pool_defaults_to_max(self):
        self.append("build_snapshot", "bird",
                    dict(SNAPSHOT_MIGHT, name="Another", might={"max": 5}))
        state = self.h.fold()["bird"]
        self.assertEqual((state.might_max, state.might_pool), (5, 5))

    def test_spend_and_recover(self):
        self.append("might_spend", "aethon",
                    {"points": 3, "reason": "the speech"})
        state = self.h.fold()["aethon"]
        self.assertEqual(state.might_pool, 10)
        self.append("might_recover", "aethon",
                    {"points": 1, "reason": "a day and night aloft"})
        state = self.h.fold()["aethon"]
        self.assertEqual(state.might_pool, 11)

    def test_overspend_is_model_error(self):
        self.append("might_spend", "aethon",
                    {"points": 14, "reason": "too much"})
        with self.assertRaises(model.ModelError):
            self.h.fold()

    def test_overfill_is_model_error(self):
        self.append("might_recover", "aethon",
                    {"points": 1, "reason": "already full"})
        with self.assertRaises(model.ModelError):
            self.h.fold()

    def test_write_time_checks(self):
        states = self.h.fold()
        state = states["aethon"]
        model.check_spend(state, "might_spend", {"points": 13})
        with self.assertRaises(store.LedgerError):
            model.check_spend(state, "might_spend", {"points": 14})
        with self.assertRaises(store.LedgerError):
            model.check_spend(state, "might_recover", {"points": 1})

    def test_bad_snapshot_might_rejected(self):
        with self.assertRaises(store.LedgerError):
            self.append("build_snapshot", "bad",
                        dict(SNAPSHOT_MIGHT, might={"max": 5, "pool": 6}))
        with self.assertRaises(store.LedgerError):
            self.append("build_snapshot", "bad2",
                        dict(SNAPSHOT_MIGHT, might={"pool": 5}))

    def test_human_actors_have_no_might(self):
        # A fresh actor folds to 0/0: humans have no Might pool.
        fresh = model.ActorState(actor="rothar")
        self.assertEqual((fresh.might_max, fresh.might_pool), (0, 0))
        with self.assertRaises(store.LedgerError):
            model.check_spend(fresh, "might_spend", {"points": 1})

    def test_might_creatures_never_warp(self):
        # rules/10-long-term-events.md: "Creatures with a Might score
        # are absolutely immune to warping."
        states = self.h.fold()
        with self.assertRaises(store.LedgerError) as ctx:
            model.check_spend(states["aethon"], "warping_gain",
                              {"points": 1, "cause": "an aura"})
        self.assertIn("immune to warping", str(ctx.exception))
        self.append("warping_gain", "aethon",
                    {"points": 1, "cause": "slipped past the check"})
        with self.assertRaises(model.ModelError) as ctx:
            self.h.fold()
        self.assertIn("immune to warping", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
