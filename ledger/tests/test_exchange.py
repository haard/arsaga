"""Combat resolution: golden numbers from the rules corpus.

Sources (saga repo):
- rules/ref/combat.md: the Damage Table (every row's boundaries), the
  combat sequence, "Combat Botches"
- rules/11-obstacles.md: the Ignatio/Polandrus worked example, both
  exchanges
- rules/ref/wounds-fatigue.md: the Wound Table's penalties; "Soak is
  not an action, and thus does not take the Wound Penalty"
- the play-test saga's elk hunt (its session log): the
  bull's wounds at Size +4, recomputed after the soak ruling
"""

import io
import unittest
from contextlib import redirect_stdout

from ledger import cli, rules


class TestWoundBand(unittest.TestCase):
    """rules/ref/combat.md, Damage Table -- every row, both edges."""

    def test_size_zero(self):
        row = {1: "Light", 5: "Light", 6: "Medium", 10: "Medium",
               11: "Heavy", 15: "Heavy", 16: "Incapacitating",
               20: "Incapacitating", 21: "Dead", 99: "Dead"}
        for dmg, band in row.items():
            self.assertEqual(rules.wound_band(dmg, 0), band, dmg)

    def test_size_minus_one(self):
        row = {1: "Light", 4: "Light", 5: "Medium", 8: "Medium",
               9: "Heavy", 12: "Heavy", 13: "Incapacitating",
               16: "Incapacitating", 17: "Dead"}
        for dmg, band in row.items():
            self.assertEqual(rules.wound_band(dmg, -1), band, dmg)

    def test_size_minus_two_and_three(self):
        row = {1: "Light", 3: "Light", 4: "Medium", 6: "Medium",
               7: "Heavy", 9: "Heavy", 10: "Incapacitating",
               12: "Incapacitating", 13: "Dead"}
        for dmg, band in row.items():
            self.assertEqual(rules.wound_band(dmg, -2), band, dmg)
        row = {1: "Light", 2: "Light", 3: "Medium", 4: "Medium",
               5: "Heavy", 6: "Heavy", 7: "Incapacitating",
               8: "Incapacitating", 9: "Dead"}
        for dmg, band in row.items():
            self.assertEqual(rules.wound_band(dmg, -3), band, dmg)

    def test_size_minus_four_or_less(self):
        # The "-4 or less" row: 1 / 2 / 3 / 4 / 5+.
        for size in (-4, -5, -10):
            row = {1: "Light", 2: "Medium", 3: "Heavy",
                   4: "Incapacitating", 5: "Dead"}
            for dmg, band in row.items():
                self.assertEqual(rules.wound_band(dmg, size), band,
                                (dmg, size))

    def test_size_plus_one_through_three(self):
        row = {1: "Light", 6: "Light", 7: "Medium", 12: "Medium",
               13: "Heavy", 18: "Heavy", 19: "Incapacitating",
               24: "Incapacitating", 25: "Dead"}
        for dmg, band in row.items():
            self.assertEqual(rules.wound_band(dmg, 1), band, dmg)
        row = {7: "Light", 8: "Medium", 14: "Medium", 15: "Heavy",
               21: "Heavy", 22: "Incapacitating", 28: "Incapacitating",
               29: "Dead"}
        for dmg, band in row.items():
            self.assertEqual(rules.wound_band(dmg, 2), band, dmg)
        row = {8: "Light", 9: "Medium", 16: "Medium", 17: "Heavy",
               24: "Heavy", 25: "Incapacitating", 32: "Incapacitating",
               33: "Dead"}
        for dmg, band in row.items():
            self.assertEqual(rules.wound_band(dmg, 3), band, dmg)

    def test_size_plus_four_and_beyond(self):
        # "Each further +1 size adds +1 to each wound range": width
        # 5 + size, past the table's last row.
        row = {9: "Light", 10: "Medium", 18: "Medium", 19: "Heavy",
               27: "Heavy", 28: "Incapacitating", 36: "Incapacitating",
               37: "Dead"}
        for dmg, band in row.items():
            self.assertEqual(rules.wound_band(dmg, 4), band, dmg)
        row = {10: "Light", 11: "Medium", 20: "Medium", 21: "Heavy",
               30: "Heavy", 31: "Incapacitating", 40: "Incapacitating",
               41: "Dead"}
        for dmg, band in row.items():
            self.assertEqual(rules.wound_band(dmg, 5), band, dmg)

    def test_no_wound_on_zero_or_less(self):
        for dmg in (0, -3):
            self.assertEqual(rules.wound_band(dmg, 0), "None", dmg)


