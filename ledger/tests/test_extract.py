"""Extraction tests: the notation variants the real sheets carry."""

import unittest

from ledger import extract


SHEET = """\
# Test Character of Somewhere

## History (build)

| Art | Score | XP spent | Note |
|---|---|---|---|
| Creo | 10 | 55 | |
| Auram | 12 | 44 | Affinity |

## Characteristics

| Characteristic | Score | Cost |
|---|---|---|
| Intelligence | +3 | 6 |

## Live state

| Art | Score | Note |
|---|---|---|
| Auram | 15 (0/16 toward 16) | XP x1.5 Affinity |
| Creo | 10 | |
| Vim | 3 (2/4 toward 4) | |
| Imaginem | 0 | Deficient |

| Ability | Score |
|---|---|
| Old Norse (Storsjö grain) | 5 (native) |
| Magic Theory | 6 (17/35 toward 7; Puissant +2 in totals) |
| Survival | 3 (expeditions; 11/20 toward 4) |
| German | 3 — the drip's cap, prose commentary |
| Ride | 0 (3/5 toward 1) |
| Broken | 4 (9/30 toward 6) |

| Ride | 4 (7/25 toward 5) | battle |
"""


class TestExtract(unittest.TestCase):
    def setUp(self):
        self.result = extract.extract_sheet(SHEET, "test")

    def test_actor_and_name(self):
        self.assertEqual(self.result.actor, "test")
        self.assertEqual(self.result.name, "Test Character of Somewhere")

    def test_history_tables_skipped(self):
        # "XP spent" and "Cost" headers mark history: never parsed.
        # The history table carries Auram 12; the live table Auram 15.
        arts = {row.name: row for row in self.result.arts}
        self.assertEqual(arts["Auram"].score, 15)
        skipped = " ".join(self.result.skipped_tables)
        self.assertIn("history table skipped", skipped)

    def test_live_arts_parsed(self):
        arts = {row.name: row for row in self.result.arts}
        self.assertEqual(arts["Auram"].score, 15)
        self.assertEqual(arts["Auram"].xp_within, 0)
        self.assertEqual(arts["Creo"].score, 10)
        self.assertEqual(arts["Vim"].score, 3)
        self.assertEqual(arts["Vim"].xp_within, 2)
        self.assertEqual(arts["Imaginem"].score, 0)

    def test_ability_notation_variants(self):
        abilities = {row.name: row for row in self.result.abilities}
        # "5 (native)": no progress, xp 0.
        self.assertEqual(abilities["Old Norse (Storsjö grain)"].score, 5)
        self.assertEqual(abilities["Old Norse (Storsjö grain)"].xp_within, 0)
        # "6 (17/35 toward 7; commentary)": within captured.
        self.assertEqual(abilities["Magic Theory"].score, 6)
        self.assertEqual(abilities["Magic Theory"].xp_within, 17)
        # "3 (expeditions; 11/20 toward 4)": specialty before progress.
        self.assertEqual(abilities["Survival"].score, 3)
        self.assertEqual(abilities["Survival"].xp_within, 11)
        # "3 — commentary": dash commentary, no progress.
        self.assertEqual(abilities["German"].score, 3)
        self.assertEqual(abilities["German"].xp_within, 0)
        # "0 (3/5 toward 1)": score zero with progress.
        self.assertEqual(abilities["Ride"].score, 0)
        self.assertEqual(abilities["Ride"].xp_within, 3)

    def test_shortform_violations_flagged_and_excluded(self):
        # "Broken | 4 (9/30 toward 6)": an ability at 4 needs 25, not 30.
        abilities = {row.name: row for row in self.result.abilities}
        self.assertTrue(abilities["Broken"].flags)
        payload = self.result.payload()
        self.assertNotIn("Broken", payload["abilities"])
        # The trailing bare table (| Ride | 4 (7/25 toward 5) | battle |)
        # has no Ability/Art header: never parsed, so the ability
        # table's Ride 0 (3/5 toward 1) stands unoverwritten.
        self.assertEqual(payload["abilities"]["Ride"], {"score": 0, "xp": 3})

    def test_payload_is_snapshot_shaped(self):
        payload = self.result.payload()
        self.assertEqual(payload["abilities"]["Survival"],
                         {"score": 3, "xp": 11})
        self.assertEqual(payload["arts"]["Vim"], {"score": 3, "xp": 2})
        self.assertEqual(payload["name"], "Test Character of Somewhere")


