"""Ledger and model tests: validation, fold, reversal, invariants."""

import tempfile
import unittest
from pathlib import Path

from ledger import store, model, rules

SNAPSHOT = {
    "name": "Test Character",
    "characteristics": {"Intelligence": "+2"},
    "virtues": ["Skilled Parens"],
    "abilities": {"Ride": {"score": 4, "xp": 7}, "Bargain": 2},
    "arts": {"Auram": {"score": 15, "xp": 0}, "Rego": 9},
    "spells": [{"name": "Aegis of the Hearth", "technique": "Rego",
                "form": "Vim", "level": 15}],
    "vis": {"Auram": 3},
    "purse": {"pounds": 10},
    "inventory": {"crossbow": 1},
    "confidence": 3,
    "warping": 0,
    "reputations": {"Redcap (the marches)": {"score": 1, "points": 2}},
}


class Harness:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.conn = store.open_db(Path(self.tmp.name) / "test.db")

    def append(self, type_, actor, payload, season="Spring 1230", session=None):
        return store.append(self.conn, season, session, type_, actor, payload)

    def fold(self):
        return model.fold(store.read_events(self.conn))

    def close(self):
        self.conn.close()
        self.tmp.cleanup()


class TestLedgerValidation(unittest.TestCase):
    def setUp(self):
        self.h = Harness()

    def tearDown(self):
        self.h.close()

    def test_unknown_type_rejected(self):
        with self.assertRaises(store.LedgerError):
            self.h.append("explode", "rothar", {})

    def test_award_requires_positive_amount(self):
        with self.assertRaises(store.LedgerError):
            self.h.append("award_xp", "rothar",
                          {"target": "ability", "name": "Ride", "amount": 0})
        with self.assertRaises(store.LedgerError):
            self.h.append("award_xp", "rothar",
                          {"target": "ability", "name": "Ride", "amount": -5})

    def test_award_target_must_be_ability_or_art(self):
        with self.assertRaises(store.LedgerError):
            self.h.append("award_xp", "rothar",
                          {"target": "characteristic", "name": "Int", "amount": 5})

    def test_missing_fields_rejected(self):
        for payload in ({}, {"target": "ability"}, {"target": "ability", "name": "X"}):
            with self.assertRaises(store.LedgerError):
                self.h.append("award_xp", "rothar", payload)

    def test_season_required(self):
        with self.assertRaises(store.LedgerError):
            store.append(self.h.conn, "  ", None, "award_xp", "rothar",
                          {"target": "ability", "name": "Ride", "amount": 5})

    def test_aging_die_in_range(self):
        with self.assertRaises(store.LedgerError):
            self.h.append("aging_roll", "rothar",
                          {"year": 1230, "die": 10, "ritual": False})
        with self.assertRaises(store.LedgerError):
            self.h.append("aging_roll", "rothar",
                          {"year": 1230, "die": -1, "ritual": False})

    def test_reputation_points_nonzero(self):
        with self.assertRaises(store.LedgerError):
            self.h.append("reputation_gain", "rothar",
                          {"name": "Redcap", "group": "the marches", "points": 0})