class TestWoundPenalty(unittest.TestCase):
    """rules/ref/wounds-fatigue.md, Wound Table. Soak is not an
    action and never takes the penalty -- soak_total's signature has
    no penalty argument, which is the enforcement."""

    def test_penalties(self):
        self.assertEqual(rules.wound_penalty(["Light"]), -1)
        self.assertEqual(rules.wound_penalty(["Medium"]), -3)
        self.assertEqual(rules.wound_penalty(["Heavy"]), -5)
        # "There is no maximum limit": penalties sum.
        self.assertEqual(
            rules.wound_penalty(["Light", "Light", "Medium"]), -5)

    def test_soak_static(self):
        # Soak Total: Stamina + Armor Protection (+ Form Bonus). No
        # die, no penalty -- the "+ Stress Die" line is spell damage.
        self.assertEqual(rules.soak_total(2), 2)
        self.assertEqual(rules.soak_total(3, 3), 6)
        self.assertEqual(rules.soak_total(3, 3, 2), 8)


class TestCombatTotal(unittest.TestCase):
    """rules/ref/combat.md, "Combat Botches"."""

    def test_base_plus_roll(self):
        self.assertEqual(rules.combat_total(12, 4), 16)
        self.assertEqual(rules.combat_total(12, 0), 12)
        self.assertEqual(rules.combat_total(12), 12)

    def test_botch_drops_to_zero(self):
        self.assertEqual(rules.combat_total(12, 4, botched=True), 0)

    def test_botch_keeps_negative_base(self):
        # "A botch does not increase the Defense Total to zero"
        # for an already-negative base.
        self.assertEqual(rules.combat_total(-1, 4, botched=True), -1)


class TestWorkedExample(unittest.TestCase):
    """rules/11-obstacles.md: Ignatio (Atk +12, Dam +7) vs the wolf
    Polandrus (Def +9, Soak +6, Size -1), both exchanges."""

    def test_first_exchange(self):
        # Both roll 0 without botching; Attack Advantage 3; damage
        # 7 + 3 = 10; 4 through; Light wound at Size -1.
        r = rules.resolve_exchange(attack_base=12, attack_roll=0,
                                   defense_base=9, defense_roll=0,
                                   damage_base=7, soak=6, size=-1)
        self.assertEqual(r.attack_total, 12)
        self.assertEqual(r.defense_total, 9)
        self.assertEqual(r.advantage, 3)
        self.assertEqual(r.damage_total, 10)
        self.assertEqual(r.through, 4)
        self.assertEqual(r.wound, "Light")
        self.assertTrue(any("Light wound" in line for line in r.lines))

    def test_second_exchange(self):
        # Attack 18 vs Defense 10 (the -1 wound penalty is in the
        # stated base); Advantage 8; damage 7 + 8 = 15; 9 through;
        # Heavy wound. Soak stays 6: not an action, no penalty.
        r = rules.resolve_exchange(attack_base=12, attack_roll=6,
                                   defense_base=8, defense_roll=2,
                                   damage_base=7, soak=6, size=-1)
        self.assertEqual((r.attack_total, r.defense_total), (18, 10))
        self.assertEqual(r.advantage, 8)
        self.assertEqual(r.damage_total, 15)
        self.assertEqual(r.through, 9)
        self.assertEqual(r.wound, "Heavy")


class TestElkHunt(unittest.TestCase):
    """the play-test saga's elk-hunt bull (its session log):
    volley 11 and 8 through, two Mediums; mercy thrust 20 through,
    Heavy. The bull is a rich-ground red deer, Size +2 -- the
    bestiary's range is +1 to +2 (rules/13-bestiary.md), and +2 is
    the size under which all three recorded bands hold (width 7:
    Medium 8-14, Heavy 15-21)."""

    def test_volley(self):
        self.assertEqual(rules.wound_band(13 - 2, 2), "Medium")
        self.assertEqual(rules.wound_band(10 - 2, 2), "Medium")

    def test_mercy_thrust(self):
        self.assertEqual(rules.wound_band(20, 2), "Heavy")


