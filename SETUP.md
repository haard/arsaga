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
register," defers to it. Settle the pressure licenses with the
player (protocol.md, "Pressure and fate"): adopt none at all if
the player wants none; a license is standing feedback, never a
scheduled event.

Offer the optional house rules the kit ships (`state/saga.md`,
"Optional house rules" — the reputation drip and the language
drip): each is OFF (RAW) unless the player switches it on. For
each one adopted, write its status line in `saga.md` and set its
switch in `state/ledger.toml` `[houserules]` (step 3). Declining
them now closes nothing: either can be switched on later in
play, by the same act.

## 2. The play contract

Walk `state/protocol.md` with the player. The sections marked
as **setup choices** carry the play-test defaults; each one's
HTML comment names the alternatives — offer them, and write
whatever the player chooses as the active rule in place of the
default. Confirm each choice section explicitly: content
limits, risk dice calibration, advancement discipline,
character shakedown, troupe seasons, cast composition, the
troupe's register, words and deeds (where the saga sits
between talk and action — ask it as the HTML comment
phrases it), tone. For a
single-character saga, trim the troupe sections that are
inert. The OOC channel and the safeguards are core — they are
confirmed, not chosen.

Confirm `state/prose.md` the same way: it ships the
play-test's style defaults (novelist register, the LitRPG
ban, NPC knowledge proportional to means); the player may
relax or tighten any of it.

The chosen contract is the baseline: log its adoption as the
first entry in `state/protocol-history.md`, and delete the
HTML choice-comments as their sections are settled. Later
changes are ordinary amendments — OOC, written here, logged
there.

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
- `[paths]` — `mirrors` (the player-facing `<name>.org` files),
  `dashboards` (`state/active.md`), `sheets`
  (`state/characters/`).
- `[economy] denominations` — the saga's canonical currency.
- `[houserules]` — `reputation_drip` and `language_drip`, true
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

3. Write the player-facing org mirror at the repo root,
   `<name>.org`: the same content, player-facing, with its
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
live threads), `state/undertow.md` (the hidden ground truth,
fixed per AGENTS.md, "Story discipline" — empty is fine at
setup), and seed `dramatis-personae.org` with the cast the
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

## 7. The compaction instructions

If the agent harness supports a custom compaction
(summarization) prompt, inject the block in `COMPACT.md` into
it, however the harness names the mechanism — a compaction
prompt, a summarizer instruction, an /compact template. The
block is written to be injected verbatim, below its rule line.

For Claude Code, the pattern the first saga set up: a
`CLAUDE.md` at the repo root that imports `AGENTS.md` (`@AGENTS.md`)
so it loads every session and after every compaction, followed by
a "# Compact instructions" section carrying the `COMPACT.md` block
verbatim (re-copy it whenever `COMPACT.md` changes); and a
`.claude/settings.json` `SessionStart` hook with matcher `compact`
that runs `python3 -m ledger brief`, so the ledger's fold lands
in context right after every compaction. The kit ships both
(`CLAUDE.md`, `.claude/settings.json`); delete them on another
harness. Keep `.claude/settings.local.json` out of git.

If the harness has no such hook, skip this step: the
post-compaction discipline in `AGENTS.md` ("State protocol" —
re-read the live layer, run `ledger brief`, the files win)
carries the behavior on its own.

## 8. First session

The session protocol is `AGENTS.md`. The close procedure is
`ledger/CLOSE.md`. The player starts an agent session in this
directory and starts play; the session-start reads and the
`ledger brief` fold carry from there.

## House rules as they come

House rules are NOT invented at setup — beyond the optional
catalog offered in step 1, which the kit ships ready-made. The
rest are adopted during play, with the player, and appended to `state/saga.md` (and
`state/protocol-history.md` when they amend the play contract)
as they are. RAW covers a saga's whole start; where `rules/`
lacks a needed subsystem, tell the player instead of
improvising (AGENTS.md, "Rules authority").