class TestFold(unittest.TestCase):
    def setUp(self):
        self.h = Harness()
        self.append = self.h.append
        self.append("build_snapshot", "rothar", SNAPSHOT)

    def tearDown(self):
        self.h.close()

    def test_award_raises_ability(self):
        # Ride at 4 (7/25): 18 more XP crosses the 25 needed.
        self.append("award_xp", "rothar",
                    {"target": "ability", "name": "Ride", "amount": 18})
        state = self.h.fold()["rothar"]
        self.assertEqual(str(model.ability_progress(state, "Ride")),
                         "5 (0/30 toward 6)")

    def test_award_creates_new_ability(self):
        # Bargain 2 needs 15 XP to reach 3 (the shortform arithmetic).
        self.append("award_xp", "rothar",
                    {"target": "ability", "name": "Folk Ken", "amount": 5})
        state = self.h.fold()["rothar"]
        self.assertEqual(str(model.ability_progress(state, "Folk Ken")),
                         "1 (0/10 toward 2)")

    def test_warping_progression(self):
        # rules/10-long-term-events.md: 5 points -> score 1,
        # 15 points -> score 2, 30 -> 3.
        self.append("warping_gain", "rothar", {"points": 5, "cause": "ritual drip"})
        state = self.h.fold()["rothar"]
        self.assertEqual(str(model.warping_progress(state)), "1 (0/10 toward 2)")
        self.append("warping_gain", "rothar", {"points": 10, "cause": "more"})
        state = self.h.fold()["rothar"]
        self.assertEqual(str(model.warping_progress(state)), "2 (0/15 toward 3)")

    def test_vis_and_purse_balances(self):
        self.append("vis_gain", "rothar", {"art": "Auram", "pawns": 2, "origin": "storm"})
        self.append("purse_debit", "rothar",
                    {"amount": 10, "denomination": "pounds", "reason": "member rate"})
        state = self.h.fold()["rothar"]
        self.assertEqual(state.vis["Auram"], 5)
        self.assertEqual(state.purse["pounds"], 0)

    def test_reverse_skips_event(self):
        event_id = self.append("award_xp", "rothar",
                               {"target": "ability", "name": "Ride", "amount": 18})
        self.assertEqual(str(model.ability_progress(
            self.h.fold()["rothar"], "Ride")), "5 (0/30 toward 6)")
        store.reverse(self.h.conn, event_id, "Spring 1230", None, "wrong name")
        self.assertEqual(str(model.ability_progress(
            self.h.fold()["rothar"], "Ride")), "4 (7/25 toward 5)")

    def test_reverse_twice_rejected(self):
        event_id = self.append("award_xp", "rothar",
                               {"target": "ability", "name": "Ride", "amount": 1})
        store.reverse(self.h.conn, event_id, "Spring 1230", None, "mistake")
        with self.assertRaises(store.LedgerError):
            store.reverse(self.h.conn, event_id, "Spring 1230", None, "again")

    def test_reverse_nonexistent_rejected(self):
        with self.assertRaises(store.LedgerError):
            store.reverse(self.h.conn, 999, "Spring 1230", None, "nope")

    def test_negative_pool_is_model_error(self):
        self.append("vis_spend", "rothar",
                    {"art": "Auram", "pawns": 99, "purpose": "too much"})
        with self.assertRaises(model.ModelError):
            self.h.fold()

    def test_check_spend_rejects_overspend(self):
        states = self.h.fold()
        with self.assertRaises(store.LedgerError):
            model.check_spend(states["rothar"], "vis_spend",
                              {"art": "Auram", "pawns": 4})
        with self.assertRaises(store.LedgerError):
            model.check_spend(states["rothar"], "purse_debit",
                              {"amount": 11, "denomination": "pounds"})
        with self.assertRaises(store.LedgerError):
            model.check_spend(states["rothar"], "confidence_spend", {"points": 4})
        model.check_spend(states["rothar"], "vis_spend",
                          {"art": "Auram", "pawns": 3})

    def test_fold_deterministic(self):
        first = self.h.fold()
        self.append("award_xp", "rothar",
                    {"target": "art", "name": "Auram", "amount": 3})
        second = self.h.fold()
        self.assertEqual(second["rothar"].abilities, first["rothar"].abilities)
        self.assertEqual(second["rothar"].arts["Auram"],
                         first["rothar"].arts["Auram"] + 3)
        # Re-folding the same events gives the same answer.
        self.assertEqual(model.fold(store.read_events(self.h.conn)), second)

    def test_place_actor_supported(self):
        # A troupe can hold stakes at several covenants and houses;
        # each is its own actor holding vis, purses, inventory.
        self.append("vis_gain", "hold",
                    {"art": "Vim", "pawns": 4, "origin": "spring harvest"})
        self.append("vis_gain", "covenant",
                    {"art": "Auram", "pawns": 2, "origin": "the tithe"})
        hold = self.h.fold()["hold"]
        covenant = self.h.fold()["covenant"]
        self.assertEqual(hold.vis["Vim"], 4)
        self.assertEqual(covenant.vis["Auram"], 2)


