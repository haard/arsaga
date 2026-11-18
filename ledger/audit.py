"""Audit: recompute everything, compare against rendered blocks, report.

The audit is deterministic: same ledger and same files, same report.
Three checks:

1. Fold invariants -- the fold itself raises on negative pools,
   unknown event types, or a second snapshot (model.ModelError).
2. Ledger hygiene -- every roster character has a snapshot; events
   reference known actors.
3. Block agreement -- every generated block in the audited files
   matches what the fold would render today.

Exit code 1 with --strict if anything is off, so the session close
can make ``render && audit --strict`` a habit.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path

from . import store, model, render


@dataclasses.dataclass
class AuditReport:
    problems: list[str] = dataclasses.field(default_factory=list)
    blocks_ok: int = 0

    @property
    def clean(self) -> bool:
        return not self.problems

    def lines(self) -> list[str]:
        out = []
        if self.clean:
            out.append("audit clean: %d block(s) agree with the ledger"
                       % self.blocks_ok)
        else:
            out.append("audit: %d problem(s)" % len(self.problems))
            for problem in self.problems:
                out.append("  - %s" % problem)
        return out


def audit_ledger(events: list[dict], characters: dict[str, str]) -> AuditReport:
    """Fold invariants and ledger hygiene."""
    report = AuditReport()
    try:
        states = model.fold(events)
    except model.ModelError as exc:
        report.problems.append("fold error: %s" % exc)
        return report
    for char_id, name in characters.items():
        state = states.get(char_id)
        if state is None or state.snapshot is None:
            report.problems.append(
                "character %r (%s) has no build snapshot"
                % (char_id, name))
    for event in events:
        if event["type"] not in store.EVENT_TYPES:
            report.problems.append(
                "event %d: unknown type %r" % (event["id"], event["type"]))
        try:
            model.season_key(event["season"])
        except model.ModelError as exc:
            report.problems.append("event %d: %s" % (event["id"], exc))
    return report


def audit_files(events: list[dict], files: list[Path],
                names: dict[str, str] | None = None) -> AuditReport:
    """Block agreement: every block matches the fold's rendering."""
    report = AuditReport()
    try:
        states = model.fold(events)
    except model.ModelError as exc:
        report.problems.append("fold error: %s" % exc)
        return report
    for path in files:
        if not path.exists():
            report.problems.append("file %s does not exist" % path)
            continue
        text = path.read_text(encoding="utf-8")
        try:
            blocks = render.find_blocks(text)
        except ValueError as exc:
            report.problems.append("%s: %s" % (path, exc))
            continue
        for block in blocks:
            kind, actor = block["kind"], block["actor"] or ""
            if kind == "dashboard":
                # The season cursor lives in the block: if the ledger
                # has moved past what it shows, it is stale.
                try:
                    season = model.current_season(events)
                except model.ModelError as exc:
                    # A bad stamp somewhere in the ledger; the per-event
                    # check in audit_ledger names the culprit.
                    report.problems.append(
                        "%s: dashboard cannot derive the season: %s"
                        % (path, exc))
                    continue
                expected = render.render_dashboard(
                    states, season, names)
                actual = block["content"].rstrip("\n")
                if actual == expected:
                    report.blocks_ok += 1
                else:
                    report.problems.append(
                        "%s: dashboard block is stale -- the ledger "
                        "disagrees (season or balances moved)" % path)
                continue
            if kind not in render.SECTIONS:
                report.problems.append(
                    "%s: block kind %r is not a section the ledger renders"
                    % (path, kind))
                continue
            state = states.get(actor)
            if state is None:
                report.problems.append(
                    "%s: block (%s, %r) has no ledger state"
                    % (path, kind, actor))
                continue
            expected = render.render_section(state, kind)
            actual = block["content"].rstrip("\n")
            if actual == expected:
                report.blocks_ok += 1
            else:
                report.problems.append(
                    "%s: block (%s, %r) is stale -- the ledger disagrees"
                    % (path, kind, actor))
    return report


def run_audit(events: list[dict], characters: dict[str, str],
              files: list[Path],
              names: dict[str, str] | None = None) -> AuditReport:
    report = audit_ledger(events, characters)
    file_report = audit_files(events, files, names)
    report.problems.extend(file_report.problems)
    report.blocks_ok += file_report.blocks_ok
    return report
