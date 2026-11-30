"""Render and audit tests: blocks, byte preservation, agreement."""

import tempfile
import unittest
from pathlib import Path

from ledger import audit, store, model, render
from ledger.tests.test_store_model import SNAPSHOT

FILE = """\
Intro prose that must survive untouched.

#+BEGIN: ledger abilities rothar
| ability | old |
#+END:

Trailing prose.
"""

SNAPSHOT_ROTHAR = dict(SNAPSHOT, name="Rothar of the Vale")
SNAPSHOT_AGNI = dict(SNAPSHOT, name="Aegir")


class TestRenderBlocks(unittest.TestCase):
    def test_find_blocks(self):
        blocks = render.find_blocks(FILE)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0]["kind"], "abilities")
        self.assertEqual(blocks[0]["actor"], "rothar")

    def test_apply_preserves_outside_bytes(self):
        state = model.ActorState(actor="rothar")
        state.abilities["Ride"] = 57
        new = render.apply_blocks(
            FILE, {("abilities", "rothar"): render.render_section(state, "abilities")})
        # Everything outside the block is byte-identical.
        self.assertTrue(new.startswith("Intro prose that must survive untouched.\n\n"))
        self.assertTrue(new.endswith("\n\nTrailing prose.\n"))
        self.assertIn("| Ride | 4 (7/25 toward 5) |  |", new)
        self.assertNotIn("| ability | old |", new)

    def test_apply_pads_content_with_blank_lines(self):
        # A markdown renderer ends a table only at a blank line; the
        # markers must not join the rendered table.
        state = model.ActorState(actor="rothar")
        state.abilities["Ride"] = 57
        new = render.apply_blocks(
            FILE, {("abilities", "rothar"): render.render_section(state, "abilities")})
        self.assertIn("#+BEGIN: ledger abilities rothar\n\n|", new)
        self.assertIn("|\n\n#+END:\n", new)
        # Re-rendering is idempotent.
        again = render.apply_blocks(
            new, {("abilities", "rothar"): render.render_section(state, "abilities")})
        self.assertEqual(again, new)

    def test_apply_skips_unrendered_blocks(self):
        new = render.apply_blocks(FILE, {})
        self.assertEqual(new, FILE)

    def test_unterminated_block_raises(self):
        bad = "#+BEGIN: ledger abilities rothar\n| row |\n"
        with self.assertRaises(ValueError):
            render.find_blocks(bad)

    def test_actorless_block(self):
        text = "#+BEGIN: ledger warping\nold\n#+END:\n"
        blocks = render.find_blocks(text)
        self.assertEqual(blocks[0]["actor"], None)
        state = model.ActorState(actor="rothar")
        state.warping = 12
        new = render.apply_blocks(
            text, {("warping", ""): render.render_section(state, "warping")})
        self.assertIn("Warping: 1 (7/10 toward 2)", new)

    def test_note_column_from_note_events(self):
        state = model.ActorState(actor="rothar")
        state.abilities["Ride"] = 57
        state.notes["abilities:Ride"] = "battle — the charge"
        out = render.render_section(state, "abilities")
        self.assertIn("| Ride | 4 (7/25 toward 5) | battle — the charge |", out)

    def test_render_sections_shapes(self):
        state = model.ActorState(actor="rothar")
        state.arts["Auram"] = 120
        state.vis["Auram"] = 3
        state.purse["pounds"] = 10
        state.confidence = 3
        state.warping = 5
        state.reputations["Redcap (the marches)"] = {"score": 1, "points": 2}
        self.assertIn("| Auram | 15 (0/16 toward 16) |  |",
                      render.render_section(state, "arts"))
        self.assertIn("| Auram | 3 |", render.render_section(state, "vis"))
        self.assertIn("| pounds | 10 |", render.render_section(state, "purse"))
        self.assertEqual(render.render_section(state, "confidence"),
                         "Confidence: 3 points")
        self.assertEqual(render.render_section(state, "warping"),
                         "Warping: 1 (0/10 toward 2)")
        self.assertIn("Redcap", render.render_section(state, "reputations"))


class TestAudit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "a.db"
        conn = store.open_db(self.db)
        store.append(conn, "Spring 1230", None, "build_snapshot",
                      "rothar", SNAPSHOT_ROTHAR)
        self.conn = conn

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def _events(self):
        self.conn.close()
        self.conn = store.open_db(self.db)
        return store.read_events(self.conn)

    def test_clean_audit(self):
        state = model.fold(self._events())["rothar"]
        path = Path(self.tmp.name) / "mirror.org"
        path.write_text(
            "prose\n\n#+BEGIN: ledger abilities rothar\n%s\n#+END:\n"
            % render.render_section(state, "abilities"), encoding="utf-8")
        report = audit.run_audit(self._events(), {"rothar": "Rothar"}, [path])
        self.assertTrue(report.clean, report.problems)
        self.assertEqual(report.blocks_ok, 1)

    def test_stale_block_flagged(self):
        path = Path(self.tmp.name) / "mirror.org"
        path.write_text(
            "#+BEGIN: ledger abilities rothar\n| Ride | 3 (0/20 toward 4) | |\n#+END:\n",
            encoding="utf-8")
        report = audit.run_audit(self._events(), {"rothar": "Rothar"}, [path])
        self.assertFalse(report.clean)
        self.assertIn("stale", " ".join(report.problems))

    def test_missing_snapshot_flagged(self):
        path = Path(self.tmp.name) / "mirror.org"
        path.write_text("no blocks here\n", encoding="utf-8")
        report = audit.run_audit(self._events(),
                                 {"rothar": "Rothar", "aegir": "Aegir"}, [path])
        self.assertFalse(report.clean)
        self.assertIn("aegir", " ".join(report.problems))

    def test_negative_pool_is_fold_error(self):
        store.append(self.conn, "Spring 1230", None, "vis_spend", "rothar",
                      {"art": "Auram", "pawns": 99, "purpose": "too much"})
        report = audit.run_audit(self._events(), {"rothar": "Rothar"}, [])
        self.assertFalse(report.clean)
        self.assertIn("fold error", " ".join(report.problems))

    def test_unknown_block_kind_flagged(self):
        path = Path(self.tmp.name) / "mirror.org"
        path.write_text(
            "#+BEGIN: ledger nonsense rothar\nx\n#+END:\n", encoding="utf-8")
        report = audit.run_audit(self._events(), {"rothar": "Rothar"}, [path])
        self.assertFalse(report.clean)
        self.assertIn("not a section", " ".join(report.problems))


if __name__ == "__main__":
    unittest.main()
