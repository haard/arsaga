"""The optional house rules: the reputation drip and the language drip.

Both are switched in ledger.toml's [houserules]; absent or false is
RAW (state/saga.md, "Optional house rules").
"""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from ledger import cli, model, store

SNAPSHOT = {
    "name": "Test Character",
    "abilities": {"German": {"score": 1, "xp": 0},
                  "Latin": {"score": 4, "xp": 0}},
}


class Saga:
    """A scratch saga with one snapshotted character."""

    def __init__(self, houserules: str = ""):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "ledger.toml").write_text(
            '[paths]\ndb = "%s"\n\n[characters]\nrothar = "Rothar"\n\n'
            '[houserules]\n%s\n' % (self.dir / "ledger.db", houserules),
            encoding="utf-8")
        store.open_db(self.dir / "ledger.db").close()
        snap = self.dir / "snap.json"
        snap.write_text(json.dumps(SNAPSHOT), encoding="utf-8")
        rc, _, err = self.run("snapshot", "rothar", str(snap),
                              "--season", "Spring 1220")
        assert rc == 0, err

    def run(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = cli.main(["--saga", str(self.dir)] + list(argv))
        return rc, out.getvalue(), err.getvalue()

    def state(self):
        conn = store.open_db(self.dir / "ledger.db")
        try:
            return model.fold(store.read_events(conn))["rothar"]
        finally:
            conn.close()

    def rep(self, *extra, season="Summer 1220"):
        return self.run("reputation", "rothar", "--name", "Negotiator",
                        "--group", "Local", "--reason", "deeds",
                        "--season", season, *extra)

    def award(self, name, xp, source, season="Summer 1220"):
        return self.run("award", "rothar", "--ability", name, str(xp),
                        "--source", source, "--reason", "the season",
                        "--season", season)

    def close(self):
        self.tmp.cleanup()


class TestReputationRaw(unittest.TestCase):
    """No house rule: the raise lands when the bank reaches the cost."""

    def setUp(self):
        self.s = Saga()

    def tearDown(self):
        self.s.close()

    def test_raise_lands_and_cost_leaves_the_bank(self):
        self.assertEqual(self.s.rep("--points", "1", "--score", "1")[0], 0)
        rc, out, _ = self.s.rep("--points", "11")
        self.assertEqual(rc, 0)
        self.assertIn("raise to 2", out)
        rep = self.s.state().reputations["Negotiator (Local)"]
        self.assertEqual(rep, {"score": 2, "points": 2})

    def test_large_bank_raises_more_than_once(self):
        self.s.rep("--points", "1", "--score", "1")
        self.s.rep("--points", "25")
        rep = self.s.state().reputations["Negotiator (Local)"]
        self.assertEqual(rep, {"score": 3, "points": 1})

    def test_unscored_reputation_notes_the_start(self):
        rc, out, _ = self.s.rep("--points", "1")
        self.assertEqual(rc, 0)
        self.assertIn("starts at 1", out)


class TestReputationDrip(unittest.TestCase):
    """The drip: the score holds until the SG lands the raise."""

    def setUp(self):
        self.s = Saga("reputation_drip = true")

    def tearDown(self):
        self.s.close()

    def test_score_holds_then_raise_lands(self):
        self.s.rep("--points", "1", "--score", "1")
        rc, out, _ = self.s.rep("--points", "11")
        self.assertEqual(rc, 0)
        self.assertIn("held", out)
        rep = self.s.state().reputations["Negotiator (Local)"]
        self.assertEqual(rep, {"score": 1, "points": 12})
        rc, _, err = self.s.rep("--raise", season="Spring 1221")
        self.assertEqual(rc, 0, err)
        rep = self.s.state().reputations["Negotiator (Local)"]
        self.assertEqual(rep, {"score": 2, "points": 2})

    def test_raise_refused_short_of_the_cost(self):
        self.s.rep("--points", "3", "--score", "1")
        rc, _, err = self.s.rep("--raise")
        self.assertEqual(rc, 1)
        self.assertIn("banks 3 of the 10", err)

    def test_raise_takes_no_points(self):
        self.s.rep("--points", "12", "--score", "1")
        rc, _, _ = self.s.rep("--raise", "--points", "1")
        self.assertEqual(rc, 1)

    def test_brief_names_the_rule(self):
        conn = store.open_db(self.s.dir / "ledger.db")
        events = store.read_events(conn)
        conn.close()
        lines = cli.format_brief({"houserules": {"reputation_drip": True}},
                                 events)
        self.assertIn("House rules on: reputation drip", lines)

    def test_brief_warns_on_unknown_or_malformed_switches(self):
        lines = cli.format_brief({"houserules": {"langauge_drip": True,
                                                 "vis_hunt": "true",
                                                 "language_drip": False}},
                                 [])
        warnings = [l for l in lines if l.startswith("WARNING")]
        self.assertEqual(len(warnings), 2)
        self.assertIn("'langauge_drip'", warnings[0])
        self.assertIn("vis_hunt = 'true'", warnings[1])
        self.assertFalse(any(l.startswith("House rules on") for l in lines))


class TestLanguageDrip(unittest.TestCase):
    def setUp(self):
        self.s = Saga("language_drip = true")

    def tearDown(self):
        self.s.close()

    def test_drip_lands(self):
        rc, _, err = self.s.award("German", 2, "language-drip")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.s.state().abilities["German"], 7)

    def test_at_most_two_a_season(self):
        self.assertEqual(self.s.award("German", 3, "language-drip")[0], 1)

    def test_once_a_season(self):
        self.s.award("German", 1, "language-drip")
        rc, _, err = self.s.award("German", 1, "language-drip")
        self.assertEqual(rc, 1)
        self.assertIn("already took", err)

    def test_not_on_top_of_the_language_as_source(self):
        self.s.award("German", 4, "practice")
        rc, _, err = self.s.award("German", 2, "language-drip")
        self.assertEqual(rc, 1)
        self.assertIn("advancement source", err)

    def test_other_seasons_source_does_not_block(self):
        self.s.award("German", 4, "practice", season="Spring 1220")
        self.assertEqual(self.s.award("German", 2, "language-drip")[0], 0)

    def test_stops_at_three(self):
        self.assertEqual(self.s.award("Latin", 1, "language-drip")[0], 1)

    def test_never_carries_past_three(self):
        self.s.award("German", 24, "practice", season="Spring 1220")
        rc, _, err = self.s.award("German", 2, "language-drip")
        self.assertEqual(rc, 1)
        self.assertIn("at most 1", err)


class TestLanguageDripOff(unittest.TestCase):
    def test_refused_without_the_switch(self):
        s = Saga()
        try:
            rc, _, err = s.award("German", 2, "language-drip")
            self.assertEqual(rc, 1)
            self.assertIn("language_drip = true", err)
        finally:
            s.close()


if __name__ == "__main__":
    unittest.main()
