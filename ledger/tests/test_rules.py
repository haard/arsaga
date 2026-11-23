"""Golden numbers from the rules corpus.

Sources (saga repo, rules/):
- 10-long-term-events.md, "Advancement Tables": cumulative "To Buy"
  costs, read from the chapter itself (scores 1-20)
- 10-long-term-events.md, "Warping Points and Score": 5/15/30/50/75
- AGENTS.md advancement shortform: (score + 1) x 5 for abilities,
  (Art + 1) for arts, five times the new score for warping
"""

import unittest
from pathlib import Path

from ledger import rules


RULES = Path(__file__).resolve().parents[2] / "rules"


def advancement_table() -> dict[int, tuple[int, int]]:
    """score -> (Art to buy, Ability to buy), from the core's own
    "Advancement Tables" sidebar."""
    text = (RULES / "10-long-term-events.md").read_text(encoding="utf-8")
    block = text[text.index("> ### Advancement Tables"):]
    rows = {}
    for line in block.split("\n")[1:]:
        if not line.startswith(">"):
            break
        cells = [c.strip() for c in line.lstrip("> ").strip("|").split("|")]
        if cells and cells[0].isdigit():
            rows[int(cells[0])] = (int(cells[1]), int(cells[3]))
    return rows


class TestCosts(unittest.TestCase):
    def setUp(self):
        self.table = advancement_table()

    def test_table_read(self):
        self.assertEqual(sorted(self.table), list(range(1, 21)))

    def test_ability_costs_match_core_table(self):
        for score, (_, ability) in self.table.items():
            self.assertEqual(rules.ability_cost_to(score), ability, score)

    def test_art_costs_match_core_table(self):
        for score, (art, _) in self.table.items():
            self.assertEqual(rules.art_cost_to(score), art, score)

    # Warping table: score 1 -> 5 points, 2 -> 15, 3 -> 30, 4 -> 50, 5 -> 75.
    def test_warping_costs_match_table(self):
        for score, points in ((1, 5), (2, 15), (3, 30), (4, 50), (5, 75)):
            self.assertEqual(rules.warping_cost_to(score), points, score)

    def test_shortform_increments(self):
        # "An Ability raises at (current score + 1) x 5 XP" (shortform).
        for score in range(0, 10):
            self.assertEqual(
                rules.increment_to(score, rules.ability_cost_to),
                (score + 1) * 5)
        # "An Art raises at (Art + 1) XP" (shortform).
        for score in range(0, 10):
            self.assertEqual(
                rules.increment_to(score, rules.art_cost_to), score + 1)
        # "Warping at five times the new score" (shortform).
        self.assertEqual(rules.increment_to(2, rules.warping_cost_to), 15)
        self.assertEqual(rules.increment_to(3, rules.warping_cost_to), 20)


class TestScoreFromPool(unittest.TestCase):
    def test_derives_score_from_pool(self):
        cases = {
            0: 0, 4: 0, 5: 1, 14: 1, 15: 2, 29: 2, 30: 3, 104: 5, 105: 6,
        }
        for pool, score in cases.items():
            self.assertEqual(
                rules.score_from_pool(pool, rules.ability_cost_to), score, pool)

    def test_progress_notation(self):
        # House notation: "4 (7/25 toward 5)".
        prog = rules.progress_from_pool(
            rules.ability_cost_to(4) + 7, rules.ability_cost_to)
        self.assertEqual(prog.score, 4)
        self.assertEqual(prog.within, 7)
        self.assertEqual(prog.needed, 25)
        self.assertEqual(str(prog), "4 (7/25 toward 5)")

    def test_art_progress(self):
        # mirror.org: "Vim | 3 (2/4 toward 4)".
        prog = rules.progress_from_pool(
            rules.art_cost_to(3) + 2, rules.art_cost_to)
        self.assertEqual(str(prog), "3 (2/4 toward 4)")

    def test_negative_pool_rejected(self):
        with self.assertRaises(ValueError):
            rules.progress_from_pool(-1, rules.ability_cost_to)


class TestDice(unittest.TestCase):
    """rules/ref/die-rolls.md, "Die Rolls"."""

    def test_simple_die_zero_counts_as_ten(self):
        import random
        rng = random.Random()
        rng.getrandbits = lambda bits: 0  # randrange(10) == 0
        self.assertEqual(rules.roll_simple(rng), 10)

    def test_stress_plain_value(self):
        import random
        rng = random.Random()
        rng.getrandbits = lambda bits: 2  # randrange(10) == 2
        result = rules.roll_stress(rng)
        self.assertFalse(result.botched)
        self.assertEqual(result.value, 2)
        self.assertEqual(result.lines, ["stress die: 2", "result 2"])

    def test_stress_double_then_five(self):
        # The rules example: two 1s then a 5 -> 5 x 4 = 20 from the die.
        import random
        rng = random.Random()
        values = iter([1, 1, 5])
        rng.getrandbits = lambda bits: next(values)
        result = rules.roll_stress(rng)
        self.assertEqual(result.value, 20)
        self.assertEqual(result.lines, [
            "stress die: 1", "re-roll: 1", "re-roll: 5", "result 20"])

    def test_stress_reroll_zero_counts_as_ten(self):
        import random
        rng = random.Random()
        values = iter([1, 0])
        rng.getrandbits = lambda bits: next(values)
        result = rules.roll_stress(rng)
        self.assertEqual(result.value, 20)
        self.assertEqual(result.lines[-1], "result 20")

    def test_stress_zero_without_botch_dice(self):
        import random
        rng = random.Random()
        rng.getrandbits = lambda bits: 0
        result = rules.roll_stress(rng, botch_dice=0)
        self.assertFalse(result.botched)
        self.assertEqual(result.value, 0)
        self.assertEqual(result.lines, ["stress die: 0", "result 0"])

    def test_stress_zero_clean_botch_dice(self):
        import random
        rng = random.Random()
        values = iter([0, 4, 4, 7])
        rng.getrandbits = lambda bits: next(values)
        result = rules.roll_stress(rng, botch_dice=3)
        self.assertFalse(result.botched)
        self.assertEqual(result.value, 0)
        self.assertEqual(result.lines, [
            "stress die: 0", "botch dice: 4, 4, 7", "result 0"])

    def test_stress_botch_counts_zeros(self):
        import random
        rng = random.Random()
        values = iter([0, 4, 0, 0])
        rng.getrandbits = lambda bits: next(values)
        result = rules.roll_stress(rng, botch_dice=3)
        self.assertTrue(result.botched)
        self.assertEqual(result.botch_count, 2)
        self.assertEqual(result.value, 0)
        self.assertEqual(result.lines[-1], "botched: 2")

    def test_zero_first_roll_only_botches(self):
        import random
        rng = random.Random()
        values = iter([2, 0, 0])
        rng.getrandbits = lambda bits: next(values)
        result = rules.roll_stress(rng, botch_dice=2)
        self.assertFalse(result.botched)
        self.assertEqual(result.value, 2)


class TestDiceDistribution(unittest.TestCase):
    """Smoke test: simple die covers 1..10 with plausible frequency."""

    def test_simple_die_distribution(self):
        import random
        rng = random.Random(1234)
        counts = {}
        for _ in range(10000):
            value = rules.roll_simple(rng)
            counts[value] = counts.get(value, 0) + 1
        self.assertEqual(sorted(counts), list(range(1, 11)))
        for value, count in counts.items():
            self.assertGreater(count, 800, value)


if __name__ == "__main__":
    unittest.main()
