# Saga: <NAME>

Status: see state/active.md — the dashboard (current season,
troupe status, standing clocks, pending decisions), kept
current at every season close. One status location: this file's
own matter is the premise and the house rules below; the
chronicle is append-only history at
state/history/chronicle.md — the chronicle is the permanent
record, the dashboard the working state, and the session logs
the intermediate compression.

## Premise

<The saga's premise: the player characters, the setting, the
shape of the stories, the starting season. Written with the
player at setup (SETUP.md, step 1). Also settle the troupe's
shape here — covenant, friends with common projects, something
else — because protocol.md ("The troupe's register") defers
to this section.>

## Pressure licenses

<One section per standing pressure license the player adopts:
what fate holds for which character, where the Storyguide may
push without prescription (protocol.md, "Pressure and fate").
A license is feedback, not prescription.>

## House rules (player-authorized deviations from RAW)

<Player-authorized deviations and rulings, appended as they
are adopted, each with its date and provenance. Rulings that
are RAW applications rather than deviations are labeled as
such; rulings settled at setup for a gap the premise makes
certain (SETUP.md, "Rulings the premise needs" — a road
saga's lab access, for one) are labeled setup rulings. When a ruling is superseded, it stays here, marked.>

## Optional house rules (the kit's catalog)

Deviations the play-test adopted and the kit ships ready-made,
OFF unless the player switches them on — at setup (SETUP.md,
step 1) or at any later point by OOC amendment, effective from
the season named. Each carries its status line; when one is
switched on, write the date and provenance there, set its
switch in `state/ledger.toml` `[houserules]`, and log it in
`state/protocol-history.md`. Switching one off again is the
same act in reverse; what already landed under it stands.

### The reputation drip

Status: OFF (RAW). <When adopted: "ON from <season> (player
amendment, <date>)".>

Reputation experience banks per RAW (rules/10-long-term-events.md,
"Changing Reputations": one point per noteworthy deed witnessed,
raising like an Ability), but the SCORE raises only as the news
spreads in-world — a good showing abroad takes seasons to travel.
The Storyguide lands the raise when the spread has plausibly
happened (the posts' cadence, the roads' traffic, the places the
tale is told), not at the deed's moment, and names where the news
reached in the raise's reason. A new Reputation still starts at
score 1 when its founding deed is witnessed; the drip governs the
raises after it.

Ledger: `reputation_drip = true`. Points bank with `ledger
reputation ... --points N`; the score holds ("held: ...") until
`ledger reputation ... --raise --reason "<where the news
reached>"` lands it, the cost leaving the bank. With the switch
off, the raise lands per RAW the moment the bank reaches it.

### The language drip

Status: OFF (RAW). <When adopted: "ON from <season> (player
amendment, <date>)".>

A character genuinely immersed in a living language gains extra
exposure XP in it alongside any other advancement source — the
one-source rule (rules/10-long-term-events.md, "Advancement")
does not bar the drip, because someone living immersed in a
tongue learns it whether or not they are also studying something
else.

- Full immersion (the language is the character's daily working
  tongue): +2 XP per season. Partial immersion (regular but not
  daily use — a bargain kept in it, a stretch of country ridden
  through): +1.
- The drip stops at score 3: past conversational fluency, only
  dedicated study (practice, teaching, books) advances a language.
- It never applies in a season where the language itself is the
  advancement source.
- The Storyguide judges full against partial each season and
  proposes the drip with the season's awards (protocol.md,
  "Advancement discipline"). Latin qualifies where it is
  genuinely the daily tongue (a magus's household, a library's
  reading room), with the same cap.
- Standing effects — which character's which language qualifies,
  at which rate — are listed here as they arise, so the close
  does not re-derive them each season.

Ledger: `language_drip = true`; the award is `ledger award <char>
--ability "<Language>" N --source language-drip`, and the ledger
refuses one past the limits above.

Everything else is RAW. Where a supplement deviates from the
Definitive Edition core, the core is authoritative. Consult
rules/INDEX.md, then the relevant card in rules/ref/, then the
chapter file.

## Chronicle

The season-by-season chronicle is append-only history:
state/history/chronicle.md. Read on demand — grep the season or
thread, never the whole file; entries are appended at session
close.
