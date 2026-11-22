"""learn_spell / spell_forget: corrections without touching a snapshot."""

import unittest

from ledger import store, model
from ledger.tests.test_store_model import Harness

SNAPSHOT = {"name": "Test Character", "abilities": {},
            "spells": [{"name": "Bind Wound", "technique": "Creo",
                        "form": "Corpus", "level": 15}]}


class TestSpell(unittest.TestCase):
    def setUp(self):
        self.h = Harness()
        self.append = self.h.append
        self.append("build_snapshot", "rothar", SNAPSHOT)

    def tearDown(self):
        self.h.close()

    def test_correct_is_forget_then_learn(self):
        self.append("spell_forget", "rothar",
                    {"name": "Bind Wound", "reason": "RAW level is 10"})
        self.append("learn_spell", "rothar",
                    {"name": "Bind Wound", "technique": "Creo",
                     "form": "Corpus", "level": 10})
        spells = self.h.fold()["rothar"].spells
        self.assertEqual([(s["name"], s["level"]) for s in spells],
                         [("Bind Wound", 10)])

    def test_forgetting_an_unknown_spell_is_model_error(self):
        self.append("spell_forget", "rothar", {"name": "Pilum of Fire"})
        with self.assertRaises(model.ModelError):
            self.h.fold()

    def test_forget_needs_a_name(self):
        with self.assertRaises(store.LedgerError):
            self.append("spell_forget", "rothar", {"reason": "x"})


if __name__ == "__main__":
    unittest.main()