class TestReputations(unittest.TestCase):
    def setUp(self):
        self.h = Harness()
        self.append = self.h.append

    def tearDown(self):
        self.h.close()

    def test_reputation_drip_holds_score(self):
        # The saga's drip rule: points spread while the score is held;
        # the score raises only by an explicit event.
        self.append("reputation_gain", "rothar",
                    {"name": "Redcap", "group": "the marches", "points": 6})
        state = self.h.fold()["rothar"]
        # Six points would buy score 1 (5) -- but the drip holds 0.
        self.assertEqual(state.reputations["Redcap (the marches)"],
                         {"score": 0, "points": 6})
        self.append("reputation_gain", "rothar",
                    {"name": "Redcap", "group": "the marches",
                     "points": -5, "score": 1, "reason": "the drip lands"})
        state = self.h.fold()["rothar"]
        self.assertEqual(state.reputations["Redcap (the marches)"],
                         {"score": 1, "points": 1})

    def test_reputation_snapshot_shapes(self):
        # Int shorthand: score only, zero points.
        snap = dict(SNAPSHOT,
                    reputations={"Steady hand (Hermetic)": 1,
                                 "Redcap (the marches)": {"score": 1, "points": 2}})
        self.append("build_snapshot", "rothar", snap)
        state = self.h.fold()["rothar"]
        self.assertEqual(state.reputations["Steady hand (Hermetic)"],
                         {"score": 1, "points": 0})
        self.assertEqual(state.reputations["Redcap (the marches)"],
                         {"score": 1, "points": 2})

    def test_general_reputation_displays_ability_grammar(self):
        # General reputations bank per RAW: the bank since the last
        # scored raise, against the ability-style next cost.
        self.assertEqual(
            model.reputation_display(
                "Keeper of the Hold (a tribunal)",
                {"score": 1, "points": 6}),
            "1 (6/10 toward 2)")

    def test_acclaim_displays_the_cumulative_ladder(self):
        # House Acclaim's points are the SPREAD total, read against
        # the cumulative thresholds 5/15/30/50 -- never against the
        # ability-style incremental cost (the player's catch,
        # Summer 1231: "11/10 toward 2" read as over-threshold).
        self.assertEqual(
            model.reputation_display(
                "House Acclaim (Bonisagus)", {"score": 1, "points": 11}),
            "1 (11/15 toward 2)")
        self.assertEqual(
            model.reputation_display(
                "House Acclaim (Flambeau)", {"score": 0, "points": 0}),
            "0 (0/5 toward 1)")
        self.assertEqual(
            model.reputation_display(
                "House Acclaim (Bonisagus)", {"score": 4, "points": 55}),
            "4 (55 spread -- the ladder's ceiling)")


class TestSnapshot(unittest.TestCase):
    def setUp(self):
        self.h = Harness()
        self.append = self.h.append

    def tearDown(self):
        self.h.close()

    def test_snapshot_conversion_to_pools(self):
        self.append("build_snapshot", "rothar", SNAPSHOT)
        state = self.h.fold()["rothar"]
        # Ride 4 (7/25 toward 5) -> pool 50 + 7 = 57.
        self.assertEqual(state.abilities["Ride"], 57)
        prog = model.ability_progress(state, "Ride")
        self.assertEqual(str(prog), "4 (7/25 toward 5)")
        # Bargain 2, no xp -> pool 15.
        self.assertEqual(state.abilities["Bargain"], 15)
        # Auram 15 -> pool 120.
        self.assertEqual(state.arts["Auram"], 120)
        self.assertEqual(str(model.art_progress(state, "Auram")), "15 (0/16 toward 16)")
        self.assertEqual(state.vis["Auram"], 3)
        self.assertEqual(state.purse["pounds"], 10)
        self.assertEqual(state.confidence, 3)
        self.assertEqual(state.reputations["Redcap (the marches)"],
                         {"score": 1, "points": 2})
        self.assertEqual(len(state.spells), 1)

    def test_second_snapshot_rejected_at_fold(self):
        # The ledger accepts the event; the fold refuses to read it, and
        # the CLI refuses the write (cli._append_checked).
        self.append("build_snapshot", "rothar", SNAPSHOT)
        self.append("build_snapshot", "rothar", SNAPSHOT)
        with self.assertRaises(model.ModelError):
            self.h.fold()

    def test_ambiguous_snapshot_xp_rejected(self):
        bad = dict(SNAPSHOT, abilities={"Ride": {"score": 4, "xp": 25}})
        self.append("build_snapshot", "rothar", bad)
        with self.assertRaises(model.ModelError):
            self.h.fold()


class TestLedgerPersistence(unittest.TestCase):
    def test_events_survive_reopen(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "test.db"
            conn = store.open_db(db)
            store.append(conn, "Spring 1230", 19, "build_snapshot",
                          "rothar", SNAPSHOT)
            conn.close()
            conn = store.open_db(db)
            events = store.read_events(conn)
            conn.close()
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0]["payload"]["name"], "Test Character")

    def test_read_filters(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "test.db"
            conn = store.open_db(db)
            store.append(conn, "Spring 1230", 19, "award_xp", "rothar",
                          {"target": "ability", "name": "Ride", "amount": 5})
            store.append(conn, "Summer 1230", 19, "award_xp", "aegir",
                          {"target": "ability", "name": "Survival", "amount": 5})
            conn.close()
            conn = store.open_db(db)
            self.assertEqual(len(store.read_events(conn, season="Spring 1230")), 1)
            self.assertEqual(len(store.read_events(conn, actor="aegir")), 1)
            self.assertEqual(len(store.read_events(conn, type_="award_xp")), 2)
            last = store.read_events(conn, limit=1)
            self.assertEqual(last[0]["actor"], "aegir")
            conn.close()


if __name__ == "__main__":
    unittest.main()
