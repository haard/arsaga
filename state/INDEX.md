# Index — where everything lives

One line per topic. Inside the history files, grep; never whole-file
reads (AGENTS.md, "State protocol").

## The live layer (read at session start)

- `AGENTS.md` — project instructions: rules authority, agency, state
  protocol.
- `state/active.md` — the dashboard and single status location: current
  season, the troupe's status, standing clocks, pending decisions.
  History capped at the last four closed seasons; older blocks fold
  to `state/history/dashboard.md` at close (AGENTS.md, "State
  protocol").
- `state/undertow.md` — the hidden ground-truth register (SG-only): the
  spines of the live arcs, fixed per AGENTS.md, "Story discipline."
- `state/protocol.md` — the play contract, personal to the player:
  the OOC channel, safeguards, recalibration, content limits,
  advancement discipline, the troupe's allocation, the mood. The
  amendment log is `state/protocol-history.md` (history layer,
  below).
- `state/prose.md` — the style contract: how the Storyguide writes
  (register, the LitRPG ban, NPC knowledge, scene framing). Amends
  through the protocol like the play contract.
- `state/covenant.md` — the home base: the cast, the live threads.
- `state/saga.md` — the premise and the house rules (player-authorized
  deviations from RAW), plus the standing pressure licenses.
- `state/ledger.toml` + `state/ledger.db` — the ledger's config
  and event store: the source of truth for MECHANICAL state (abilities,
  arts, spells, vis, purses, confidence, warping, reputations), the
  sheets' score tables rendered from it as generated blocks, and
  the dice log — every roll recorded, sealed results hidden until
  the player asks (`python3 -m ledger cast` rolls and logs,
  `ledger rolls [--reveal]` reads)
  (`python3 -m ledger ...`; the reference is `ledger/README.md`). Awards and
  spends go through the CLI, never by hand; the close's whole
  procedure, in order, is `ledger/CLOSE.md` — `render` then
  `audit --strict` last, and the session is not closed while the
  audit fails.
- `state/characters/` — one live sheet per character: build, live
  scores (the generated blocks; the ledger the source of truth for
  mechanics), vis ledger, standing plans, hooks, undertow.
- `state/session-log/` — per-session summaries; the newest is read at
  session start.

## The history layer (state/history/, grep on demand, never whole)

- `state/history/chronicle.md` — the season-by-season chronicle,
  appended at session close.
- `state/history/<name>.md` — per-character history: background,
  advancement logs, the season schedule with its embedded rulings.
- `state/history/covenant.md` — closed threads.
- `state/history/dashboard.md` — expired dashboard blocks: session
  and season records, resolved clocks, resolved pending decisions
  older than the dashboard's year cap; appended at each close,
  never rewritten.
- `state/protocol-history.md` — the play contract's amendment log:
  every direction and ruling with its date and provenance,
  append-only, read on demand.

## Player-facing (never the source of truth)

- `journal.org` (or `journal.md`, per the format recorded in
  `state/saga.md`) —
  one entry per in-game season, no game numbers.
- The per-character mirrors at the repo root (`<name>.org` or
  `<name>.md`, the same choice) —
  refreshed at session close and on request.
- `dramatis-personae.org` (`.md` likewise) — the cast, player-facing.

## Rules

- `rules/INDEX.md` — the entry point; `rules/ref/` quick-reference
  cards; chapter files for nuance. Always live at session start:
  `rules/ref/die-rolls.md`, `rules/ref/spellcasting.md`. On
  trigger: `combat.md` + `wounds-fatigue.md` before any fight,
  `advancement.md` before proposing awards, `travel.md` before a
  journey is compressed. `rules/` is static —
  saga-specific rules notes (errata, if ever) live outside it; it
  changes only by `tools/sync_rules.py` (rules/README.md), and
  `rules/SOURCES.md` names the upstream commit installed. Never invent mechanics; never rely
  on memory for numbers.
- A searchable knowledge base of the rules corpus (optional) —
  every markdown file under `rules/`, supplements and third-party
  included, searchable from sessions. A locator only: a hit names
  its source file, and the authority is that file in `rules/`.
  Whatever tool hosts it, re-ingest after any `rules/` change
  (`tools/sync_rules.py`), and remove the documents of files that
  change dropped, so no hit points at text that is gone. This
  saga's setup: <the tool, the project or collection name, and how
  to ingest — filled in at setup (SETUP.md, step 7), or "none">.

## One-time

- `SETUP.md` — the new-saga bootstrap procedure, read when the
  player asks to set up the saga, not at session start.
- `COMPACT.md` — the compaction-instruction block, injected
  into the agent harness's summarization prompt at setup if it
  supports one (SETUP.md, "The harness"); the
  post-compaction discipline in AGENTS.md holds either way.
