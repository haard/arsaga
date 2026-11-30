# Saga: <NAME>

Status: see state/active.md — the dashboard (current season,
troupe status, standing clocks, pending decisions), kept
current at every season close. One status location: this file's
own matter is the premise and the house rules below; the
chronicle is append-only history at
state/history/chronicle.md — the chronicle is the permanent
record, the dashboard the working state, and the session logs
the intermediate compression.

Player-facing format: org
<org or md — the extension of the season journal, the dramatis
personae, and the per-character mirrors (SETUP.md, §2). Set at
setup; the agent reads it here, never from which files exist.>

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

Deviations the kit ships ready-made,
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

### The vis hunt

Status: OFF (RAW). <When adopted: "ON from <season> (player
amendment, <date>)".>

A season spent in the wilds tracking down vis — RAW has vis come
from covenant creation and from the story, with no procedure for
seeking it. Adapted from *Ars Magica Solitaria* by OriginalMadman
(v0.91b, CC BY-SA 4.0; `rules/third-party/ars-magica-solitaria.md`),
with its Legend Lore (a 4th Edition ability) read as the 5th
Edition realm Lore. Suits a road saga's seeker especially
(protocol.md, "The troupe's base").

- **The season.** A full season in a chosen region, away from the
  lab; it can turn into a played adventure at any point (the
  surfacing die, protocol.md, "Risk dice calibration"). Its
  advancement is Exposure (rules/10-long-term-events.md,
  "Exposure"), or an adventure award where the season was played.
- **Vis Hunt Total** = stress die + (Area) Lore of the region +
  the realm's Lore (Magic Lore by default; Faerie Lore on faerie
  ground) + magical aid + assistance.
  - Magical aid: the magnitude of the best Intellego Vim spell
    the hunter knows, +1 per point of its Mastery; or an item or
    Second Sight of equivalent use; without an InVi spell,
    (Int + Sta + Intellego + Vim) / 5.
  - Assistance: a guide, creature, or ally with real help to
    give, +1 to +3 (up to +6 for the exceptional).
  - The Gift's penalty applies to the hunt's dealings with
    locals unless companions or grogs do the talking.
  - Hunting close: −3 for the hunter's own district (the
    Scarcity Factor +1), −6 for ground already walked near home
    (+2) — safer, and leaner.
- **Yield** = Vis Hunt Total ÷ Scarcity Factor, rounded down, in
  pawns:

  | Ground | Scarcity Factor |
  | --- | --- |
  | A fantastic, very dangerous regio (aura 8+) | 2 |
  | A regio (aura 4–8) | 3–4 |
  | A magical or faerie forest | 4 |
  | A remote, dangerous wild | 4–5 |
  | Rural country | 5 |
  | Settled country | 6 |
  | Near a city | 7 |
  | In a large city | 8 |

  +1 where a covenant has mapped the area, +2 where it has
  claimed the sources (and a claimed source is Hermetic
  business — the Code applies). Past 5, rarely worth the season.
- **Botch dice.** One; +1 on dangerous ground (Scarcity 2–4: a
  regio, a magical or faerie forest, a remote dangerous wild).
  Hunting close at −3 rolls one regardless; at −6, none — the
  stress die cannot botch.
- **A botched hunt** yields nothing, and the trouble finds the
  hunter: the season turns into a played adventure, starting
  from the ground's own danger (its guardian, a rival claimant,
  an offended faerie, locals who saw too much). Each further 0
  on the botch dice worsens it a step: a lasting enemy, a wound
  brought home, or a claim dispute brought under the Code.
- **Permanent?** The oracle (protocol.md, "The oracle") answers
  whether the find is a recurring source: possible on frontier
  ground, unlikely in remote wilds, nearly impossible in rural or
  covenant-mapped country, and nearly impossible twice over (two
  yeses needed) in civilized or depleted ground. A permanent
  source yields half the pawns, every year.
- **What kind.** A simple die: 1–3 the region's common Form
  (typically Animal, Herbam, Aquam, Auram, or Terram, of the
  ground's realm); 4–6 a Form, rolled; 7–8 a Technique, rolled;
  9 exactly what was sought; 10 special vis — a second die: 1–6
  Faerie, 7–8 Infernal, 9 Divine, 10 a story's own — then roll
  its Art.
- **Guarded?** The oracle again — and a guarded source is an
  adventure.

All rolls are cast through the ledger (`ledger cast --purpose
"vis hunt: ..."`), the Total and the Yield in the open, the
Permanent and Guarded questions sealed as oracle rolls; the
pawns found are `ledger vis <char> gain` events the season they
are taken.

Ledger: `vis_hunt = true` (documentation only: `brief` names it).

### Study in thirds of a season

Status: OFF (RAW). <When adopted: "ON from <season> (player
amendment, <date>)".>

RAW counts study only by the whole season
(rules/10-long-term-events.md, "Advancement": one source a
season). Under this rule a season divides into thirds of about
four weeks each, so a stay with a teacher or a borrowed summa
that runs only part of a season still counts.

- **What it covers:** study and training — teaching, training,
  practice, and study from summae. Laboratory work, invention and
  enchantment stay whole seasons (RAW). A tractatus still takes a
  whole season (rules/10, "Studying Tractatus").
- **The minimum is one third.** Less than about four weeks of a
  source gives nothing from it.
- **Proportional experience:** each third gives one third of the
  source's Source Quality (after the Virtues and Flaws that modify
  the Advancement Total). The XP is summed per Ability or Art at
  the season's close and rounded to the nearest whole point,
  halves up; Affinity and similar multipliers apply to the
  rounded sum. The teacher's gain limit and the summa's level
  still cap the gain.
- **The one-source rule applies per third.** A season may hold up
  to three sources, one in each third. A teacher spends the same
  thirds teaching.
- **Adventure stays RAW:** an adventure award takes the whole
  season. A character who takes the thirds instead forgoes the
  season's adventure award (RAW already lets a character decline
  it to study). Exposure stays RAW: a whole season with no other
  source.
- **The language drip**, if on, is unchanged: it runs per season,
  beside everything else, and never in a third where that
  language is the source.
- The thirds are proposed with the season's awards and committed
  only on the player's confirmation (protocol.md, "Advancement
  discipline"): one `ledger award` per Ability or Art, the rounded
  sum, its reason naming the thirds and their sources.

Ledger: `study_thirds = true` (documentation only: `brief` names it).

Everything else is RAW. Where a supplement deviates from the
Definitive Edition core, the core is authoritative. Consult
rules/INDEX.md, then the relevant card in rules/ref/, then the
chapter file.

## Chronicle

The season-by-season chronicle is append-only history:
state/history/chronicle.md. Read on demand — grep the season or
thread, never the whole file; entries are appended at session
close.
