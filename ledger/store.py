"""The append-only event ledger: SQLite storage and payload validation.

The ledger is the only write path and the only source of truth for
mechanical state (README.md, "Design principles"). Events are appended, never
edited or deleted; mistakes are fixed with a ``reverse`` event, which
the fold skips.

Event payloads are validated at append time: an invalid event never
enters the ledger. Unknown event types are rejected loudly.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id      INTEGER PRIMARY KEY,
    ts      TEXT NOT NULL,
    season  TEXT NOT NULL,
    session INTEGER,
    type    TEXT NOT NULL,
    actor   TEXT NOT NULL,
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS rolls (
    id          INTEGER PRIMARY KEY,
    ts          TEXT NOT NULL,
    season      TEXT NOT NULL,
    session     INTEGER,
    actor       TEXT NOT NULL DEFAULT '',
    kind        TEXT NOT NULL,
    botch_dice  INTEGER NOT NULL DEFAULT 0,
    secret      INTEGER NOT NULL DEFAULT 0,
    value       INTEGER NOT NULL DEFAULT 0,
    botched     INTEGER NOT NULL DEFAULT 0,
    botch_count INTEGER NOT NULL DEFAULT 0,
    purpose     TEXT NOT NULL,
    lines       TEXT NOT NULL
);
"""

# The event vocabulary (README.md). Hard to change; chosen carefully.
EVENT_TYPES = {
    "build_snapshot",
    "award_xp",
    "learn_spell",
    "spell_forget",
    "vis_gain",
    "vis_spend",
    "purse_credit",
    "purse_debit",
    "item_gain",
    "item_lose",
    "confidence_gain",
    "confidence_spend",
    "warping_gain",
    "might_spend",
    "might_recover",
    "aging_roll",
    "reputation_gain",
    "note_set",
    "reverse",
}


class LedgerError(Exception):
    """An event failed validation; nothing was appended."""


def _need(payload: dict, field: str, type_: type, *more: type):
    if field not in payload:
        raise LedgerError("%s: missing field %r" % (field, field))
    value = payload[field]
    if not isinstance(value, type_) or (more and not isinstance(value, more)):
        raise LedgerError("%s: must be %s, got %r" % (
            field, type_.__name__, value))
    return value


def _need_pos(payload: dict, field: str) -> int:
    value = _need(payload, field, int)
    if value <= 0:
        raise LedgerError("%s: must be positive, got %d" % (field, value))
    return value


def _need_str(payload: dict, field: str, allow_empty: bool = False) -> str:
    value = _need(payload, field, str)
    if not allow_empty and not value.strip():
        raise LedgerError("%s: must not be empty" % field)
    return value


def _opt(payload: dict, field: str, default):
    return payload.get(field, default)


def _need_int_range(payload: dict, field: str, lo: int, hi: int) -> int:
    value = _need(payload, field, int)
    if not lo <= value <= hi:
        raise LedgerError("%s: must be %d..%d, got %d" % (field, lo, hi, value))
    return value


