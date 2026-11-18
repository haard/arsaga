"""The dice log: every roll logged, sealed results hidden until revealed."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from ledger import cli, store


class SagaDir:
    """A scratch saga: a config pointing at an empty ledger."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "ledger.toml").write_text(
            '[paths]\ndb = "%s"\n' % (self.dir / "ledger.db"),
            encoding="utf-8")
        store.open_db(self.dir / "ledger.db").close()

    def run(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(["--saga", str(self.dir)] + list(argv))
        return rc, out.getvalue()

    def close(self):
        self.tmp.cleanup()


class TestRollStorage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.conn = store.open_db(Path(self.tmp.name) / "test.db")

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def test_append_and_read(self):
        one = store.append_roll(self.conn, "Spring 1230", 22, "rothar",
                                 "stress", 2, False, 14, False, 0,
                                 "the road's read",
                                 ["stress die: 1", "re-roll: 7", "result 14"])
        two = store.append_roll(self.conn, "Summer 1230", None, "",
                                 "simple", 0, True, 8, False, 0,
                                 "the courier's luck", ["simple die: 8"])
        self.assertEqual((one, two), (1, 2))
        rolls = store.read_rolls(self.conn)
        self.assertEqual([r["id"] for r in rolls], [1, 2])
        self.assertEqual(rolls[0]["season"], "Spring 1230")
        self.assertEqual(rolls[0]["actor"], "rothar")
        self.assertFalse(rolls[0]["secret"])
        self.assertTrue(rolls[1]["secret"])
        self.assertFalse(rolls[1]["session"])
        self.assertEqual(rolls[1]["lines"], ["simple die: 8"])

    def test_filters(self):
        for season, actor in (("Spring 1230", "rothar"), ("Spring 1230", "aegir"),
                              ("Summer 1230", "rothar")):
            store.append_roll(self.conn, season, None, actor, "simple", 0,
                               False, 5, False, 0, "purpose", ["simple die: 5"])
        self.assertEqual([r["actor"] for r in
                          store.read_rolls(self.conn, actor="rothar")],
                         ["rothar", "rothar"])
        self.assertEqual(len(store.read_rolls(self.conn,
                                              season="Spring 1230")), 2)
        self.assertEqual(len(store.read_rolls(self.conn, limit=1)), 1)
        self.assertEqual(len(store.read_rolls(self.conn, limit=0)), 0)

    def test_validation(self):
        with self.assertRaises(store.LedgerError):
            store.append_roll(self.conn, "Spring 1230", None, "", "d10", 0,
                               False, 5, False, 0, "purpose", [])
        for bad in ("", "   "):
            with self.assertRaises(store.LedgerError):
                store.append_roll(self.conn, "Spring 1230", None, "",
                                   "simple", 0, False, 5, False, 0, bad, [])


class TestCastCli(unittest.TestCase):
    def setUp(self):
        self.saga = SagaDir()

    def tearDown(self):
        self.saga.close()

    def test_open_roll_prints_and_logs(self):
        rc, out = self.saga.run("cast", "--type", "simple",
                                "--season", "Spring 1230",
                                "--purpose", "the road's read")
        self.assertEqual(rc, 0)
        self.assertIn("simple die:", out)
        self.assertIn("roll 1 logged (Spring 1230)", out)
        rc, out = self.saga.run("rolls")
        self.assertIn("the road's read", out)
        self.assertIn("simple die:", out)
        self.assertNotIn("sealed", out)

    def test_secret_roll_seals(self):
        rc, out = self.saga.run("cast", "--secret", "--season", "Spring 1230",
                                "--purpose", "the courier's luck")
        self.assertEqual(rc, 0)
        self.assertIn("sealed roll 1", out)
        self.assertNotIn("stress die:", out)
        self.assertNotIn("re-roll:", out)
        self.assertNotIn("botch dice:", out)
        rc, out = self.saga.run("rolls")
        self.assertIn("the courier's luck", out)
        self.assertIn("sealed", out)
        self.assertNotIn("stress die:", out)
        rc, out = self.saga.run("rolls", "--reveal")
        self.assertIn("stress die:", out)

    def test_season_defaults_to_cursor(self):
        conn = store.open_db(self.saga.dir / "ledger.db")
        store.append(conn, "Winter 1230-31", 21, "vis_gain", "aegir",
                      {"art": "Auram", "pawns": 1, "origin": "seed"})
        conn.close()
        rc, out = self.saga.run("cast", "--purpose", "the winter's read")
        self.assertEqual(rc, 0)
        self.assertIn("roll 1 logged (Winter 1230-31)", out)

    def test_no_season_and_no_cursor_errors(self):
        rc, _ = self.saga.run("cast", "--purpose", "nowhere")
        self.assertEqual(rc, 1)

    def test_guard_flags(self):
        rc, _ = self.saga.run("cast", "--season", "Spring 1230",
                              "--botch", "-1", "--purpose", "bad")
        self.assertEqual(rc, 1)
        rc, _ = self.saga.run("cast", "--season", "Spring 1230",
                              "--type", "simple", "--botch", "1",
                              "--purpose", "bad")
        self.assertEqual(rc, 1)
        with self.assertRaises(SystemExit):
            self.saga.run("cast", "--season", "Spring 1230")

    def test_purpose_carries_in_listing(self):
        self.saga.run("cast", "--season", "Spring 1230", "--actor", "rothar",
                      "--purpose", "the hearing's road, the first circuit")
        rc, out = self.saga.run("rolls", "--actor", "rothar")
        self.assertIn("the hearing's road, the first circuit", out)
        rc, out = self.saga.run("rolls", "--actor", "aegir")
        self.assertNotIn("the hearing's road", out)
