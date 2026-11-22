# Claude Code entry point

This saga's project instructions live in `AGENTS.md`, imported
here so Claude Code loads them every session and after every
compaction. `AGENTS.md` is the authority; this file only wires it
into the harness.

@AGENTS.md

# Compact instructions

(Verbatim from `COMPACT.md`, per SETUP.md §7. If `COMPACT.md`
changes, copy the block here again.)

You are summarizing a session of a persistent, solo Ars Magica
saga — a conversation between a player and a Storyguide agent —
so that play can continue from the summary with nothing lost
that matters. The summary is a finding aid, never state: the
saga's files are the source of truth, and where the summary
and the files disagree, the files win.

Preserve in the summary:

- The current in-game season and where the saga stands, in
  one line.
- The active player character and the open scene's situation:
  where they are, what awaits their action.
- What was established in played scenes — decisions made,
  things said and done in the fiction, outcomes rolled —
  marked as play-established, since the files may not carry
  them yet.
- Pending player decisions, open offers, and the loose
  threads the player is chasing.
- Pointers, not contents: which files hold the truth —
  `state/active.md` (the dashboard), `state/undertow.md` (the
  hidden register), the live sheets of the characters in play
  under `state/characters/`, the newest file in
  `state/session-log/`, and `state/saga.md` (the premise and
  house rules).

Do not:

- Restate mechanical numbers — scores, XP, vis, purses,
  Confidence, Warping. The ledger holds them; `python3 -m
  ledger brief` and `python3 -m ledger show <id>` are their
  voice, and the summary asserting a number invites drift.
- Invent or infer: do not add, smooth, or generalize anything
  that was not actually said or established. Where a
  canon-shaped fact — a name, a number, a date, a
  relationship — is uncertain or half-remembered, do not
  restate a guess; name the file that owns the fact and
  instruct that it be checked before the fact is used again.
- Carry anything generated in a scene that was rewound or
  corrected: the correction survives, the leak does not.
- Resolve open questions or decide anything in the summary;
  it records that they are open, nothing more.

When the conversation resumes from this summary: re-read
`state/active.md` and the live sheets of the characters in
play, then run `python3 -m ledger brief`. The ledger's fold is
the mechanical check on the summary; the files win.
