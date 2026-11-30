# Ars Magica 5e State Ledger — Reference

A local, single-saga bookkeeping tool for the mechanical state of an
Ars Magica 5th Edition saga: character advancement, vis, purse,
inventory, confidence, warping, aging, dice, combat exchanges. The
ledger — the event store the tool keeps — holds no saga facts,
makes no judgments, and writes no prose.
It does arithmetic, keeps the ledger, and renders what it holds.

## Scope

In scope:

- CLI only: `python3 -m ledger <command>` from the saga repository root.
- Local storage only: one SQLite file plus one TOML config per saga,
  inside the saga repo. Generated blocks written into existing org/md
  files.
- One saga per repository. The code is saga-agnostic: a new saga
  reuses it by copying the `ledger/` directory (or pointing at it)
  and authoring its own config and ledger.
- Python standard library only, 3.11+ (`sqlite3`, `json`, `tomllib`,
  `argparse`, `dataclasses`, `unittest`, `pathlib`). YAML is excluded
  by the stdlib-only rule (no PyYAML); TOML config is read with
  `tomllib` and hand-authored.
- The read side: context-control commands (`brief`, `diff`) and the
  dashboard's generated block — derived views of the ledger serving
  the protocol's context discipline (see "Context control").

Out of scope (explicit non-goals):

- No UI, no server, no network.
- No installation or packaging: run from the repo, no entry points,
  no site-packages.
- No multi-tenancy: the ledger never serves two sagas; a second saga
  is a second repo with its own data.
- No SG judgment: awards, spends, and rulings remain SG/player
  decisions. The ledger only enforces arithmetic and consistency.
- No management of prose: journals, sheets' narrative, undertow,
  protocol, and history stay hand-written org/markdown, untouched by
  the ledger except inside marked generated blocks.

## Design principles

1. **The ledger is the only write path and the only source of truth
   for mechanical state.** Every change is an appended event. Current
   scores and balances are always computed by folding the ledger —
   never stored, never hand-edited. Drift becomes structurally
   impossible rather than caught by audit.
2. **Scores are functions of pools, not stored pairs.** A score is the
   maximum score whose cumulative cost fits the pool (XP awards for
   abilities and arts, warping points, etc.). The "15 (0/16 toward
   16)" notation is rendered output, not data.
3. **The ledger is saga-blind.** No character names, covenants, or
   story facts appear in code. Everything saga-specific lives in
   the config and the ledger. House rules are config keys, not code
   paths.
4. **Prose is never overwritten.** The ledger writes only inside
   marked blocks (org dynamic-block style); everything around them is
   untouchable.
5. **Append-only, with compensating events.** Mistakes are fixed by
   appending a reversal event, never by editing or deleting rows.
   The ledger is auditable history.

## Layout

```
ledger/                  # the reusable ledger (this directory)
  README.md              # this document
  CLOSE.md               # the session-close runbook, in order
  __init__.py
  __main__.py            # CLI entry: python3 -m ledger
  cli.py                 # argparse command dispatch
  rules.py               # pure AM5e mechanics (dice, costs, aging, combat)
  ledger.py              # SQLite event store (open, append, read)
  model.py               # state derivation: fold ledger -> current state
  render.py              # generated-block rendering into org/md files
  extract.py             # one-time migration from prose sheets
  audit.py               # recompute, diff, invariant checks
  tests/                 # unittest suite; run from the repo root:
                         #   python3 -m unittest discover -s ledger/tests -t .

state/ledger.toml        # per-saga config (house rules, roster, paths)
state/ledger.db          # per-saga ledger (SQLite; created by `init`)
```

The ledger resolves the saga by config file: default `state/ledger.toml`
relative to the working directory, overridable with `--saga PATH`.

## Storage

**SQLite** for the ledger (stdlib `sqlite3`):

