# The session close: a runbook

The design: **the ledger is the source of truth for mechanical
state; the sheets' rendered blocks display it; prose narrates it.** A
close is one pass of events, then render, then audit, then the prose
sync. Nothing here should need exploring — this file is the whole
procedure.

## What lives where

| State | Held by | Displayed by |
|---|---|---|
| Ability/Art scores and XP | ledger (snapshot + `award` events) | the `#+BEGIN: ledger` blocks (rendered) |
| Vis, purses, Confidence, Warping, Might, inventory, reputations | ledger (events) | `show` output; **prose on the sheets** |
| Aging rolls, sigils, spells, virtues, story | the sheets' prose | — |

The rendered blocks are safe by construction: `render` rewrites them
from the ledger. The **prose is the drift surface** — the vis lines,
the purse and wage lines, the Confidence and Warping ledgers on the
sheets are hand-written and the audit cannot see them. Every prose
contradiction resolves one way: **the ledger wins, `show` is its
voice.**

## The close, in order

1. **Open dice first.** Anything the season rolls (aging, counts,
   casts), roll with `python3 -m ledger cast --purpose "..."` in the
   open before narrating — the roll is logged with its purpose.
2. **Awards — only after the player's explicit confirmation**
   (protocol.md, "Advancement discipline"). Commit each as an event:
   ```
   python3 -m ledger award <char> --ability "Ride" 2 --season "Spring 1231" --session 22 --source story --reason "..."
   ```
3. **Confidence** (the close's +3s, or a spend):
   ```
   python3 -m ledger confidence <char> gain --points 3 --reason "..." --season "..." --session 22
   ```
4. **Vis, purse, warping, items** — one event per movement, the same
   session the movement happens in, not saved for the close:
   ```
   python3 -m ledger vis <char> gain --art Animal --pawns 1 --origin "..." --season "..." --session 22
   python3 -m ledger purse <char> credit --amount 3 --denomination pounds --reason "..." --season "..." --session 22
   python3 -m ledger warping <char> --points 1 --cause "the ritual's annual drip" --season "..." --session 22
   ```
   The winter drip for every longevity ritual holder is a close-time
   habit (one `warping` event each, every winter).

5. **Render:**
   ```
   python3 -m ledger render
   ```
6. **Audit — the session is not closed while it fails:**
   ```
   python3 -m ledger audit --strict
   ```
7. **The prose sync.** After the audit is clean, hand-write the
   sheets' prose to match `show`: the Confidence ledger lines, the vis
   lines, the purse lines, the warping ledger, the season blocks. This
   is the drift surface; check every line the season touched against
   `python3 -m ledger show <char>`.
8. **The dashboard's year cap.** The dashboard
   (`state/active.md`) holds at most the last four closed
   seasons. At close, fold blocks older than that — session
   blocks, season records, resolved clocks, resolved pending
   decisions — to `state/history/dashboard.md`, append-only;
   nothing is deleted (AGENTS.md, "State protocol").
9. **The recalibration question.** One OOC line at close:
   name anything the saga is giving you too much or too little
   of. A named mismatch triggers recalibration
   (state/protocol.md, "Recalibration"); the answer — or its
   absence — is noted in the session log.

## Rules that keep the ledger honest

- **Snapshots are cutover-only.** A build snapshot is the one-time base
  a character's events accumulate on. Never reverse a snapshot that
  has events stacked after it — the orphaned events lose their base
  and the fold breaks or lies. Correct mistakes with `reverse` on the
  specific event, or a compensating event; rebuild a snapshot only
  when the ledger is being migrated, and then re-enter the events.
- **Every movement is an event at the time it happens.** Trades,
  commissions, wages, harvests, buys — commit when played (the season
  and session stamps carry the story). Entries saved for the close are
  how movements go missing.
- **Reasons are the record.** The `--reason` / `--origin` / `--cause`
  text is where the ledger tells the story; write it for the file
  reader a year from now.
- **Warping never decreases** (RAW): there is no warping spend, only
  `warping --points N --cause ...`.
- **Aging** is not yet a command (the `aging_roll` event type is
  defined in the ledger README's vocabulary, but no CLI command wires
  it):
  roll with `python3 -m ledger cast --type stress --purpose "..."`
  in the open, apply
  the standing formula on the character's sheet, and record the
  roll in the sheet's aging section.

## Known prose that drifts (sync every close)

- Every sheet: the vis lines, the purse and wage lines, the
  Confidence ledger, the warping ledger — wherever a balance is
  hand-written in prose rather than rendered in a generated block.
  Each saga's sheets name their own sections; learn them at the
  first close and check them every close after.
- All sheets: the season blocks are append-only narrative; the numbers
  inside them are the story, and `show` is the truth they must match.
