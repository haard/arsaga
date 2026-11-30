"""Generated blocks: the ledger tool's writable regions in org/md files.

A block is delimited by org dynamic-block syntax (works as plain text
in both .org and .md files; the content is padded with a blank line on
each side so a markdown renderer keeps the markers out of a table):

    #+BEGIN: ledger <kind> <actor>

    ...generated content...

    #+END:

``apply_blocks`` rewrites the content between the markers and
byte-preserves everything outside them. The tool never writes
outside a block (README.md, "Design principles").

Note text for rendered table cells comes from ``note_set`` events; the
key convention is ``<section>:<name>``, e.g. ``abilities:Ride``.
"""

from __future__ import annotations

import re

from . import model

BEGIN_RE = re.compile(
    r"^(?P<indent>\s*)#\+BEGIN:\s+ledger\s+(?P<kind>[\w-]+)"
    r"(?:\s+(?P<actor>[A-Za-z0-9_-]+))?\s*$")
END_RE = re.compile(r"^\s*#\+END:\s*$")

SECTIONS = ("abilities", "arts", "spells", "vis", "purse", "inventory",
            "confidence", "warping", "reputations", "aging")


def note_for(state: model.ActorState, section: str, name: str) -> str:
    return state.notes.get("%s:%s" % (section, name), "")


def render_section(state: model.ActorState, kind: str) -> str:
    """Render one section as a table (or single line) in house notation."""
    if kind == "abilities":
        rows = ["| Ability | Score | Note |", "|---|---|---|"]
        for name in sorted(state.abilities):
            prog = model.ability_progress(state, name)
            rows.append("| %s | %s | %s |" % (
                name, prog, note_for(state, "abilities", name)))
        return "\n".join(rows)
    if kind == "arts":
        rows = ["| Art | Score | Note |", "|---|---|---|"]
        for name in sorted(state.arts):
            prog = model.art_progress(state, name)
            rows.append("| %s | %s | %s |" % (
                name, prog, note_for(state, "arts", name)))
        return "\n".join(rows)
    if kind == "spells":
        rows = ["| Spell | Level |", "|---|---|"]
        for spell in sorted(state.spells, key=lambda s: s.get("name", "")):
            rows.append("| %s (%s%s %d) | %d |" % (
                spell.get("name", "?"),
                spell.get("technique", "?")[:2],
                spell.get("form", "?")[:2],
                spell.get("level", 0), spell.get("level", 0)))
        return "\n".join(rows)
    if kind == "vis":
        rows = ["| Art | Pawns |", "|---|---|"]
        for art in sorted(state.vis):
            rows.append("| %s | %d |" % (art, state.vis[art]))
        return "\n".join(rows)
    if kind == "purse":
        rows = ["| Denomination | Amount |", "|---|---|"]
        for denom in sorted(state.purse):
            rows.append("| %s | %d |" % (denom, state.purse[denom]))
        return "\n".join(rows)
    if kind == "inventory":
        rows = ["| Item | Qty |", "|---|---|"]
        for item in sorted(state.inventory):
            rows.append("| %s | %d |" % (item, state.inventory[item]))
        return "\n".join(rows)
    if kind == "confidence":
        return "Confidence: %d points" % state.confidence
    if kind == "warping":
        return "Warping: %s" % model.warping_progress(state)
    if kind == "reputations":
        rows = ["| Reputation | Score | Note |", "|---|---|---|"]
        for name in sorted(state.reputations):
            rep = state.reputations[name]
            rows.append("| %s | %s | %s |" % (
                name, model.reputation_display(name, rep),
                note_for(state, "reputations", name)))
        return "\n".join(rows)
    if kind == "aging":
        rows = ["| Season | Die | Modifiers | Ritual |", "|---|---|---|---|"]
        for roll in state.aging:
            rows.append("| %s | %d | %d | %s |" % (
                roll.get("season", "?"), roll.get("die", 0),
                roll.get("modifiers", 0), roll.get("ritual", False)))
        return "\n".join(rows)
    raise ValueError("unknown block kind %r" % kind)