- Atomic appends, transactions, and ordering by `rowid` for free.
- Queryable without loading whole files; the fold is a scan.
- Single file, trivially backed up with `cp`.

**TOML** for config (stdlib `tomllib`, read-only — the SG hand-edits
it). JSON payloads inside events use stdlib `json`.

Ledger schema:

```sql
CREATE TABLE events (
  id      INTEGER PRIMARY KEY,   -- rowid: append order
  ts      TEXT NOT NULL,        -- wall-clock time, informational only
  season  TEXT NOT NULL,        -- in-game season, e.g. "Spring 1230"
  session INTEGER,              -- session number, informational
  type    TEXT NOT NULL,        -- event type (vocabulary below)
  actor   TEXT NOT NULL,        -- character or place id
  payload TEXT NOT NULL         -- JSON, validated per type
);
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE rolls (
  id          INTEGER PRIMARY KEY,   -- rowid: append order
  ts          TEXT NOT NULL,        -- wall-clock time, informational only
  season      TEXT NOT NULL,        -- defaults to the ledger's season cursor
  session     INTEGER,
  actor       TEXT NOT NULL DEFAULT '',  -- optional: who the roll concerns
  kind        TEXT NOT NULL,        -- 'simple' | 'stress'
  botch_dice  INTEGER NOT NULL DEFAULT 0,
  secret      INTEGER NOT NULL DEFAULT 0, -- sealed: display concern only
  value       INTEGER NOT NULL DEFAULT 0,
  botched     INTEGER NOT NULL DEFAULT 0,
  botch_count INTEGER NOT NULL DEFAULT 0,
  purpose     TEXT NOT NULL,        -- what the roll was for: the log's story
  lines       TEXT NOT NULL          -- JSON: the roll's output lines
);
```

The dice log is a record, never state: rolls never enter the
fold. `model.py` derives nothing from it; sealed
results are a display concern (`rolls` hides them until `--reveal`),
not a storage one — the data is always complete and auditable.

## Event vocabulary

The stable interface; chosen carefully because it is hard to change.
All events carry season/session; payloads below show type-specific
fields.

| Type | Payload fields | Example |
|---|---|---|
| `build_snapshot` | full build: characteristics, virtues/flaws, abilities and arts with score + XP-within-score, spells known | one per character, migration-time |
| `award_xp` | target (`ability`/`art`), name, specialty, amount, source (story/exposure/practice/teaching/training/book/adventure/other), reason | "Folk Ken +3, story" |
| `learn_spell` | name, technique, form, level, source (invention/text/teaching/other), note | "Aegis of the Hearth 30" |
| `vis_gain` | art, pawns, origin, holder, note | "a harvest, the covenant's share" |
| `vis_spend` | art, pawns, purpose, holder, note | "three pawns of Auram: the ritual's price" |
| `purse_credit` | amount, denomination, counterparty, holder, reason | "ten pounds from a creditor" |
| `purse_debit` | amount, denomination, counterparty, holder, reason | "the vis exchange paid" |
| `item_gain` / `item_lose` | item, quantity, holder, location, value, note | "a grog's crossbow" |
| `confidence_gain` / `confidence_spend` | points, reason | "banked at the close" |
| `warping_gain` | points, cause | "the ritual's annual drip" |
| `might_spend` / `might_recover` | points, reason, rule | per the saga's Might recovery rule |
| `aging_roll` | year, die, modifiers, ritual (bool), effects (points, apparent age, decrepitude) | "die 7, total −1" |
| `spell_forget` | name, reason | "a corrected level" |
| `reputation_gain` | name, group, points, reason | "a local reputation +2" |
| `note_set` | target, key, text | player-facing flavor on any derived row |
| `reverse` | event_id, reason | compensating event; undoes a mistaken event in the audit trail |

`note_set` exists so renderer output can carry hand-written flavor
in table cells without the ledger owning prose.

## Modules

