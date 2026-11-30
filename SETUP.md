# Setup — bootstrapping a new saga

The one-time procedure for turning this kit into a running
saga. Read this file when the player asks to set up the saga;
it is not read at session start. Each step is done WITH the
player, not for them — the premise, the troupe, and every
house rule are the player's calls. When a step is done, it is
done; do not redo it on a later resume.

## 1. The premise

Write `state/saga.md` with the player: the saga's name (the
`[saga] name` in `state/ledger.toml` matches), the player
characters and the world they start in, the story shape
(court politics, exploration, research — whatever the
player wants the saga to be about), and the starting season.
Settle the troupe's shape (covenant, friends with common
projects, something else) — protocol.md, "The troupe's
register," defers to it — and its base: a covenant it runs,
guests at a host, or on the road with no covenant at all
(protocol.md, "The troupe's base"). A road saga drops covenant
management entirely; the setup's covenant steps become the
road's (step 5). Settle the pressure licenses with the
player (protocol.md, "Pressure and fate"): adopt none at all if
the player wants none; a license is standing feedback, never a
scheduled event.

Offer the optional house rules the kit ships (`state/saga.md`,
"Optional house rules" — the reputation drip, the language
drip, the vis hunt, and study in thirds of a season): each is OFF (RAW) unless the player
switches it on. For each one adopted, write its status line in
`saga.md` and set its switch in `state/ledger.toml`
`[houserules]` (step 3). Declining them now closes nothing: any
of them can be switched on later in play, by the same act.

### Rulings the premise needs

Walk the premise for the subsystems it will certainly lean on
and check each against `rules/` (INDEX first, then the card,
then the chapter, then the supplements). Where RAW covers it,
note the reference in `saga.md` and move on. Where RAW is
silent and the premise makes the gap certain to come up — not
merely possible — settle the ruling now, with the player,
rather than mid-scene: lay out the options, the player picks,
and the ruling is written in `saga.md`'s house rules labeled a
setup ruling (RAW gap), with its date. Gaps that are only
possible wait for play, per "House rules as they come".

The known case: a road saga's **lab access**. RAW covers
setting up a lab (rules/08-laboratory.md) and studying vis
anywhere (rules/10-long-term-events.md), and expects magi to
give hospitality to visiting magi (rules/15-stories.md) — but
has no general rule for working in another magus's lab. The
sourcebooks show the practice without ruling it: Jardin keeps two
guest laboratories "made available to visiting magi" (chapter
three), and Collem Leonis's council decides lab rights for its
prospective members case by case, full privileges following
service rendered each two-year cycle (chapter six) — both in
rules/supplements/through-the-aegis-developed-covenants.md.
Options to offer:

- **By leave of the host.** A guest works in the host's lab at
  the host's leave, for a price the host names — a service, a
  favour owed, vis, a copy of a text. The lab is the host's:
  its aura and its quality apply, and its personalized
  virtues and flaws apply as they would to a visitor (or not
  at all — the player chooses). Leave is a relationship, not a
  right; a host can refuse.
- **Only a lab of one's own.** No borrowed labs; a magus works
  only where they have stopped long enough to set one up per
  RAW. The strictest reading, and the most road-shaped.
- **No lab work at all.** The road saga is a saga without
  laboratories; magi advance by vis, books, teachers, and
  adventure. Simple, and it pushes a magus toward the
  companion's life.

## 2. The play contract

Walk `state/protocol.md` with the player. The sections marked
as **setup choices** carry the kit's defaults; each one's
HTML comment names the alternatives — offer them, and write
whatever the player chooses as the active rule in place of the
default. Confirm each choice section explicitly, in the
file's order: risk dice calibration, content limits,
advancement discipline, character shakedown, troupe seasons,
cast composition, the troupe's register, the troupe's base,
words and deeds (where the saga sits between talk and action —
ask it as the HTML comment phrases it), the oracle, tone. For a
single-character saga, trim the troupe sections that are
inert. The OOC channel and the safeguards are core — they are
confirmed, not chosen.

Confirm `state/prose.md` the same way: it ships the kit's
style defaults (novelist register, the LitRPG
ban, NPC knowledge proportional to means); the player may
relax or tighten any of it.

The chosen contract is the baseline: log its adoption as the
first entry in `state/protocol-history.md`, and delete the
HTML choice-comments as their sections are settled. Later
changes are ordinary amendments — OOC, written here, logged
there.

