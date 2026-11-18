"""One-time extraction of mechanical state from prose character sheets.

Dry-run by design: ``extract`` reads a sheet and prints a build-snapshot
payload plus a report. It never writes -- not to the ledger, not to the
sheet. At cutover the payloads feed ``ledger snapshot`` and the report's
manual remainder is entered through the CLI by hand.

What it parses (the live tables the sheets actually carry):

- ``| Ability | Score | [Specialty|Provenance] |`` tables
- ``| Art | Score | [Note] |`` tables
- the transposed arts grid (a header row of art abbreviations with one
  data row)

What it refuses to parse (reported as manual remainder instead):

- history/build tables (their headers carry ``XP spent`` or ``Cost``)
- prose ability lists and prose ledgers (vis, purse, confidence,
  warping, reputation) -- misparsing is worse than manual entry

Every parsed row is checked against the advancement shortform (AGENTS.md:
an Ability raises at (score + 1) x 5 XP, an Art at (Art + 1) XP). A row
whose ``X/Y toward Z`` notation disagrees with that arithmetic is flagged
and excluded from the payload: extraction never enters data it is not
sure of. The flags are the audit.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import rules

ART_ABBREVS = {
    "Cr": "Creo", "In": "Intellego", "Mu": "Muto", "Pe": "Perdo",
    "Re": "Rego", "An": "Animal", "Aq": "Aquam", "Au": "Auram",
    "Co": "Corpus", "He": "Herbam", "Ig": "Ignem", "Im": "Imaginem",
    "Me": "Mentem", "Te": "Terram", "Vi": "Vim",
}

# score cell: leading integer, then an optional parenthesised part
_SCORE_RE = re.compile(r"^\s*(\d+)\s*(?:\((.*)\)|--|—.*)?$", re.S)
# progress inside a parenthesised part: 9/30 toward 6
_PROGRESS_RE = re.compile(r"(\d+)\s*/\s*(\d+)\s*toward\s*(\d+)")

HISTORY_HEADERS = ("xp spent", "cost")


@dataclass
class Row:
    name: str
    score: int
    xp_within: int = 0
    note: str = ""
    line_no: int = 0
    flags: list[str] = field(default_factory=list)


@dataclass
class Extraction:
    actor: str
    name: str | None
    abilities: list[Row]
    arts: list[Row]
    skipped_tables: list[str]      # descriptions of tables refused
    flags: list[str]              # global notes

    def payload(self) -> dict:
        """A build_snapshot payload from the rows that passed checks."""

        def entries(rows):
            out = {}
            for row in rows:
                if row.flags:
                    continue
                for name in split_names(row.name):
                    out[name] = {"score": row.score, "xp": row.xp_within}
            return out

        payload = {"abilities": entries(self.abilities),
                   "arts": entries(self.arts)}
        if self.name:
            payload["name"] = self.name
        return payload

    def manual_remainder(self) -> list[str]:
        """What the SG enters by hand at cutover (vis, purse, etc.)."""
        items = list(self.skipped_tables)
        if self.arts and not self.abilities:
            items.append("abilities are carried in prose, not tables --"
                         " parse nothing; enter them by hand")
        items.append("characteristics, virtues, flaws: static build data,"
                     " entered by hand")
        items.append("vis ledger, purse, confidence, warping, reputations,"
                     " spells, familiar: prose sections, entered by hand")
        return items


def split_names(cell: str) -> list[str]:
    """``Animal, Herbam, Terram`` -> three names sharing one score.

    Commas inside parentheticals (Area Lore (the east flight — the
    Åland stair, the forest country)) are part of the name, not
    separators: only depth-zero commas split.
    """
    parts: list[str] = []
    current = ""
    depth = 0
    for char in cell:
        if char == "(":
            depth += 1
        elif char == ")":
            depth = max(0, depth - 1)
        if char == "," and depth == 0:
            if current.strip():
                parts.append(current.strip())
            current = ""
        else:
            current += char
    if current.strip():
        parts.append(current.strip())
    return parts


def parse_score_cell(cell: str, kind: str) -> tuple[int, int, list[str], str]:
    """Parse a score cell into (score, xp_within, flags, note).

    Kind is "ability" or "art"; the flags carry shortform violations.
    Markdown emphasis (``**2**``) is stripped before parsing. The note
    is the cell's residual text: the parenthetical minus the progress
    pattern (specialty, commentary), and any dash commentary --
    "expeditions; 11/20 toward 4" notes "expeditions"; "0/10 toward 2
    -- Spring 1230, the visit" notes "Spring 1230, the visit".
    """
    cleaned = cell.replace("**", "").replace("*", "")
    match = _SCORE_RE.match(cleaned.strip())
    if not match:
        return 0, 0, ["unparseable score cell %r" % cell.strip()], ""
    score = int(match.group(1))
    paren = match.group(2)
    xp_within = 0
    note = ""
    flags: list[str] = []
    if paren is not None:
        progress = _PROGRESS_RE.search(paren)
        if progress:
            within, needed, toward = (int(progress.group(1)),
                                      int(progress.group(2)),
                                      int(progress.group(3)))
            cost_to = (rules.ability_cost_to if kind == "ability"
                       else rules.art_cost_to)
            expected_needed = rules.increment_to(score, cost_to)
            if toward != score + 1:
                flags.append("toward %d but score %d + 1 is %d"
                             % (toward, score, score + 1))
            if needed != expected_needed:
                flags.append("needed %d but the shortform says %d"
                             % (needed, expected_needed))
            if within >= needed:
                flags.append("within %d not below needed %d"
                             % (within, needed))
            if not flags:
                xp_within = within
            residual = paren.replace(progress.group(0), "")
            note = residual.lstrip(";").strip()
            note = re.sub(r"^—|^-", "", note).strip()
            note = note.rstrip(";").strip()
    return score, xp_within, flags, note


def _cells(line: str) -> list[str]:
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        return []
    return [cell.strip() for cell in stripped[1:-1].split("|")]


def _is_separator(cells: list[str]) -> bool:
    return (len(cells) > 0
            and all(re.fullmatch(r":?-{2,}:?", cell) for cell in cells)
            and any(cell for cell in cells))


def _looks_like_history(header: list[str]) -> bool:
    joined = " ".join(header).lower()
    return any(h in joined for h in HISTORY_HEADERS)


def _is_arts_grid(header: list[str]) -> bool:
    return (len(header) >= 10
            and all(cell in ART_ABBREVS for cell in header))


def extract_sheet(text: str, actor: str) -> Extraction:
    """Extract the live mechanical tables from one character sheet."""
    result = Extraction(actor=actor, name=None, abilities=[], arts=[],
                        skipped_tables=[], flags=[])
    lines = text.splitlines()
    h1 = next((ln[2:].strip() for ln in lines if ln.startswith("# ")), None)
    if h1:
        result.name = h1

    i = 0
    while i < len(lines):
        header = _cells(lines[i])
        if not header:
            i += 1
            continue
        kind = None
        if header[0].lower() == "ability":
            kind = "ability"
        elif header[0].lower() == "art":
            kind = "art"
        elif _is_arts_grid(header):
            kind = "art-grid"
        else:
            i += 1
            continue

        # Find the table body: separator row, then data rows.
        j = i + 1
        if j < len(lines) and _is_separator(_cells(lines[j])):
            j += 1
        else:
            i += 1
            continue

        if kind in ("ability", "art"):
            if _looks_like_history(header):
                result.skipped_tables.append(
                    "line %d: %s history table skipped (%s)"
                    % (i + 1, kind, " / ".join(header)))
                i = j
                continue
            while j < len(lines):
                cells = _cells(lines[j])
                if len(cells) < 2 or cells[0].lower() in ("ability", "art"):
                    break
                name, score_cell = cells[0], cells[1]
                note = " / ".join(cells[2:]) if len(cells) > 2 else ""
                if name and score_cell:
                    score, xp_within, flags, cell_note = parse_score_cell(
                        score_cell, kind)
                    if note and cell_note:
                        note = note + "; " + cell_note
                    elif cell_note:
                        note = cell_note
                    row = Row(name=name, score=score, xp_within=xp_within,
                              note=note, line_no=j + 1, flags=flags)
                    (result.abilities if kind == "ability"
                     else result.arts).append(row)
                j += 1
        else:  # art-grid: one header of abbreviations, one data row
            data = _cells(lines[j])
            for abbrev, cell in zip(header, data):
                if not cell:
                    continue
                score, xp_within, flags, cell_note = parse_score_cell(cell, "art")
                note = cell_note
                result.arts.append(Row(
                    name=ART_ABBREVS[abbrev], score=score,
                    xp_within=xp_within, note="", line_no=j + 1,
                    flags=flags))
            j += 1
        i = j
    return result


def format_report(result: Extraction) -> str:
    """The human report: parsed rows, flags, manual remainder."""
    out = []
    out.append("extraction report: %s (%s)" % (result.name, result.actor))
    for kind, rows in (("abilities", result.abilities), ("arts", result.arts)):
        out.append("")
        out.append("%s: %d rows" % (kind, len(rows)))
        for row in rows:
            entry = "  %-6d %s" % (row.score, row.name)
            if row.xp_within:
                entry += " (+%d xp within)" % row.xp_within
            if row.flags:
                entry += "  [FLAGGED: %s]" % "; ".join(row.flags)
            out.append("  line %d:%s" % (row.line_no, entry[2:]))
    flagged = ([r for r in result.abilities if r.flags]
               + [r for r in result.arts if r.flags])
    out.append("")
    if flagged:
        out.append("FLAGS: %d row(s) excluded from the payload --"
                   " check these against the sheet before cutover:"
                   % len(flagged))
        for row in flagged:
            out.append("  line %d: %s -- %s"
                       % (row.line_no, row.name, "; ".join(row.flags)))
    else:
        out.append("FLAGS: none -- all progress notations agree with"
                   " the shortform arithmetic")
    out.append("")
    out.append("MANUAL REMAINDER (enter through the CLI at cutover):")
    for item in result.manual_remainder():
        out.append("  - %s" % item)
    return "\n".join(out)