**`rules.py`** — pure functions over the AM5e corpus (`rules/` in the
saga repo). No I/O. Every constant traceable to a rules file; unit
tests cite it.

- Dice: simple die (0 = 10); stress die (1 doubles, re-roll zeros
  count as 10, chains); botch dice (zero on first roll, N botch dice,
  zero-count severity). `cast` is the only entry point; every
  roll, open and sealed alike, is logged to the `rolls` table.
- Advancement costs: ability raise `(score + 1) × 5` XP; art raise
  `(Art + 1)` XP; warping score at `5 × new score`. Cumulative-cost
  function `cost_to(score)` per class; `score_from_pool(xp)` inverts
  it. (Abilities: `5·s(s+1)/2`; arts: `s(s+1)/2`.)
- Aging: the aging roll table, ritual modifiers, apparent age,
  decrepitude accumulation.
- Confidence economy: pool size from Confidence score, per-story/
  per-season gains — parameterized, since sagas run house rules.
- Combat: wound bands by Size (every Damage Table row), the Wound
  Table's penalties, the static `soak_total` (its signature takes no
  die and no penalty — combat soak is static by RAW), botch totals,
  and `resolve_exchange`.

**`model.py`** — fold over events, deterministic and total:

- Build snapshot sets initial state; later events accumulate.
- Pools: XP per (character, ability/art), vis per (holder, art),
  purse per (holder, denomination), confidence, warping, inventory
  quantities.
- Scores: computed from pools via `rules.score_from_pool`. "Toward"
  progress renders as `pool − cost_to(score)` /
  `cost_to(score+1) − cost_to(score)`.
- Aging: rolls accumulate decrepitude points and apparent age.
- Unknown event types fail loudly (audit error), never silently.

**`render.py`** — org dynamic blocks inside the existing mirrors and
state sheets:

```
#+BEGIN: ledger abilities  — the generated block starts

| Ride | 4 (7/25 toward 5) | battle — the charge, fighting from the saddle |

#+END:
```

- `ledger render` rewrites block contents only; file text outside
  blocks is byte-preserved. The content sits between blank lines,
  so in a `.md` file a markdown renderer shows the table as a table
  and the markers as plain lines, not extra rows.
- The note column comes from `note_set` events; rendering never loses
  hand-written flavor that was registered.
- Same generator emits the markdown-table variant for state sheets if
  their format needs it.

**`audit.py`**:

- Recompute everything from the ledger; diff computed state against
  every generated block; report mismatches with file:line.
- Invariants: no negative pools (spend without funds), payload
  validation, unknown types, dangling `reverse` targets, snapshot
  presence per roster character.
- `--strict` exits nonzero for use as a session-close habit.
- The audit is deterministic: same ledger, same report.

## Context control (the read side)

The ledger answers the protocol's context discipline
(AGENTS.md, "State protocol") from one fold: the Storyguide
re-reads the live layer at every session start and after every
compaction, and the ledger is the mechanical check on that re-reading.
The boundary holds as everywhere else: the ledger controls when, how
much, and in what shape mechanical context reaches the reader — never
what it means. Story facts (held answers, asks, undertows, hooks) stay
prose.