def validate(type_: str, payload: dict) -> dict:
    """Validate and normalize an event payload; raise LedgerError if bad.

    Returns a new dict with only the fields the event type owns.
    """
    if not isinstance(payload, dict):
        raise LedgerError("payload must be a JSON object")
    if type_ not in EVENT_TYPES:
        raise LedgerError("unknown event type %r" % type_)

    if type_ == "build_snapshot":
        out = {"name": _need_str(payload, "name")}
        for section in ("characteristics", "virtues", "flaws"):
            value = payload.get(section)
            if value is not None and not isinstance(value, dict if section == "characteristics" else list):
                raise LedgerError("%s: wrong shape" % section)
            out[section] = value
        for section in ("abilities", "arts"):
            entries = payload.get(section) or {}
            if not isinstance(entries, dict):
                raise LedgerError("%s: must be an object" % section)
            checked = {}
            for name, entry in entries.items():
                _need_str({"name": name}, "name")
                if isinstance(entry, int):
                    score, xp_within = entry, 0
                elif isinstance(entry, dict):
                    score = _need(entry, "score", int)
                    xp_within = _opt(entry, "xp", 0)
                    if not isinstance(xp_within, int) or xp_within < 0:
                        raise LedgerError("xp: must be a non-negative int")
                else:
                    raise LedgerError("%s[%s]: score int or {score, xp}" % (section, name))
                if score < 0:
                    raise LedgerError("%s[%s]: score must be >= 0" % (section, name))
                checked[name] = {"score": score, "xp": xp_within}
            out[section] = checked
        spells = payload.get("spells") or []
        if not isinstance(spells, list):
            raise LedgerError("spells: must be a list")
        out["spells"] = spells
        for section, cast in (("vis", int), ("inventory", int)):
            entries = payload.get(section) or {}
            if not isinstance(entries, dict):
                raise LedgerError("%s: must be an object" % section)
            out[section] = {str(k): v for k, v in entries.items()}
        purse = payload.get("purse") or {}
        if not isinstance(purse, dict):
            raise LedgerError("purse: must be an object")
        out["purse"] = {str(k): v for k, v in purse.items()}
        might = payload.get("might")
        if might is not None:
            if not isinstance(might, dict):
                raise LedgerError("might: must be {max, pool}")
            might_max = _need(might, "max", int)
            might_pool = _opt(might, "pool", might_max)
            if not isinstance(might_pool, int) or not 0 <= might_pool <= might_max:
                raise LedgerError("might: pool must be 0..max")
            out["might"] = {"max": might_max, "pool": might_pool}
        for field in ("confidence", "warping"):
            value = _opt(payload, field, 0)
            if not isinstance(value, int) or value < 0:
                raise LedgerError("%s: must be a non-negative int" % field)
            out[field] = value
        reputations = payload.get("reputations") or {}
        if not isinstance(reputations, dict):
            raise LedgerError("reputations: must be an object")
        checked_reps = {}
        for name, entry in reputations.items():
            if isinstance(entry, int):
                score, points = entry, 0
            elif isinstance(entry, dict):
                score = _need(entry, "score", int)
                points = _opt(entry, "points", 0)
                if not isinstance(points, int) or points < 0:
                    raise LedgerError("points: must be a non-negative int")
            else:
                raise LedgerError("reputations[%s]: score int or {score, points}"
                                  % name)
            if score < 0:
                raise LedgerError("reputations[%s]: score must be >= 0" % name)
            checked_reps[str(name)] = {"score": score, "points": points}
        out["reputations"] = checked_reps
        return out

    if type_ == "award_xp":
        target = _need_str(payload, "target")
        if target not in ("ability", "art"):
            raise LedgerError("target: must be 'ability' or 'art', got %r" % target)
        return {
            "target": target,
            "name": _need_str(payload, "name"),
            "amount": _need_pos(payload, "amount"),
            "source": _opt(payload, "source", "other"),
            "reason": _opt(payload, "reason", ""),
        }

    if type_ == "learn_spell":
        return {
            "name": _need_str(payload, "name"),
            "technique": _need_str(payload, "technique"),
            "form": _need_str(payload, "form"),
            "level": _need_pos(payload, "level"),
            "source": _opt(payload, "source", "other"),
            "note": _opt(payload, "note", ""),
        }

    if type_ == "spell_forget":
        # Removes a known spell by name: a correction (forget, then
        # learn it right) or a lawful re-evaluation of an unplayed build.
        return {
            "name": _need_str(payload, "name"),
            "reason": _opt(payload, "reason", ""),
        }

    if type_ in ("vis_gain", "vis_spend"):
        out = {"art": _need_str(payload, "art"), "pawns": _need_pos(payload, "pawns")}
        if type_ == "vis_gain":
            out["origin"] = _opt(payload, "origin", "")
        else:
            out["purpose"] = _opt(payload, "purpose", "")
        return out

    if type_ in ("purse_credit", "purse_debit"):
        return {
            "amount": _need_pos(payload, "amount"),
            "denomination": _need_str(payload, "denomination"),
            "counterparty": _opt(payload, "counterparty", ""),
            "reason": _opt(payload, "reason", ""),
        }

    if type_ in ("item_gain", "item_lose"):
        return {
            "item": _need_str(payload, "item"),
            "quantity": _opt(payload, "quantity", 1),
            "location": _opt(payload, "location", ""),
            "value": _opt(payload, "value", ""),
            "note": _opt(payload, "note", ""),
        }

    if type_ in ("confidence_gain", "confidence_spend"):
        return {"points": _need_pos(payload, "points"), "reason": _opt(payload, "reason", "")}

    if type_ == "warping_gain":
        return {"points": _need_pos(payload, "points"), "cause": _need_str(payload, "cause")}

    if type_ in ("might_spend", "might_recover"):
        return {"points": _need_pos(payload, "points"), "reason": _need_str(payload, "reason")}

    if type_ == "aging_roll":
        effects = payload.get("effects") or {}
        if not isinstance(effects, dict):
            raise LedgerError("effects: must be an object")
        return {
            "year": _need_pos(payload, "year"),
            "die": _need_int_range(payload, "die", 0, 9),
            "modifiers": _opt(payload, "modifiers", 0),
            "ritual": bool(_opt(payload, "ritual", False)),
            "effects": effects,
        }

    if type_ == "reputation_gain":
        points = _need(payload, "points", int)
        if points == 0:
            raise LedgerError("points: must not be zero")
        out = {
            "name": _need_str(payload, "name"),
            "group": _need_str(payload, "group"),
            "points": points,
            "reason": _opt(payload, "reason", ""),
        }
        if "score" in payload:
            # The drip rule lands: the score is an explicit fact.
            score = _need(payload, "score", int)
            if score < 0:
                raise LedgerError("score: must be >= 0")
            out["score"] = score
        return out

    if type_ == "note_set":
        return {
            "target": _need_str(payload, "target"),
            "key": _need_str(payload, "key"),
            "text": _need(payload, "text", str),
        }

    if type_ == "reverse":
        target = _need_pos(payload, "event_id")
        return {"event_id": target, "reason": _need_str(payload, "reason")}

    raise LedgerError("unknown event type %r" % type_)  # unreachable