class TestArtsGrid(unittest.TestCase):
    def test_transposed_grid(self):
        sheet = """\
# Test Magus of Somewhere

| Pe | Re | Co | Mu | Cr | An | He | In | Vi | Te | Ig | Me | Au | Aq | Im |
|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|
| 9 | 9 | 7 | 6 (Affinity x1.5) | 5 | 4 | 4 | 3 | 3 (2/4 toward 4) | 1 | 1 | 1 | 0 | 0 | 0 |
"""
        result = extract.extract_sheet(sheet, "marcus")
        arts = {row.name: row for row in result.arts}
        self.assertEqual(arts["Perdo"].score, 9)
        self.assertEqual(arts["Muto"].score, 6)
        self.assertEqual(arts["Vim"].score, 3)
        self.assertEqual(arts["Vim"].xp_within, 2)
        self.assertEqual(arts["Auram"].score, 0)

    def test_grid_with_puissant_note(self):
        sheet = """\
| Pe | Re | Co | Mu | Cr | An | He | In | Vi | Te | Ig | Me | Au | Aq | Im |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 9 (+3 Puissant in totals) | 9 | 7 | 6 | 5 | 4 | 4 | 3 | 3 | 1 | 1 | 1 | 0 | 0 | 0 |
"""
        result = extract.extract_sheet(sheet, "marcus")
        arts = {row.name: row for row in result.arts}
        self.assertEqual(arts["Perdo"].score, 9)
        self.assertFalse(arts["Perdo"].flags)


    def test_markdown_bold_in_score_cell(self):
        # A sheet: "| Bargain | **2** (1/15 toward 3) | ..."
        score, xp, flags, _note = extract.parse_score_cell("**2** (1/15 toward 3)", "ability")
        self.assertEqual((score, xp, flags), (2, 1, []))


class TestSplitNames(unittest.TestCase):
    def test_comma_cell(self):
        row = extract.Row(name="Animal, Herbam, Terram, Imaginem", score=0)
        entries = {}
        for name in extract.split_names(row.name):
            entries[name] = {"score": row.score, "xp": row.xp_within}
        self.assertEqual(sorted(entries),
                         ["Animal", "Herbam", "Imaginem", "Terram"])

    def test_comma_inside_parens_is_one_name(self):
        # Another sheet: "Area Lore (the east flight — the Åland stair,
        # the forest country)" is ONE ability, not two.
        names = extract.split_names(
            "Area Lore (the east flight — the Åland stair, the forest country)")
        self.assertEqual(names,
                         ["Area Lore (the east flight — the Åland stair,"
                          " the forest country)"])

    def test_mixed_commas(self):
        names = extract.split_names("Hunt (tracking), Bows, Swim (cold water)")
        self.assertEqual(names, ["Hunt (tracking)", "Bows", "Swim (cold water)"])


class TestScoreCell(unittest.TestCase):
    def test_art_toward_check(self):
        # Art at 15: next raise costs 16; a "needed" of 15 is a flag.
        score, xp, flags, _note = extract.parse_score_cell("15 (0/15 toward 16)", "art")
        self.assertEqual(score, 15)
        self.assertTrue(any("shortform" in f for f in flags))

    def test_toward_mismatch_flagged(self):
        score, xp, flags, _note = extract.parse_score_cell("4 (9/25 toward 6)", "ability")
        self.assertEqual(score, 4)
        self.assertTrue(any("toward" in f for f in flags))

    def test_within_not_below_needed_flagged(self):
        score, xp, flags, _note = extract.parse_score_cell("4 (25/25 toward 5)", "ability")
        self.assertTrue(any("not below" in f for f in flags))


if __name__ == "__main__":
    unittest.main()
