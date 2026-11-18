"""Context control tests: seasons, brief, diff, the dashboard block."""

import tempfile
import unittest
from pathlib import Path

from ledger import audit, cli, store, model, render
from ledger.tests.test_store_model import SNAPSHOT

CONFIG = {"characters": {"rothar": "Rothar of the Vale"},
          "places": {"hold": "The Hold (a place)"}}


class SeasonHarness:
    """A scratch ledger, appended to directly (validation still runs)."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "test.db"
        self.conn = store.open_db(self.db)

    def append(self, type_, actor, payload, season="Spring 1230",
               session=None):
        return store.append(self.conn, season, session, type_, actor, payload)

    def events(self):
        self.conn.close()
        self.conn = store.open_db(self.db)
        return store.read_events(self.conn)

    def close(self):
        self.conn.close()
        self.tmp.cleanup()


class TestSeasons(unittest.TestCase):
    def test_season_ordering(self):
        # Winter 1230-31 is the winter that follows Autumn 1230;
        # Spring 1231 follows it (the stamp's first number is the year).
        chain = ["Spring 1230", "Summer 1230", "Autumn 1230",
                 "Winter 1230-31", "Spring 1231"]
        keys = [model.season_key(s) for s in chain]
        self.assertEqual(keys, sorted(keys))

    def test_case_tolerated(self):
        self.assertEqual(model.season_key("winter 1230-31"),
                         model.season_key("Winter 1230-31"))

    def test_bad_stamps_raise(self):
        for bad in ("Bogustide 1230", "Winter", "", "Spring never"):
            with self.assertRaises(model.ModelError):
                model.season_key(bad)


class TestCurrentSeason(unittest.TestCase):
    def setUp(self):
        self.h = SeasonHarness()

    def tearDown(self):
        self.h.close()

    def test_cursor_is_latest_stamp(self):
        self.h.append("award_xp", "rothar",
                      {"target": "ability", "name": "Ride", "amount": 5})
        self.h.append("award_xp", "rothar",
                      {"target": "ability", "name": "Ride", "amount": 5},
                      season="Winter 1230-31")
        # A backfill stamped with an older season cannot move the cursor.
        self.h.append("award_xp", "rothar",
                      {"target": "ability", "name": "Ride", "amount": 5},
                      season="Summer 1230")
        self.assertEqual(model.current_season(self.h.events()),
                         "Winter 1230-31")

    def test_no_events(self):
        self.assertIsNone(model.current_season([]))


class TestNearCompletion(unittest.TestCase):
    def test_halfway_or_further(self):
        state = model.ActorState(actor="rothar")
        state.abilities["Ride"] = 57          # 4 (7/25): not halfway
        state.abilities["Bargain"] = 23       # 2 (8/15): halfway
        state.abilities["Latin"] = 75         # 5 (0/30): not in progress
        self.assertEqual(model.near_completion(state),
                         ["Bargain 2 (8/15 toward 3)"])

    def test_reputations_are_never_near(self):
        # The drip rule holds reputation scores as explicit facts;
        # there is no derived progress to be near.
        state = model.ActorState(actor="rothar")
        state.reputations["Redcap (the marches)"] = {"score": 0, "points": 4}
        self.assertEqual(model.near_completion(state), [])


class TestBrief(unittest.TestCase):
    def setUp(self):
        self.h = SeasonHarness()
        self.h.append("build_snapshot", "rothar", SNAPSHOT)
        self.h.append("award_xp", "rothar", {          # Ride 4 (7/25) -> 5
            "target": "ability", "name": "Ride", "amount": 18},
            season="Winter 1230-31")
        self.h.append("award_xp", "rothar", {          # Bargain 2 (8/15): near
            "target": "ability", "name": "Bargain", "amount": 8},
            season="Winter 1230-31")
        self.h.append("confidence_gain", "rothar",
                      {"points": 3, "reason": "the close's +3"},
                      season="Winter 1230-31")
        self.h.append("vis_gain", "hold",
                      {"art": "Vim", "pawns": 4, "origin": "the spring"},
                      season="Winter 1230-31")

    def tearDown(self):
        self.h.close()

    def test_brief_headlines_and_tail(self):
        joined = "\n".join(cli.format_brief(CONFIG, self.h.events()))
        self.assertIn("Season: Winter 1230-31", joined)
        self.assertIn("rothar — Rothar of the Vale", joined)
        self.assertIn("vis: Auram 3", joined)
        self.assertIn("purse: 10 pounds", joined)
        self.assertIn("confidence 6", joined)       # snapshot 3 + the +3
        self.assertIn("toward: Bargain 2 (8/15 toward 3)", joined)
        self.assertIn("Ledger tail — Winter 1230-31", joined)
        self.assertIn("confidence_gain", joined)

    def test_brief_actor_filter(self):
        joined = "\n".join(cli.format_brief(CONFIG, self.h.events(),
                                            ["hold"]))
        self.assertIn("hold — The Hold (a place)", joined)
        self.assertNotIn("rothar — Rothar of the Vale", joined)

    def test_brief_place_without_snapshot(self):
        joined = "\n".join(cli.format_brief(CONFIG, self.h.events(),
                                            ["hold"]))
        self.assertIn("vis: Vim 4", joined)


class TestDiff(unittest.TestCase):
    def setUp(self):
        self.h = SeasonHarness()
        self.h.append("build_snapshot", "rothar", SNAPSHOT)
        self.h.append("award_xp", "rothar", {
            "target": "ability", "name": "Ride", "amount": 18},
            season="Winter 1230-31")
        self.h.append("vis_gain", "rothar",
                      {"art": "Auram", "pawns": 2, "origin": "the storm"},
                      season="Winter 1230-31")
        self.h.append("confidence_gain", "rothar",
                      {"points": 3, "reason": "the close's +3"},
                      season="Winter 1230-31")
        self.h.append("learn_spell", "rothar", {
            "name": "Carriage of the Sturdy Beast", "technique": "Rego",
            "form": "Animal", "level": 10, "source": "text", "note": ""},
            season="Winter 1230-31")
        self.h.append("reputation_gain", "rothar", {
            "name": "Redcap", "group": "the marches", "points": 2},
            season="Winter 1230-31")

    def tearDown(self):
        self.h.close()

    def test_diff_reports_the_moves(self):
        joined = "\n".join(cli.format_diff(self.h.events(),
                                            "Winter 1230-31"))
        self.assertIn("Diff since Winter 1230-31 (events 2-6)", joined)
        self.assertIn("Ride: 4 (7/25 toward 5) -> 5 (0/30 toward 6) (+18 xp)",
                      joined)
        self.assertIn("vis Auram: 3 -> 5 (+2)", joined)
        self.assertIn("confidence: 3 -> 6 (+3)", joined)
        self.assertIn("spell: Carriage of the Sturdy Beast (ReAn 10)",
                      joined)
        # The snapshot carries Redcap at score 1 (2 points); the gain
        # spreads points under the drip rule, the score holds.
        self.assertIn("reputation Redcap (the marches): 1 (2 points) "
                      "-> 1 (4 points)", joined)

    def test_diff_before_season_is_the_baseline(self):
        # The snapshot sits before the window: a diff from before the
        # cutover includes it as movement, from after does not.
        joined = "\n".join(cli.format_diff(self.h.events(),
                                            "Spring 1230"))
        self.assertIn("Ride: 0 (0/5 toward 1) -> 5 (0/30 toward 6) (+75 xp)",
                      joined)

    def test_diff_nothing_moved(self):
        joined = "\n".join(cli.format_diff(self.h.events(), "Spring 1231"))
        self.assertIn("(nothing moved)", joined)

    def test_diff_actor_filter(self):
        joined = "\n".join(cli.format_diff(self.h.events(),
                                           "Winter 1230-31", ["hold"]))
        self.assertIn("(nothing moved)", joined)

    def test_diff_bad_since_raises(self):
        with self.assertRaises(model.ModelError):
            cli.format_diff(self.h.events(), "Bogustide 1230")


class TestDashboard(unittest.TestCase):
    def setUp(self):
        self.h = SeasonHarness()
        self.h.append("build_snapshot", "rothar", SNAPSHOT)
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "active.md"

    def tearDown(self):
        self.h.close()
        self.tmp.cleanup()

    def _write(self, season="Spring 1230"):
        events = self.h.events()
        states = model.fold(events)
        self.path.write_text(
            "prose\n\n#+BEGIN: ledger dashboard\n%s\n#+END:\ntrailing\n"
            % render.render_dashboard(states, season,
                                       {"rothar": "Rothar of the Vale"}),
            encoding="utf-8")
        return events

    def test_render_dashboard(self):
        states = model.fold(self.h.events())
        out = render.render_dashboard(states, "Spring 1230",
                                      {"rothar": "Rothar of the Vale"})
        self.assertIn("Current season: Spring 1230", out)
        self.assertIn("| rothar — Rothar of the Vale | Auram 3 | 10 pounds "
                      "| 3 | - | - |", out)
        self.assertIn("Halfway or further toward the next raise:", out)

    def test_audit_agrees_with_fresh_block(self):
        events = self._write()
        report = audit.run_audit(events, {"rothar": "Rothar"}, [self.path],
                                {"rothar": "Rothar of the Vale"})
        self.assertTrue(report.clean, report.problems)
        self.assertEqual(report.blocks_ok, 1)

    def test_stale_season_flagged(self):
        events = self._write(season="Spring 1229")
        report = audit.run_audit(events, {"rothar": "Rothar"}, [self.path],
                                 {"rothar": "Rothar of the Vale"})
        self.assertFalse(report.clean)
        self.assertIn("stale", " ".join(report.problems))

    def test_bad_season_stamp_flagged_not_fatal(self):
        self.h.append("award_xp", "rothar",
                      {"target": "ability", "name": "Ride", "amount": 5},
                      season="Bogustide 1230")
        events = self._write()
        report = audit.run_audit(events, {"rothar": "Rothar"}, [self.path],
                                 {"rothar": "Rothar of the Vale"})
        self.assertFalse(report.clean)
        joined = " ".join(report.problems)
        self.assertIn("unknown season", joined)
        self.assertIn("dashboard cannot derive the season", joined)


if __name__ == "__main__":
    unittest.main()