- **`brief`** — one command, the session-start pack: the current
  season (the latest event's stamp), the roster, each actor's
  headline state (scores near completion with their "toward"
  remainders, vis, purses, confidence, warping, Might), and the
  current season's ledger tail. Pure fold output; nothing stored.
- **`diff --since <season>`** — fold the ledger twice, once stopped
  before the season and once whole, and print only what moved
  between the two states. "What changed" becomes a mechanical
  question: the answer before writing the session log, and the
  check on any compaction summary.
- **The dashboard block** — `render` writes the dashboard block
  (`[paths] dashboards = [...]`) like any other target. The
  dashboard's mechanical numbers are rendered output; prose around
  the block is byte-preserved.
- **The season cursor** — the current season is derived from the
  ledger (the latest event's stamp), never hand-typed; `audit`
  flags a dashboard block whose rendered season disagrees with the
  ledger's. The live layer and the ledger cannot silently describe
  different games.

## Resolution (`exchange`)

Combat and other violent exchanges resolve through tested arithmetic,
never hand-computed prose: the soak error class (a stress die added
to a combat soak — the "+ Stress Die" line belongs to spell damage
only; both worked examples in rules/11-obstacles.md play static
soak) is what the module exists to prevent.

- **`ledger exchange` is a stateless calculator.** Without
  `--attack-roll` it states the exchange the table sees; re-run with
  the cast results, it resolves: Attack Advantage, Damage Total,
  damage through, the wound and its penalty. No ledger, no config,
  no rolls — `cast` stays the roller of record, and the
  state-then-roll discipline (state, player calls, cast, resolve)
  is the tool's own flow.
- **Characteristics are invocation flags:** the fold holds no
  characteristics, and they stay on the sheets; totals are stated
  as bases.
- **Wounds are session-local:** tracked in the session log, never
  ledger events — wounds are per-story state, not an economy, and
  the event vocabulary is unchanged.
- **Growth path, same module:** spell-casting arithmetic (casting
  score, level margin, fatigue, mastery) over the arts and spells the
  fold already holds; the spell-damage soak (Soak + stress die)
  joins the same way.

## CLI

```
python3 -m ledger init
python3 -m ledger roster                        # list characters and places
python3 -m ledger snapshot <char> <file.json>   # load a build snapshot (cutover only)
python3 -m ledger award <char> (--ability NAME XP | --art NAME XP) --season "Summer 1230" [--session N] [--source ...] [--reason "..."]
                                              # --source language-drip: the language drip (house rule):
                                              # at most +2, once a season, never past score 3, never in a
                                              # season the language is already the advancement source
python3 -m ledger vis <char> gain|spend --art Auram --pawns 3 [--origin "..." | --purpose "..."] --season "..." [--session N]
python3 -m ledger purse <char> credit|debit --amount 10 --denomination pounds --season "..." [--session N] [--counterparty "..."] [--reason "..."]
python3 -m ledger confidence <char> gain|spend --points 3 --reason "..." --season "..." [--session N]
python3 -m ledger warping <char> --points 1 --cause "..." --season "..." [--session N]   # gain only; warping never decreases
python3 -m ledger item <char> gain|lose --item "crossbow" [--qty 1] --season "..." [--session N]
python3 -m ledger note <char> --target abilities|arts|reputations --name "Single Weapon" --text "longsword" --season "..." [--session N]
                                              # set the note on a rendered row (specialty, flavor)
python3 -m ledger spell <char> learn|forget|correct --name "..." [--old-name "..."] [--technique T --form F --level N] --reason "..." --season "..." [--session N]
                                              # correct = forget + learn: fixes a snapshot spell without touching the snapshot
python3 -m ledger reputation <char> --name "Negotiator" --group Local --points 1 [--score 1] --reason "..." --season "..." [--session N]
                                              # one point per noteworthy deed (rules/10); --score sets the score;
                                              # RAW: the raise lands when the bank reaches (score+1)x5;
                                              # reputation drip on: the score holds ("held: ...")
python3 -m ledger reputation <char> --name "Negotiator" --group Local --raise --reason "the news reached ..." --season "..."
                                              # reputation drip: land a banked raise once the news has spread
python3 -m ledger might <char> spend|recover --points 1 --reason "..." --season "..." [--session N]
python3 -m ledger reverse <event_id> --season "..." --reason "..."    # append a reversing event
python3 -m ledger cast [--type simple|stress] [--botch N] [--secret] --purpose "..." [--actor id] [--season s] [--session N]
                                              # roll a die; every roll logged, --secret seals
python3 -m ledger rolls [--actor id] [--season s] [--limit N] [--reveal]   # the dice log; sealed until --reveal
python3 -m ledger exchange --attack-base N [--attack-roll N] [--attack-botched] \
                           [--defense-base N] [--defense-roll N] [--defense-botched] \
                           --damage-base N --soak N --size N [--attacker s] [--defender s]
                                              # state or resolve a combat exchange; stateless,
                                              # the dice stay in cast
python3 -m ledger exchange --spell-damage X [--damage-roll N --soak-roll N] --soak N --size N
                                              # spell mode (rules/11, Spell Damage): stress die + X
                                              # vs Soak + stress die, no Attack Advantage
python3 -m ledger extract <sheet.md> [--json] [--actor id]  # dry-run: parse a sheet
python3 -m ledger show <char> [--abilities|--arts|--vis|--purse|--confidence|--warping|--might|--inventory|--reputations|...]
python3 -m ledger render                       # refresh all generated blocks
python3 -m ledger audit [--strict] [--file F]  # recompute and check everything
python3 -m ledger log [--char <id>] [--season <s>] [--type <t>] [--limit N]
python3 -m ledger brief [--actor <id>]...                    # session-start pack: fold output, no state
python3 -m ledger diff --since "Spring 1230" [--actor <id>]  # what moved since a season
```

`cast` is the roller of record and the only entry point: every
roll — open and sealed alike — is logged to the `rolls` table with
its purpose, season, and full output lines, on `SystemRandom`.

Documented but not yet wired: `age` (aging rolls still run through
`ledger cast` in the open plus the sheets' standing formulas — see
ledger/CLOSE.md).

## Config reference (`state/ledger.toml`)

```toml
[saga]
name = "The Saga's Name"

[paths]
# db = "state/ledger.db"   # default: ledger.db beside this file
# mirrors = ["<name>.org"]            # files carrying generated blocks (org or md — the extension is the saga's setup choice)
# dashboards = ["state/active.md"]   # files carrying the dashboard block
# sheets = ["state/characters/"]      # directories holding state sheets

[characters]
# id = "Display Name"       # the troupe; one line per playable character

[places]
# Named holding actors: covenants, houses, stations the troupe holds
# stakes at. Vis stocks, communal purses, and inventories are held per
# place. No build snapshots, no XP awards.

[houserules]
# Optional house rules (state/saga.md, "Optional house rules"),
# switched here; absent or false is RAW. `brief` names those on,
# and warns of an unknown name or a value not true/false (read as RAW).
# reputation_drip = true   # reputation scores HELD while the news
#                          # spreads; raises land with `reputation --raise`
# language_drip = true     # `award --source language-drip` allowed,
#                          # and its limits checked
# vis_hunt = true          # documentation only; `brief` names it
# study_thirds = true      # documentation only; `brief` names it

[economy]
# denominations = ["pounds", "shillings"]   # base unit first
```

## Reuse (a new saga)

The ledger asks nothing of a saga except: an `ledger.toml`, an empty
`ledger.db` after `init`, build snapshots, and org/md files with
generated blocks where wanted. A new saga starts by copying
`ledger/` (or referencing another saga repo's copy), authoring config,
and running `init`. No saga fact ever enters the code, so nothing
needs stripping.

## Testing

`unittest` (stdlib), colocated as `ledger/tests/`; run from the saga
repo root:

```
python3 -m unittest discover -s ledger/tests -t .
```

- Golden numbers: advancement denominators and cumulative costs from
  the rules corpus; die behavior from rules/ref/die-rolls.md; botch
  severity counts; every Damage Table row and both worked combat
  exchanges in rules/11-obstacles.md; the Wound Table's penalties.
- Distribution smoke tests for dice (frequency bounds, seeded).
- Ledger/model: fold determinism, reversal semantics, unknown-event
  failure, negative-pool rejection.
- Storage: the rolls log (append, filters, sealed display).
- Extraction: fixture sheets parse to expected snapshots.
