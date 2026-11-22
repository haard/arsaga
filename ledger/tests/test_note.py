"""note_set: the hand-written flavor that rides rendered rows."""

import unittest

from ledger import store
from ledger.render import note_for
from ledger.tests.test_store_model import Harness

SNAPSHOT = {
    "name": "Test Character",
    "abilities": {"Single Weapon": {"score": 4, "xp": 0}},
}


class TestNote(unittest.TestCase):
    def setUp(self):
        self.h = Harness()
        self.append = self.h.append
        self.append("build_snapshot", "rothar", SNAPSHOT)

    def tearDown(self):
        self.h.close()

    def test_note_lands_in_the_fold_and_renders(self):
        self.append("note_set", "rothar",
                    {"target": "abilities", "key": "abilities:Single Weapon",
                     "text": "longsword"})
        state = self.h.fold()["rothar"]
        self.assertEqual(state.notes["abilities:Single Weapon"], "longsword")
        self.assertEqual(
            note_for(state, "abilities", "Single Weapon"), "longsword")
        self.assertEqual(note_for(state, "abilities", "Ride"), "")

    def test_validation_requires_target_key_text(self):
        with self.assertRaises(store.LedgerError):
            self.append("note_set", "rothar",
                        {"target": "abilities", "key": "abilities:Ride"})
        with self.assertRaises(store.LedgerError):
            self.append("note_set", "rothar",
                        {"target": "abilities", "key": "abilities:Ride",
                         "text": 3})

    def test_note_overwrites_on_repeat(self):
        for text in ("shortsword", "longsword"):
            self.append("note_set", "rothar",
                        {"target": "abilities",
                         "key": "abilities:Single Weapon", "text": text})
        state = self.h.fold()["rothar"]
        self.assertEqual(state.notes["abilities:Single Weapon"], "longsword")


if __name__ == "__main__":
    unittest.main()
