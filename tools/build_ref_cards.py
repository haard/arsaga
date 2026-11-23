#!/usr/bin/env python3
"""Regenerate the quick-reference cards in rules/ref/ from the chapters.

Usage:  python3 tools/build_ref_cards.py [--check]

Each card is a verbatim excerpt of named sections of one chapter,
re-leveled so each excerpted section opens at `##`, under a header
naming its source. Sections can be omitted by heading (an omitted
sidebar -- a blockquoted heading -- drops its whole quoted block).
One card is a generated index rather than an excerpt: the Arts grid,
whose every Technique x Form cell links to that pair's guidelines in
09-spells.md; it adds links, never rules text. Run it after every `tools/sync_rules.py
install`; with --check it only reports cards that would change.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules"
REF = RULES / "ref"

HEAD_RE = re.compile(r"^((?:>\s*)*)(#{1,6})\s+(.*?)\s*$")

# card -> (title, chapter, [sections], [omitted headings or prefixes],
#          note on what is left out, extra appended verbatim)
CARDS = {
    "advancement.md": ("Experience & Advancement", "10-long-term-events.md",
                       ["Experience and Advancement", "Using Experience Points",
                        "Advancement"], [], "", None),
    "aging.md": ("Aging, Decrepitude & Warping", "10-long-term-events.md",
                 ["Aging", "Warping"], [], "", None),
    "character-basics.md": ("Character Basics", "03-characters.md",
                            ["Character Basics"], [], "", None),
    "character-creation.md": ("Character Creation (Detailed Procedure)",
                              "03-characters.md",
                              ["Detailed Character Creation"],
                              ["Example:"],
                              "the worked example (Darius of Flambeau) is"
                              " omitted here", None),
    "combat.md": ("Combat", "11-obstacles.md", ["Combat"], [], "", None),
    "covenant-creation.md": ("Covenant Creation", "06-covenants.md",
                             ["Customized Covenant Creation"], [], "", None),
    "covenant-seasons.md": ("Covenant Seasons", "06-covenants.md",
                            ["Covenant Seasons"], [], "", None),
    "die-rolls.md": ("Die Rolls", "01-introduction.md",
                     ["Die Rolls", "> Rounding"],
                     [], "", None),
    "spellcasting.md": ("Spellcasting", "07-hermetic-magic.md",
                        ["Casting Spells", "Penetration", "Magic Resistance"],
                        [], "", "arts-list"),
    "spell-design.md": ("Spell Design", "09-spells.md",
                        ["Levels", "Magnitudes", "Spell Design",
                         "Targets and Sizes"],
                        ["Magical Senses", "Magical Wards", "Magical Craft",
                         "Summoning Spirits"],
                        "the extended guidelines on Magical Senses, Wards,"
                        " Craft, and Summoning Spirits are omitted here",
                        None),
    "wounds-fatigue.md": ("Wounds, Fatigue & Encumbrance", "11-obstacles.md",
                          ["Encumbrance", "Fatigue", "Wounds"], [],
                          '"Other Perils" is omitted here', None),
    "travel.md": ("Travel", "11-obstacles.md", ["Travel"], [], "", None),
    "virtues-and-flaws-list.md": ("Virtues & Flaws: Master List",
                                  "04-virtues-and-flaws.md",
                                  ["List of Virtues", "List of Flaws"], [],
                                  "each name links to its full text", None),
    "arts-grid.md": ("Hermetic Arts: Guidelines Grid", "09-spells.md",
                     [], [], "", "arts-grid"),
}

TECHNIQUES = ["Creo", "Intellego", "Muto", "Perdo", "Rego"]
FORMS = ["Animal", "Aquam", "Auram", "Corpus", "Herbam", "Ignem",
         "Imaginem", "Mentem", "Terram", "Vim"]

ARTS_LIST = """## The Fifteen Arts

(Summary list, from "The Hermetic Arts" in rules/07-hermetic-magic.md.)