One kit-level choice sits beside the contract: the
player-facing file format — org (the kit's default) or
markdown. It names the extension of the season journal, the
dramatis personae, and the per-character mirrors; the state
layer stays markdown either way. Record the choice on the
`Player-facing format:` line at the top of `state/saga.md`;
later sessions read the extension from there, never from which
files happen to exist. If the player chooses markdown, rename
the two stubs (`journal.org`, `dramatis-personae.org`) to
`.md`, replace their `#+TITLE:` lines with a top-level heading,
delete the other `#+KEYWORD:` header lines (`#+OPTIONS:` and
the like), and convert any `=verbatim=` to backticks. The
ledger's generated blocks need no conversion: their markers
stay as plain lines, and `render` sets the content between
blank lines so a markdown viewer shows the table as a table.

## 3. The ledger

```
python3 -m ledger init
```

This keeps the existing `state/ledger.toml` (the kit ships a
stub) and creates `state/ledger.db`. Then hand-edit
`state/ledger.toml`:

- `[saga] name` — the saga's name.
- `[characters]` — one `id = "Display Name"` per playable
  character (and any grog or familiar the troupe tracks
  mechanically).
- `[places]` — named holding actors, if the troupe holds vis
  stocks or communal purses somewhere.
- `[paths]` — `mirrors` (the player-facing `<name>.org` or
  `<name>.md` files, per the format choice in §2),
  `dashboards` (`state/active.md`), `sheets`
  (`state/characters/`).
- `[economy] denominations` — the saga's canonical currency.
- `[houserules]` — `reputation_drip`, `language_drip`,
  `vis_hunt`, and `study_thirds`, true
  for each optional house rule the player adopted in step 1
  (absent or false is RAW); `ledger brief` names those on.

## 4. The characters

Build each character with the player per RAW
(rules/03-characters.md, and rules/04-virtues-and-flaws.md):
characteristics, abilities, arts, virtues and flaws,
reputations, equipment, starting vis and purse. Then, per
character:

1. Write the state sheet of record at
   `state/characters/<name>.md`: build, background, prose
   (powers, spells, gear), and the ADVANCEMENT SHORTFORM above
   the abilities/arts tables (AGENTS.md, "Rules authority").
   The score tables themselves are generated blocks — leave
   them to the ledger.
2. Load the build into the ledger:

   ```
   python3 -m ledger snapshot <id> <snapshot.json> --season "Spring 1220"
   python3 -m ledger show <id>
   ```

   (`ledger/README.md`, "Event vocabulary" carries the full list
   of what the snapshot's JSON carries; `extract.py`'s docstring
   shows a worked example.)

3. Write the player-facing mirror at the repo root,
   `<name>.org` (or `.md`, the format chosen in §2): the
   same content, player-facing, with its
   generated block stubs for `render` to fill.

The build is a draft until its shakedown closes (protocol.md,
"Character shakedown", unless the player chose the frozen
build): settle with the player what the shakedown is — the
first played season by default, or a named leg — and mark it on
the dashboard as "SHAKEDOWN OPEN". Write the open questions the
shakedown should test (a virtue's worth, a flaw's weight, the
voice) on the sheet, so its close has a list to confirm against.
The same holds for any character who joins the troupe later.

## 5. The world

Write `state/covenant.md` (the home base, the cast, the first
live threads — for a road saga, the road instead: where the
troupe is, its route and its reasons, its followers, the hosts
it knows, and the first live threads), `state/undertow.md` (the hidden ground truth,
fixed per AGENTS.md, "Story discipline" — empty is fine at
setup), and seed `dramatis-personae.org` (`.md` if that was the
choice) with the cast the
player has met. Create the per-character history files
`state/history/<name>.md` and `state/history/chronicle.md`
with their headers if the stubs do not already carry them.

## 6. Render and audit

```
python3 -m ledger render
python3 -m ledger audit --strict
```

The audit must pass before the first session. Then
`python3 -m ledger brief` should print the season cursor and
each actor's headline balances — the same fold every session
start will run.

## 7. The harness

If the agent harness supports a custom compaction
(summarization) prompt, inject the block in `COMPACT.md` into
it, however the harness names the mechanism — a compaction
prompt, a summarizer instruction, an /compact template. The
block is written to be injected verbatim, below its rule line.

For Claude Code: a
`CLAUDE.md` at the repo root that imports `AGENTS.md` (`@AGENTS.md`)
so it loads every session and after every compaction, followed by
a "# Compact instructions" section carrying the `COMPACT.md` block
verbatim (re-copy it whenever `COMPACT.md` changes); and a
`.claude/settings.json` `SessionStart` hook with matcher `compact`
that runs `python3 -m ledger brief`, so the ledger's fold lands
in context right after every compaction. The kit ships both
(`CLAUDE.md`, `.claude/settings.json`); delete them on another
harness. Keep `.claude/settings.local.json` out of git.

If the harness has no compaction hook, skip the compaction
instructions: the post-compaction discipline in `AGENTS.md`
("State protocol" — re-read the live layer, run `ledger brief`,
the files win) carries the behavior on its own.

### A rules knowledge base

Ask whether the player has a searchable knowledge base (a vector
or keyword index the agent can query) to hold `rules/`. If so,
ingest the corpus and fill in the setup line of the
knowledge-base entry in `state/INDEX.md` ("Rules"): the tool, the
project or collection name, how to ingest, and any quirk of that
tool worth knowing. If not, write "none"; the INDEX and the cards
carry adjudication on their own.

## 8. First session

The session protocol is `AGENTS.md`. The close procedure is
`ledger/CLOSE.md`. The player starts an agent session in this
directory and starts play; the session-start reads and the
`ledger brief` fold carry from there.

## House rules as they come

House rules are NOT invented at setup, with two exceptions: the
optional catalog offered in step 1, which the kit ships
ready-made, and the rulings the premise makes certain (step 1,
"Rulings the premise needs"). The rest are adopted during play,
with the player, and appended to `state/saga.md` (and
`state/protocol-history.md` when they amend the play contract)
as they are. Where `rules/` lacks a needed subsystem, tell the
player instead of improvising (AGENTS.md, "Rules authority") —
and if the gap was foreseeable, it should have been a setup
ruling.