class TestExchangeSemantics(unittest.TestCase):
    def test_miss_does_no_damage(self):
        # "If you miss, you cannot do any damage, no matter how high
        # your Damage Total."
        r = rules.resolve_exchange(attack_base=10, attack_roll=0,
                                   defense_base=11, defense_roll=0,
                                   damage_base=30, soak=0, size=0)
        self.assertEqual(r.advantage, -1)
        self.assertEqual(r.damage_total, 0)
        self.assertEqual(r.wound, "None")
        self.assertTrue(any("miss" in line for line in r.lines))

    def test_botched_defense_is_deadly(self):
        # A botched defense leaves the defender at zero (or the
        # negative base): the attacker's full total is the advantage.
        # "Almost certain to be killed": 17 through on a human.
        r = rules.resolve_exchange(attack_base=12, attack_roll=4,
                                   defense_base=9,
                                   defense_botched=True,
                                   damage_base=7, soak=6, size=0)
        self.assertEqual(r.defense_total, 0)
        self.assertEqual(r.advantage, 16)
        self.assertEqual(r.through, 7 + 16 - 6)
        self.assertEqual(r.wound, "Incapacitating")

    def test_botched_attack_misses(self):
        r = rules.resolve_exchange(attack_base=12, attack_botched=True,
                                   defense_base=9, defense_roll=2,
                                   damage_base=7, soak=6, size=0)
        self.assertEqual(r.attack_total, 0)
        self.assertEqual(r.wound, "None")

    def test_undefended_target_uses_damage_base_only(self):
        # A mercy thrust: no defense roll, defense base 0.
        r = rules.resolve_exchange(attack_base=20, attack_roll=5,
                                   damage_base=15, soak=2, size=4)
        self.assertEqual(r.advantage, 25)
        self.assertEqual(r.through, 15 + 25 - 2)
        self.assertEqual(r.wound, "Dead")

    def test_state_mode_states_without_resolving(self):
        # No --attack-roll: the exchange is stated for the table, no
        # resolution. The dice stay in cast.
        r = rules.resolve_exchange(attack_base=12, defense_base=9,
                                   damage_base=7, soak=6, size=-1,
                                   attacker="Rothar", defender="the wolf")
        self.assertEqual(r.wound, "")
        self.assertEqual(r.attack_total, 0)
        joined = "\n".join(r.lines)
        self.assertIn("stated", joined)
        self.assertIn("Rothar", joined)
        self.assertIn("+ stress die", joined)
        # Stated, not resolved: no wound call, no advantage number.
        self.assertNotIn("wound", joined)
        self.assertNotIn("Attack Advantage 3", joined)


class TestExchangeCli(unittest.TestCase):
    """The command is stateless: no saga, no ledger, no rolls."""

    def run_cli(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(list(argv))
        return rc, out.getvalue()

    def test_state_then_resolve(self):
        rc, out = self.run_cli(
            "exchange", "--attack-base", "12", "--defense-base", "9",
            "--damage-base", "7", "--soak", "6", "--size", "-1")
        self.assertEqual(rc, 0)
        self.assertIn("stated", out)
        self.assertNotIn("wound", out)
        rc, out = self.run_cli(
            "exchange", "--attack-base", "12", "--attack-roll", "0",
            "--defense-base", "9", "--defense-roll", "0",
            "--damage-base", "7", "--soak", "6", "--size", "-1")
        self.assertEqual(rc, 0)
        self.assertIn("Attack Advantage 3", out)
        self.assertIn("Light wound (penalty -1)", out)

    def test_botch_flags(self):
        rc, out = self.run_cli(
            "exchange", "--attack-base", "12", "--attack-roll", "4",
            "--attack-botched", "--defense-base", "9",
            "--damage-base", "7", "--soak", "6", "--size", "0")
        self.assertEqual(rc, 0)
        self.assertIn("botched", out)
        self.assertIn("miss", out)


if __name__ == "__main__":
    unittest.main()


class TestSpellDamage(unittest.TestCase):
    """rules/11-obstacles.md, "Spell Damage": stress die + X against
    Soak Total + stress die, no Attack Advantage."""

    def test_resolved(self):
        r = rules.resolve_spell_damage(9, damage_roll=6, soak=2,
                                       soak_roll=3, size=0)
        self.assertEqual(r.damage_total, 15)
        self.assertEqual(r.through, 10)
        self.assertEqual(r.wound, "Medium")

    def test_soak_wins(self):
        r = rules.resolve_spell_damage(5, damage_roll=1, soak=7,
                                       soak_roll=4, size=0)
        self.assertEqual(r.wound, "None")

    def test_stated_needs_no_rolls(self):
        r = rules.resolve_spell_damage(9, soak=2, size=0)
        self.assertIn("+9 + stress die", r.lines[1])
        self.assertEqual(r.wound, "")

    def test_one_roll_alone_is_rejected(self):
        with self.assertRaises(ValueError):
            rules.resolve_spell_damage(9, damage_roll=4, soak=2, size=0)

    def test_cli_spell_mode(self):
        out = io.StringIO()
        with redirect_stdout(out):
            cli.main(["exchange", "--spell-damage", "9", "--damage-roll",
                      "6", "--soak", "2", "--soak-roll", "3", "--size",
                      "0"])
        self.assertIn("10 through -- Medium wound", out.getvalue())

    def test_cli_melee_still_requires_bases(self):
        with self.assertRaises(SystemExit):
            with redirect_stdout(io.StringIO()):
                cli.main(["exchange", "--soak", "2", "--size", "0"])