- Creo (Cr) — "I create"
- Intellego (In) — "I perceive"
- Muto (Mu) — "I transform"
- Perdo (Pe) — "I destroy"
- Rego (Re) — "I control"
- Animal (An) — "animal"
- Aquam (Aq) — "water"
- Auram (Au) — "air"
- Corpus (Co) — "body"
- Herbam (He) — "plant"
- Ignem (Ig) — "fire"
- Imaginem (Im) — "image"
- Mentem (Me) — "mind"
- Terram (Te) — "earth"
- Vim (Vi) — "power"
"""


def heading(line: str):
    m = HEAD_RE.match(line)
    if not m:
        return None
    quoted = bool(m.group(1))
    return len(m.group(2)), m.group(3), quoted


def chapter_lines(name: str) -> list[str]:
    lines = (RULES / name).read_text(encoding="utf-8").split("\n")
    return lines[2:]   # drop the two-line attribution header


def section(lines: list[str], title: str) -> list[str]:
    """The section opened by the first unquoted heading `title`; a
    title starting "> " names a sidebar (its whole quoted block)."""
    if title.startswith("> "):
        for i, line in enumerate(lines):
            h = heading(line)
            if h and h[2] and h[1] == title[2:]:
                j = i + 1
                while j < len(lines) and lines[j].startswith(">"):
                    j += 1
                return lines[i:j]
        raise SystemExit("sidebar %r not found" % title)
    for i, line in enumerate(lines):
        h = heading(line)
        if h and not h[2] and h[1] == title:
            level = h[0]
            j = i + 1
            while j < len(lines):
                h2 = heading(lines[j])
                if h2 and not h2[2] and h2[0] <= level:
                    break
                j += 1
            return lines[i:j]
    raise SystemExit("section %r not found" % title)


def omit(lines: list[str], omitted: list[str]) -> list[str]:
    out, i = [], 0
    while i < len(lines):
        h = heading(lines[i])
        if h and any(h[1].startswith(o) for o in omitted):
            level, quoted = h[0], h[2]
            i += 1
            while i < len(lines):
                if quoted and not lines[i].startswith(">"):
                    break
                h2 = heading(lines[i])
                if h2 and h2[0] <= level and h2[2] == quoted:
                    break
                i += 1
            continue
        out.append(lines[i])
        i += 1
    return out


def relevel(lines: list[str]) -> list[str]:
    first = heading(lines[0])
    shift = first[0] - 2
    out = []
    for line in lines:
        h = heading(line)
        if h and shift:
            m = HEAD_RE.match(line)
            new = max(1, len(m.group(2)) - shift)
            line = "%s%s %s" % (m.group(1), "#" * new, m.group(3))
        out.append(line)
    return out


def anchor(title: str) -> str:
    """GitHub's heading slug (the corpus's links are written for it)."""
    text = re.sub(r"[*_`]", "", title).strip().lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def arts_grid(chapter: str) -> str:
    """A Technique x Form table, each cell linking to the guidelines
    heading of that pair; fails loudly if a heading is missing or
    repeated (a repeat would shift GitHub's anchor)."""
    titles = [h[1] for h in map(heading, chapter_lines(chapter))
              if h and not h[2]]
    def link(text, title):
        if titles.count(title) != 1:
            raise SystemExit("arts grid: heading %r found %d times"
                             % (title, titles.count(title)))
        return "[%s](../%s#%s)" % (text, chapter, anchor(title))
    rows = ["| Form | " + " | ".join(TECHNIQUES) + " |",
            "| --- |" + " --- |" * len(TECHNIQUES)]
    for form in FORMS:
        cells = [link(t[:2] + form[:2], "%s %s Guidelines" % (t, form))
                 for t in TECHNIQUES]
        rows.append("| %s | %s |" % (link(form, "%s Spells" % form),
                                     " | ".join(cells)))
    return ("A navigation index into rules/%s: each Form links to its"
            " chapter section (the Form's description and base levels),"
            " each cell to that Technique and Form's guidelines. The"
            " level ladder that applies to every guideline is \"Level"
            " Guidelines\" (%s).\n\n" % (chapter, link("there", "Level Guidelines"))
            + "\n".join(rows) + "\n")


LINK_RE = re.compile(r"\]\((#[^)\s]+|(?!https?:|\.\./)[^)\s#]+\.md(?:#[^)\s]*)?)\)")


def relink(lines: list[str], chapter: str) -> list[str]:
    """Links written relative to rules/ resolve from rules/ref/."""
    def repl(m):
        target = m.group(1)
        if target.startswith("#"):
            return "](../%s%s)" % (chapter, target)
        return "](../%s)" % target
    return [LINK_RE.sub(repl, line) for line in lines]


def build(card: str) -> str:
    title, chapter, sections, omitted, note, extra = CARDS[card]
    lines = chapter_lines(chapter)
    quoted = ", ".join('"%s"' % s.lstrip("> ") for s in sections)
    src = "rules/%s (%s%s)" % (chapter, quoted, "; " + note if note else "")
    if extra == "arts-grid":
        src = "the guidelines headings of rules/%s" % chapter
    how = "Excerpted for quick reference" if sections else \
        "Generated as a quick-reference index"
    out = [
        "Ars Magica text, (c) Trident, Inc. d/b/a Atlas Games, used under"
        " CC BY-SA 4.0.",
        "%s from %s, by tools/build_ref_cards.py. The chapter files are"
        " the source of truth; read them for full context and nuance."
        % (how, src),
        "",
        "# " + title,
        "",
    ]
    for s in sections:
        body = relink(relevel(omit(section(lines, s), omitted)), chapter)
        while body and not body[-1].strip():
            body.pop()
        out.extend(body)
        out.append("")
    if extra == "arts-grid":
        out.append(arts_grid(chapter))
    elif extra == "arts-list":
        out.append(ARTS_LIST)
    return "\n".join(out).rstrip("\n") + "\n"


def main() -> int:
    check = "--check" in sys.argv
    changed = 0
    for card in CARDS:
        text = build(card)
        path = REF / card
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        if old != text:
            changed += 1
            print("%s %s" % ("would change" if check else "wrote", card))
            if not check:
                path.write_text(text, encoding="utf-8")
    if not changed:
        print("cards up to date")
    return 1 if (check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