def open_db(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    return conn


def append(conn: sqlite3.Connection, season: str, session: int | None,
           type_: str, actor: str, payload: dict) -> int:
    """Validate and append one event; returns the event id."""
    if not isinstance(season, str) or not season.strip():
        raise LedgerError("season must be a non-empty string")
    if session is not None and not isinstance(session, int):
        raise LedgerError("session must be an int or omitted")
    if not isinstance(actor, str) or not actor.strip():
        raise LedgerError("actor must be a non-empty string")
    normalized = validate(type_, payload)
    cur = conn.execute(
        "INSERT INTO events (ts, season, session, type, actor, payload)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (datetime.now(timezone.utc).isoformat(timespec="seconds"),
         season, session, type_, actor,
         json.dumps(normalized, ensure_ascii=False, sort_keys=True)),
    )
    conn.commit()
    return cur.lastrowid


def read_events(conn: sqlite3.Connection, actor: str | None = None,
                season: str | None = None, type_: str | None = None,
                limit: int | None = None) -> list[dict]:
    """Read events (oldest first), with optional filters."""
    sql = "SELECT id, ts, season, session, type, actor, payload FROM events"
    where, params = [], []
    if actor is not None:
        where.append("actor = ?")
        params.append(actor)
    if season is not None:
        where.append("season = ?")
        params.append(season)
    if type_ is not None:
        where.append("type = ?")
        params.append(type_)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id"
    rows = conn.execute(sql, params).fetchall()
    events = [
        {"id": r[0], "ts": r[1], "season": r[2], "session": r[3],
         "type": r[4], "actor": r[5], "payload": json.loads(r[6])}
        for r in rows
    ]
    if limit is not None and limit >= 0:
        events = events[-limit:] if limit else []
    return events


# ---------------------------------------------------------------------------
# The dice log (a sibling of the event ledger, not part of it: rolls
# are a record, never state. Every cast is logged here, open and
# sealed alike; sealed results are a display concern, not a storage one.
# ---------------------------------------------------------------------------

def append_roll(conn: sqlite3.Connection, season: str, session: int | None,
                actor: str, kind: str, botch_dice: int, secret: bool,
                value: int, botched: bool, botch_count: int,
                purpose: str, lines: list[str]) -> int:
    """Append one die roll to the rolls log; returns the roll id."""
    if kind not in ("simple", "stress"):
        raise LedgerError("kind must be 'simple' or 'stress'")
    if not isinstance(purpose, str) or not purpose.strip():
        raise LedgerError("purpose must be a non-empty string")
    cur = conn.execute(
        "INSERT INTO rolls (ts, season, session, actor, kind, botch_dice,"
        " secret, value, botched, botch_count, purpose, lines)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (datetime.now(timezone.utc).isoformat(timespec="seconds"),
         season, session, actor, kind, botch_dice, int(secret),
         value, int(botched), botch_count, purpose,
         json.dumps(lines, ensure_ascii=False)),
    )
    conn.commit()
    return cur.lastrowid


def read_rolls(conn: sqlite3.Connection, actor: str | None = None,
               season: str | None = None, limit: int | None = None
               ) -> list[dict]:
    """Read rolls (oldest first), with optional filters."""
    sql = ("SELECT id, ts, season, session, actor, kind, botch_dice,"
           " secret, value, botched, botch_count, purpose, lines"
           " FROM rolls")
    where, params = [], []
    if actor is not None:
        where.append("actor = ?")
        params.append(actor)
    if season is not None:
        where.append("season = ?")
        params.append(season)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id"
    rolls = [
        {"id": r[0], "ts": r[1], "season": r[2], "session": r[3],
         "actor": r[4], "kind": r[5], "botch_dice": r[6],
         "secret": bool(r[7]), "value": r[8], "botched": bool(r[9]),
         "botch_count": r[10], "purpose": r[11],
         "lines": json.loads(r[12])}
        for r in conn.execute(sql, params).fetchall()
    ]
    if limit is not None and limit >= 0:
        rolls = rolls[-limit:] if limit else []
    return rolls


def reverse(conn: sqlite3.Connection, event_id: int, season: str,
            session: int | None, reason: str) -> int:
    """Reverse an event by appending a compensating ``reverse`` event.

    The reversed event stays in the ledger; the fold skips it.
    """
    row = conn.execute(
        "SELECT id FROM events WHERE id = ?", (event_id,)).fetchone()
    if row is None:
        raise LedgerError("event %d does not exist" % event_id)
    already = conn.execute(
        "SELECT COUNT(*) FROM events WHERE type = 'reverse'"
        " AND json_extract(payload, '$.event_id') = ?",
        (event_id,)).fetchone()[0]
    if already:
        raise LedgerError("event %d is already reversed" % event_id)
    return append(conn, season, session, "reverse", "ledger",
                  {"event_id": event_id, "reason": reason})
