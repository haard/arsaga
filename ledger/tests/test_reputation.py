"""reputation_gain: a new Reputation at score 1, then the points bank."""

import unittest

from ledger import store, model
from ledger.tests.test_store_model import Harness

SNAPSHOT = {"name": "Test Character", "abilities": {}}


class TestReputation(unittest.TestCase):
    def setUp(self):
        self.h = Harness()
        self.append = self.h.append
        self.append("build_snapshot", "rothar", SNAPSHOT)

    def tearDown(self):
        self.h.close()

    def test_new_reputation_with_explicit_score(self):
        self.append("reputation_gain", "rothar",
                    {"name": "Negotiator", "group": "Local", "points": 3,
                     "score": 1, "reason": "the ford, the square, the table"})
        rep = self.h.fold()["rothar"].reputations["Negotiator (Local)"]
        self.assertEqual(rep, {"score": 1, "points": 3})
        self.assertEqual(model.reputation_display("Negotiator (Local)", rep),
                         "1 (3/10 toward 2)")

    def test_points_bank_and_score_holds(self):
        for _ in range(2):
            self.append("reputation_gain", "rothar",
                        {"name": "Negotiator", "group": "Local",
                         "points": 1, "reason": "a deed"})
        rep = self.h.fold()["rothar"].reputations["Negotiator (Local)"]
        self.assertEqual(rep, {"score": 0, "points": 2})

    def test_validation(self):
        with self.assertRaises(store.LedgerError):
            self.append("reputation_gain", "rothar",
                        {"name": "Negotiator", "group": "Local",
                         "points": 0})
        with self.assertRaises(store.LedgerError):
            self.append("reputation_gain", "rothar",
                        {"name": "Negotiator", "points": 1})


if __name__ == "__main__":
    unittest.main()
