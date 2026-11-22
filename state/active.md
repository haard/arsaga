# Active state — the dashboard

The dashboard and single status location. The ledger's
generated block (the `#+BEGIN: ledger dashboard` fold) is
created by `python3 -m ledger render` once the ledger exists
and `state/ledger.toml` lists this file under
`[paths] dashboards`. Everything below is hand-maintained.

## Current season

<Season and year, advanced when the player calls for a season
of downtime (AGENTS.md, "State protocol").>

## The troupe

<One line per character: where they are, their current
business, what awaits them. The active character is named
here, and any character still in its shakedown is marked
"SHAKEDOWN OPEN — closes <season>" (protocol.md, "Character
shakedown").>

## Standing clocks

<The world's open threads with horizons, per AGENTS.md
"Story discipline": each clock's faction, what it wants, and
when it next moves. The hidden detail lives in
state/undertow.md; this section holds only what the Storyguide
tracks openly.>

## Pending decisions

<Player decisions and standing offers awaiting an answer.>

## Session blocks

<Per-session summaries, newest first. At each session close
the dashboard folds to the year cap: blocks older than the
last four closed seasons move to state/history/dashboard.md
(AGENTS.md, "State protocol").>