def render_dashboard(states: dict[str, model.ActorState],
                     season: str | None,
                     names: dict[str, str] | None = None) -> str:
    """The dashboard block: every actor's balances in one table.

    A pure function of (states, season, names) so render and audit
    agree byte for byte. The season line is the cursor: when the
    ledger moves past what the block shows, ``audit`` flags it stale.
    """
    names = names or {}
    lines = ["Current season: %s" % (season or "(no events)"),
             "",
             "| Actor | Vis | Purse | Confidence | Warping | Might |",
             "|---|---|---|---|---|---|"]
    for actor in sorted(states):
        state = states[actor]
        vis = ", ".join("%s %d" % (art, pawns)
                        for art, pawns in sorted(state.vis.items())) or "-"
        purse = ", ".join("%d %s" % (amount, denom)
                          for denom, amount in sorted(state.purse.items())) or "-"
        # A creature with Might is immune to warping
        # (rules/10-long-term-events.md); the column reads "-" for one.
        warping = (str(model.warping_progress(state))
                   if state.warping and state.might_max == 0 else "-")
        might = ("%d/%d" % (state.might_pool, state.might_max)
                 if state.might_max else "-")
        lines.append("| %s — %s | %s | %s | %d | %s | %s |" % (
            actor, names.get(actor) or state.name or actor, vis, purse,
            state.confidence, warping, might))
    lines.append("")
    lines.append("Halfway or further toward the next raise:")
    near = ["  %s: %s" % (actor, item)
            for actor in sorted(states)
            for item in model.near_completion(states[actor])]
    lines.extend(near or ["  (none)"])
    return "\n".join(lines)


def find_blocks(text: str) -> list[dict]:
    """Locate blocks; returns dicts with kind, actor, start, end, content.

    ``start``/``end`` are line indexes of the BEGIN/END lines; the
    content lines sit strictly between them.
    """
    lines = text.splitlines(keepends=True)
    blocks = []
    i = 0
    while i < len(lines):
        begin = BEGIN_RE.match(lines[i].rstrip("\n"))
        if begin:
            kind = begin.group("kind")
            actor = begin.group("actor")
            j = i + 1
            while j < len(lines) and not END_RE.match(lines[j].rstrip("\n")):
                j += 1
            if j >= len(lines):
                raise ValueError(
                    "unterminated block at line %d (kind %r)"
                    % (i + 1, kind))
            content = "".join(lines[i + 1:j])
            blocks.append({"kind": kind, "actor": actor,
                           "start": i, "end": j, "content": content})
            i = j + 1
        else:
            i += 1
    return blocks


def apply_blocks(text: str, rendered: dict[tuple[str, str], str]) -> str:
    """Rewrite block contents for the given (kind, actor) pairs.

    Everything outside the matched blocks is byte-preserved. Blocks
    whose (kind, actor) is absent from ``rendered`` are left as they
    are, so a file can carry blocks the caller did not compute.
    """
    lines = text.splitlines(keepends=True)
    out = []
    i = 0
    while i < len(lines):
        begin = BEGIN_RE.match(lines[i].rstrip("\n"))
        if begin:
            kind = begin.group("kind")
            actor = begin.group("actor")
            j = i + 1
            while j < len(lines) and not END_RE.match(lines[j].rstrip("\n")):
                j += 1
            if j >= len(lines):
                raise ValueError(
                    "unterminated block at line %d (kind %r)"
                    % (i + 1, kind))
            out.append(lines[i])
            key = (kind, actor or "")
            if key in rendered:
                content = rendered[key].strip("\n")
                if content:
                    # Blank lines around the content: a markdown
                    # renderer ends a table only at a blank line, so
                    # without them the markers join the table.
                    content = "\n" + content + "\n\n"
                out.append(content)
            else:
                out.extend(lines[i + 1:j])
            out.append(lines[j])
            i = j + 1
        else:
            out.append(lines[i])
            i += 1
    return "".join(out)


def block_missing(text: str, kind: str, actor: str) -> bool:
    """True if the file carries no block for this (kind, actor)."""
    return not any(b["kind"] == kind and (b["actor"] or "") == actor
                   for b in find_blocks(text))
