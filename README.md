# Arsaga — a solo Ars Magica saga kit

A reusable kit for running a persistent, solo Ars Magica 5th
Edition saga with an agent CLI: the player plays, the agent
Storyguides. The state ledger, the open-licensed rules corpus,
and the play protocol are saga-agnostic; a new saga is this
directory plus a premise and a cast.

## Layout

    arsaga/
    ├── AGENTS.md               # the saga's instructions, loaded into every session
    ├── AGENTS.local.md         # optional, gitignored: local-only instructions, loaded alongside AGENTS.md
    ├── SETUP.md                # the one-time new-saga bootstrap, read on setup
    ├── COMPACT.md              # the compaction-instruction block, injected at setup if the harness supports one
    ├── CLAUDE.md               # Claude Code entry: imports AGENTS.md, carries the COMPACT.md block
    ├── .claude/settings.json   # Claude Code: post-compaction `ledger brief` hook
    ├── README.md               # this file
    ├── journal.org (or .md)    # player-facing season journal (stub until setup)
    ├── dramatis-personae.org (or .md)  # player-facing cast memory aid (stub)
    ├── ledger/                 # the state ledger: the source of truth for mechanics; the roller (`python3 -m ledger cast`) and the dice log
    │   ├── README.md           # the ledger's design and CLI reference
    │   └── CLOSE.md            # the session-close runbook, in order
    ├── rules/                  # open-licensed rules text (CC BY-SA 4.0, (c) Atlas Games): the Definitive core, 00-23
    │   ├── INDEX.md            # consult first, then the card in ref/, then the chapter file
    │   ├── SOURCES.md          # upstream commit and per-file hashes (tools/sync_rules.py)
    │   ├── ref/                # quick-reference cards, excerpted by tools/build_ref_cards.py
    │   ├── supplements/        # every reviewed sourcebook (5e; 3e/4e marked) beyond the core
    │   ├── third-party/        # fan works (Solitaria, Chronology, ...) — never an authority
    │   └── html/               # the browsable rules site (generated, gitignored: tools/build_rules_html.py)
    ├── state/                  # the Storyguide's notes — the source of truth, never player-facing
    │   ├── INDEX.md            # one-line map of where everything lives
    │   ├── saga.md             # the premise and the house rules (stub until setup)
    │   ├── active.md           # the dashboard: current season, clocks, pending decisions
    │   ├── undertow.md         # the hidden ground-truth register (SG-only)
    │   ├── covenant.md         # the home base, the cast, the live threads
    │   ├── protocol.md         # the play contract: OOC channel, safeguards, content limits, the mood
    │   ├── prose.md            # the style contract: how the Storyguide writes
    │   ├── ledger.toml         # the ledger's config (stub until setup)
    │   ├── ledger.db           # the ledger (created by `python3 -m ledger init`)
    │   ├── characters/         # one sheet of record per character
    │   ├── history/            # append-only record; grep on demand, never whole
    │   └── session-log/        # per-session summaries
    └── tools/                  # sync_rules.py (check/install the corpus), build_ref_cards.py, build_rules_html.py (+ site-index.html, rules-html.css, rules-html.js: the rules site)

To add instructions that apply only to your setup and should not
carry with the kit when you copy or share it, put them in
`AGENTS.local.md` at the repo root — it is gitignored, and the
agent loads it alongside `AGENTS.md` whenever it exists.

## Starting a saga

1. Start an agent session in this directory and ask to set up
   a new saga — the agent reads `SETUP.md` and walks the bootstrap
   with you: the premise, the play contract, the ledger, the
   characters, the world.
   Setup steps live in `SETUP.md`, deliberately not in `AGENTS.md`
   (which loads every session).
2. Then start play — `AGENTS.md` carries the full
   protocol: what the Storyguide reads, the state and file
   partitions, the safeguards, and the tone.

## Playing a session

1. The player-facing record is the season journal
   (`journal.org`, or `journal.md` per the format recorded in
   `state/saga.md`) plus
   the per-character mirrors; the player never needs to look
   in `state/`.
2. Play flows in natural language: the player switches
   characters, calls for seasons of downtime, and ends the
   session — then the session log is written and state
   compressed, and the result is committed:

       git add -A && git commit -m "<the session's outcome, named>"

   The standing practice is a commit message that names the
   session and what it resolved.
3. The mechanical close runs through the ledger
   (`ledger/CLOSE.md`): awards and spends as ledger events,
   `python3 -m ledger render`, then `python3 -m ledger audit
   --strict` — the session is not closed while the audit fails.

## The rules site

The corpus renders to a static, navigable site — no server
needed:

    pip install markdown-it-py
    python3 tools/build_rules_html.py   # writes rules/html/

Open `rules/html/index.html` in a browser. The site root is
`tools/site-index.html` (the kit's front page); the corpus pages
live under `rules/html/rules/`. GitHub Pages deploys
`rules/html` on every push to main that touches the corpus or
the build (`.github/workflows/pages.yml`).

## Licensing

The kit — the ledger, the scaffolding, and these docs — is
licensed CC BY-SA 4.0 (see `LICENSE`): attribute the author and
share adaptations alike.

The rules text under `rules/` is separate: (c) Trident, Inc.
d/b/a Atlas Games, from the open-license Markdown corpus
(github.com/OriginalMadman/Ars-Magica-Open-License), CC BY-SA
4.0 — attribute Atlas Games and the Markdown contributors, and
share adaptations alike if you redistribute it. Each file
carries its attribution and provenance header; `rules/SOURCES.md`
records the upstream commit, and `rules/README.md` how to
update.
