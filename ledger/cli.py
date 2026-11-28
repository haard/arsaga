"""CLI: python3 -m ledger <command> --help

The ledger is written only through these commands. State is always
computed, never hand-edited (README.md).
"""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
from pathlib import Path

from . import store, model, rules

DEFAULT_CONFIG = Path("state/ledger.toml")

CONFIG_TEMPLATE = """\
# Ledger config for this saga. Hand-edited; the ledger CLI only reads it.
[saga]
name = ""

[paths]
# db = "state/ledger.db"   # default: ledger.db beside this file
# mirrors = []             # files carrying generated blocks
# dashboards = []         # files carrying the dashboard block
# sheets = []              # directories holding state sheets

[characters]
# id = "Display Name"
# One line per playable character.

[places]
# Named holding actors: covenants, houses, stations the troupe holds
# stakes at. Vis stocks, communal purses, and inventories are held per
# place. No build snapshots, no XP awards.

[houserules]
# Optional house rules (state/saga.md). Absent or false is RAW.
# reputation_drip = false   # scores held while the news spreads
# language_drip = false     # immersion XP in a living language
# vis_hunt = false          # the vis hunt (documentation only)
# study_thirds = false      # study in thirds of a season (documentation only)

[economy]
# denominations = ["pounds"]
"""


class CliError(Exception):
    """User-facing error; message prints without a traceback."""


# ---------------------------------------------------------------------------
# Saga resolution
# ---------------------------------------------------------------------------

def resolve_saga(path: Path | None) -> tuple[dict, Path, Path]:
    """Resolve (config, config_dir, db_path) from --saga or the default."""
    if path is None:
        config_path = DEFAULT_CONFIG
    elif path.is_dir():
        candidate = path / "ledger.toml"
        if not candidate.exists():
            candidate = path / "state" / "ledger.toml"
        config_path = candidate
    else:
        config_path = path
    if not config_path.exists():
        raise CliError(
            "no ledger config at %s (run `python3 -m ledger init` first)"
            % config_path)
    with open(config_path, "rb") as fh:
        config = tomllib.load(fh)
    db_path = Path(config.get("paths", {}).get(
        "db", config_path.parent / "ledger.db"))
    return config, config_path.parent, db_path


def open_ledger(db_path: Path):
    if not db_path.exists():
        raise CliError(
            "no ledger at %s (run `python3 -m ledger init` first)" % db_path)
    return store.open_db(db_path)


# ---------------------------------------------------------------------------
# Command helpers
# ---------------------------------------------------------------------------

def _event_common(args) -> tuple[str, int | None]:
    season = getattr(args, "season", None)
    if not season or not season.strip():
        raise CliError("--season is required (e.g. --season 'Spring 1230')")
    session = getattr(args, "session", None)
    return season, session


def _append_checked(conn, season, session, type_, actor, payload) -> int:
    """Append only if the current state allows it.

    A build snapshot is checked against an existing snapshot; XP awards
    require a snapshot (the base the awards accumulate on); spends are
    checked against balances.
    """
    fold_types = ("build_snapshot", "award_xp", "vis_spend", "purse_debit",
                  "confidence_spend", "item_lose",
                  "might_spend", "might_recover", "warping_gain")
    if type_ not in fold_types:
        return store.append(conn, season, session, type_, actor, payload)
    states = model.fold(store.read_events(conn))
    if type_ == "build_snapshot":
        if actor in states and states[actor].snapshot is not None:
            raise CliError(
                "%r already has a build snapshot; reverse it first" % actor)
    elif type_ == "award_xp":
        if actor not in states or states[actor].snapshot is None:
            raise CliError(
                "%r has no build snapshot; load one before awarding XP"
                % actor)
    else:
        if actor not in states:
            raise CliError("no state for %r -- snapshot it first" % actor)
        model.check_spend(states[actor], type_, payload)
    return store.append(conn, season, session, type_, actor, payload)


def _warn_roster(config: dict, actor: str) -> None:
    """Characters and places are both lawful actors; anything else warns."""
    known = set(config.get("characters", {})) | set(config.get("places", {}))
    if actor not in known:
        print("warning: %r is not in the config's characters or places"
              % actor, file=sys.stderr)


def _require_character(config: dict, actor: str) -> None:
    """Snapshots and XP awards are for characters, never for places."""
    if actor in config.get("places", {}):
        raise CliError(
            "%r is a place; places hold vis, purses, and inventory, "
            "but take no build snapshot and no XP" % actor)


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def cmd_init(args) -> None:
    config_path = args.saga or DEFAULT_CONFIG
    if args.saga and args.saga.is_dir():
        candidate = args.saga / "ledger.toml"
        if not candidate.exists():
            candidate = args.saga / "state" / "ledger.toml"
        config_path = candidate
    config_path = Path(config_path)
    if config_path.exists():
        print("config exists at %s, keeping it" % config_path)
    else:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(CONFIG_TEMPLATE, encoding="utf-8")
        print("wrote %s" % config_path)
    _, _, db_path = resolve_saga(config_path if args.saga else None)
    conn = store.open_db(db_path)
    conn.close()
    print("ledger ready at %s" % db_path)


def cmd_roster(args) -> None:
    config, _, db_path = resolve_saga(args.saga)
    characters = config.get("characters", {})
    places = config.get("places", {})
    conn = open_ledger(db_path)
    actors = {e["actor"] for e in store.read_events(conn)}
    conn.close()
    if not characters and not places and not actors:
        print("(empty roster; add characters and places to the config)")
        return
    if characters:
        print("Characters:")
        for char_id, name in characters.items():
            print("  %-14s %s" % (char_id, name))
    if places:
        print("Places:")
        for place_id, name in places.items():
            print("  %-14s %s" % (place_id, name))
    configured = set(characters) | set(places)
    for actor in sorted(actors - configured - {"ledger"}):
        print("  %-14s (in ledger, not in config)" % actor)


# ---------------------------------------------------------------------------
# Optional house rules (state/saga.md; the switches live in ledger.toml)
# ---------------------------------------------------------------------------

HOUSE_RULES = {
    "reputation_drip": "the reputation drip: Reputation scores are held"
                       " while the news spreads; raises land with"
                       " `reputation --raise`",
    "language_drip": "the language drip: immersion XP in a living"
                     " language (+2 full, +1 partial, to score 3) beside"
                     " the season's other source",
    "vis_hunt": "the vis hunt: a season seeking vis in the wilds"
                " (saga.md; no ledger checks)",
    "study_thirds": "study in thirds of a season: study and training"
                    " counted by the third, XP proportional, summed and"
                    " rounded at the close (saga.md; no ledger checks)",
}

LANGUAGE_DRIP_SOURCE = "language-drip"
LANGUAGE_DRIP_CAP = 3          # the drip stops at this score
LANGUAGE_DRIP_MAX = 2          # full immersion, per season


def houserule(config: dict, name: str) -> bool:
    """True when the optional house rule is switched on in ledger.toml.

    Absent or false is RAW. Only a literal ``true`` switches a rule on.
    """
    return config.get("houserules", {}).get(name) is True


def active_houserules(config: dict) -> list[str]:
    return [name for name in HOUSE_RULES if houserule(config, name)]


def houserule_problems(config: dict) -> list[str]:
    """Switches in [houserules] that silently read as RAW: names the
    ledger does not know (a typo), and values other than true/false."""
    problems = []
    for name, value in config.get("houserules", {}).items():
        if name not in HOUSE_RULES:
            problems.append("unknown house rule %r (known: %s) -- read as RAW"
                            % (name, ", ".join(HOUSE_RULES)))
        elif not isinstance(value, bool):
            problems.append("house rule %s = %r is not true/false -- read as"
                            " RAW" % (name, value))
    return problems


def _check_language_drip(config, conn, actor, season, name, amount) -> None:
    """The language drip's limits (saga.md, "The language drip")."""
    if not houserule(config, "language_drip"):
        raise CliError(
            "--source %s needs the language drip switched on"
            " ([houserules] language_drip = true in ledger.toml)"
            % LANGUAGE_DRIP_SOURCE)
    if amount > LANGUAGE_DRIP_MAX:
        raise CliError("the language drip is at most +%d XP a season"
                       " (+2 full immersion, +1 partial)"
                       % LANGUAGE_DRIP_MAX)
    events = store.read_events(conn)
    states = model.fold(events)
    state = states.get(actor)
    if state is not None:
        prog = model.ability_progress(state, name)
        if prog.score >= LANGUAGE_DRIP_CAP:
            raise CliError(
                "%s is at %d: the language drip stops at score %d; only"
                " dedicated study advances it now"
                % (name, prog.score, LANGUAGE_DRIP_CAP))
        room = rules.ability_cost_to(LANGUAGE_DRIP_CAP) - prog.pool
        if amount > room:
            raise CliError(
                "%s: +%d would carry past score %d; the drip may add at"
                " most %d" % (name, amount, LANGUAGE_DRIP_CAP, room))
    reversed_ids = {e["payload"]["event_id"] for e in events
                    if e["type"] == "reverse"}
    for event in events:
        if (event["id"] in reversed_ids or event["actor"] != actor
                or event["season"] != season):
            continue
        payload = event["payload"]
        if (event["type"] == "award_xp" and payload["target"] == "ability"
                and payload["name"] == name):
            if payload.get("source") == LANGUAGE_DRIP_SOURCE:
                raise CliError("%s already took the language drip in %s"
                               " (event %d)" % (name, season, event["id"]))
            raise CliError(
                "%s is this season's advancement source (event %d): the"
                " language drip never applies on top of it"
                % (name, event["id"]))


def cmd_snapshot(args) -> None:
    config, _, db_path = resolve_saga(args.saga)
    _require_character(config, args.char)
    _warn_roster(config, args.char)
    try:
        with open(args.file, encoding="utf-8") as fh:
            payload = json.load(fh)
    except OSError as exc:
        raise CliError("cannot read %s: %s" % (args.file, exc))
    except json.JSONDecodeError as exc:
        raise CliError("%s is not valid JSON: %s" % (args.file, exc))
    season, session = _event_common(args)
    conn = open_ledger(db_path)
    try:
        event_id = _append_checked(conn, season, session, "build_snapshot",
                                   args.char, payload)
    finally:
        conn.close()
    print("snapshot loaded: %s, event %d" % (args.char, event_id))


def cmd_award(args) -> None:
    config, _, db_path = resolve_saga(args.saga)
    _require_character(config, args.char)
    _warn_roster(config, args.char)
    season, session = _event_common(args)
    if args.ability:
        target, name, amount = ("ability",) + tuple(args.ability)
    elif args.art:
        target, name, amount = ("art",) + tuple(args.art)
    else:
        raise CliError("one of --ability or --art is required")
    if int(amount) <= 0:
        raise CliError("amount must be positive")
    conn = open_ledger(db_path)
    try:
        if args.source == LANGUAGE_DRIP_SOURCE:
            if target != "ability":
                raise CliError("the language drip applies to languages"
                               " (abilities), never to arts")
            _check_language_drip(config, conn, args.char, season, name,
                                 int(amount))
        event_id = _append_checked(conn, season, session, "award_xp",
                                   args.char, {
                                       "target": target, "name": name,
                                       "amount": int(amount),
                                       "source": args.source or "other",
                                       "reason": args.reason or "",
                                   })
        states = model.fold(store.read_events(conn))
        state = states[args.char]
        prog = (model.ability_progress(state, name) if target == "ability"
                else model.art_progress(state, name))
    finally:
        conn.close()
    print("event %d: %s %s +%s xp -> %s" % (
        event_id, args.char, name, amount, prog))


def _vis_op(args, gain: bool) -> None:
    config, _, db_path = resolve_saga(args.saga)
    _warn_roster(config, args.char)
    season, session = _event_common(args)
    type_ = "vis_gain" if gain else "vis_spend"
    payload = {"art": args.art, "pawns": args.pawns}
    if gain:
        payload["origin"] = args.origin or ""
    else:
        payload["purpose"] = args.purpose or ""
    conn = open_ledger(db_path)
    try:
        event_id = _append_checked(conn, season, session, type_,
                                   args.char, payload)
        held = model.fold(store.read_events(conn))[args.char].vis.get(args.art, 0)
    finally:
        conn.close()
    print("event %d: %s %s %d pawns of %s -> %d held"
          % (event_id, args.char, "gains" if gain else "spends",
             args.pawns, args.art, held))


def cmd_vis(args) -> None:
    _vis_op(args, gain=args.op == "gain")


def cmd_purse(args) -> None:
    config, _, db_path = resolve_saga(args.saga)
    _warn_roster(config, args.char)
    season, session = _event_common(args)
    type_ = "purse_credit" if args.op == "credit" else "purse_debit"
    conn = open_ledger(db_path)
    try:
        event_id = _append_checked(conn, season, session, type_, args.char, {
            "amount": args.amount, "denomination": args.denomination,
            "counterparty": args.counterparty or "",
            "reason": args.reason or "",
        })
        purse = model.fold(store.read_events(conn))[args.char].purse
    finally:
        conn.close()
    print("event %d: %s purse %s %d %s -> %s" % (
        event_id, args.char, args.op, args.amount, args.denomination,
        ", ".join("%d %s" % (v, k) for k, v in sorted(purse.items())) or "empty"))


def cmd_show(args) -> None:
    config, _, db_path = resolve_saga(args.saga)
    conn = open_ledger(db_path)
    events = store.read_events(conn)
    conn.close()
    states = model.fold(events)
    if args.char not in states:
        raise CliError("no state for %r" % args.char)
    state = states[args.char]
    sections = [name for name, flag in zip(
        ("abilities", "arts", "vis", "purse", "spells", "confidence",
         "warping", "inventory", "reputations", "aging"),
        (args.abilities, args.arts, args.vis, args.purse, args.spells,
         args.confidence, args.warping, args.inventory,
         args.reputations, args.aging)) if flag]
    if not sections:
        sections = ["abilities", "arts", "spells", "vis", "purse",
                    "inventory", "confidence", "warping", "might",
                    "reputations", "aging"]
    title = (config.get("characters", {}).get(args.char)
             or config.get("places", {}).get(args.char)
             or state.name or state.actor)
    if state.snapshot:
        print("%s (%s)" % (title, state.actor))
    else:
        print("%s (%s, no snapshot)" % (title, state.actor))

    def rows(header, items):
        print("\n%s:" % header)
        for label, value in items:
            print("  %-28s %s" % (label, value))

    if "abilities" in sections and state.abilities:
        rows("Abilities", sorted(
            (name, model.ability_progress(state, name))
            for name in state.abilities))
    if "arts" in sections and state.arts:
        rows("Arts", sorted(
            (name, model.art_progress(state, name)) for name in state.arts))
    if "spells" in sections and state.spells:
        print("\nSpells:")
        for spell in state.spells:
            print("  %s (%s%s %d)" % (spell.get("name", "?"),
                                       spell.get("technique", "?")[:2],
                                       spell.get("form", "?")[:2],
                                       spell.get("level", 0)))
    if "vis" in sections and state.vis:
        rows("Vis", sorted((art, "%d pawns" % p)
                           for art, p in state.vis.items()))
    if "purse" in sections and state.purse:
        rows("Purse", sorted((d, str(a)) for d, a in state.purse.items()))
    if "inventory" in sections and state.inventory:
        rows("Inventory", sorted((i, str(q)) for i, q in state.inventory.items()))
    if "confidence" in sections:
        print("\nConfidence: %d points" % state.confidence)
    if "warping" in sections and state.might_max == 0:
        # A creature with Might is absolutely immune to warping
        # (rules/10-long-term-events.md); the line is suppressed for one.
        print("\nWarping: %s" % model.warping_progress(state))
    if "might" in sections and state.might_max > 0:
        print("\nMight: %d/%d" % (state.might_pool, state.might_max))
    if "reputations" in sections and state.reputations:
        rows("Reputations", sorted(
            (name, model.reputation_display(name, rep))
            for name, rep in state.reputations.items()))
    if "aging" in sections and state.aging:
        print("\nAging rolls:")
        for roll in state.aging:
            print("  %s: die %d, modifiers %d, ritual %s"
                  % (roll.get("season", "?"), roll.get("die", 0),
                     roll.get("modifiers", 0), roll.get("ritual", False)))


def cmd_log(args) -> None:
    _, _, db_path = resolve_saga(args.saga)
    conn = open_ledger(db_path)
    events = store.read_events(conn, actor=args.char, season=args.season,
                                type_=args.type, limit=args.limit)
    conn.close()
    for e in events:
        print("%4d  %-15s %-14s %-12s %s"
              % (e["id"], e["season"], e["type"], e["actor"],
                 json.dumps(e["payload"], ensure_ascii=False)))


def cmd_reverse(args) -> None:
    _, _, db_path = resolve_saga(args.saga)
    season, session = _event_common(args)
    conn = open_ledger(db_path)
    try:
        event_id = store.reverse(conn, args.event_id, season, session,
                                  args.reason)
    finally:
        conn.close()
    print("event %d reverses event %d" % (event_id, args.event_id))


def cmd_extract(args) -> None:
    """Dry-run: parse a sheet, print the snapshot payload or the report.

    Reads only. Never writes to the ledger or the sheet.
    """
    from . import extract as extract_mod
    text = args.file.read_text(encoding="utf-8")
    actor = args.actor or args.file.stem.split("-")[0]
    result = extract_mod.extract_sheet(text, actor)
    if args.json:
        print(json.dumps(result.payload(), ensure_ascii=False,
                         indent=2, sort_keys=True))
    else:
        print(extract_mod.format_report(result))


def _collect_files(config: dict, extra: list) -> list[Path]:
    """Dashboards, mirrors, and sheets from the config, plus extras."""
    from . import render as render_mod
    paths = config.get("paths", {})
    files: list[Path] = []
    for dashboard in paths.get("dashboards", []):
        files.append(Path(dashboard))
    for mirror in paths.get("mirrors", []):
        files.append(Path(mirror))
    for sheet in paths.get("sheets", []):
        sheet_path = Path(sheet)
        if sheet_path.is_dir():
            files.extend(sorted(p for p in sheet_path.iterdir()
                                if p.suffix in (".md", ".org")))
        else:
            files.append(sheet_path)
    files.extend(extra)
    seen = set()
    unique = []
    for path in files:
        if path not in seen:
            seen.add(path)
            unique.append(path)
    return unique


def cmd_render(args) -> None:
    from . import render as render_mod
    config, _, db_path = resolve_saga(args.saga)
    files = _collect_files(config, args.file)
    conn = open_ledger(db_path)
    events = store.read_events(conn)
    conn.close()
    states = model.fold(events)
    for path in files:
        if not path.exists():
            print("error: %s does not exist" % path, file=sys.stderr)
            continue
        text = path.read_text(encoding="utf-8")
        blocks = render_mod.find_blocks(text)
        rendered = {}
        season = model.current_season(events)
        for block in blocks:
            if block["kind"] == "dashboard":
                rendered[("dashboard", block["actor"] or "")] = (
                    render_mod.render_dashboard(states, season,
                                                 _display_names(config)))
                continue
            if block["kind"] not in render_mod.SECTIONS:
                continue
            state = states.get(block["actor"] or "")
            if state is not None:
                rendered[(block["kind"], block["actor"] or "")] = (
                    render_mod.render_section(state, block["kind"]))
        if not rendered:
            print("%s: no blocks to refresh" % path)
            continue
        new_text = render_mod.apply_blocks(text, rendered)
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            print("%s: %d block(s) refreshed" % (path, len(rendered)))
        else:
            print("%s: %d block(s) already current" % (path, len(rendered)))


def cmd_audit(args) -> int:
    from . import audit as audit_mod
    config, _, db_path = resolve_saga(args.saga)
    files = _collect_files(config, args.file)
    conn = open_ledger(db_path)
    events = store.read_events(conn)
    conn.close()
    report = audit_mod.run_audit(events, config.get("characters", {}), files,
                                 _display_names(config))
    for line in report.lines():
        print(line)
    if args.strict and not report.clean:
        return 1
    return 0


def cmd_might(args) -> None:
    config, _, db_path = resolve_saga(args.saga)
    _warn_roster(config, args.actor)
    season, session = _event_common(args)
    type_ = "might_spend" if args.op == "spend" else "might_recover"
    conn = open_ledger(db_path)
    try:
        event_id = _append_checked(conn, season, session, type_,
                                   args.actor,
                                   {"points": args.points,
                                    "reason": args.reason})
        state = model.fold(store.read_events(conn))[args.actor]
    finally:
        conn.close()
    print("event %d: %s Might %s %d -> %d/%d"
          % (event_id, args.actor, args.op, args.points,
             state.might_pool, state.might_max))


def cmd_confidence(args) -> None:
    config, _, db_path = resolve_saga(args.saga)
    _warn_roster(config, args.actor)
    season, session = _event_common(args)
    type_ = "confidence_spend" if args.op == "spend" else "confidence_gain"
    conn = open_ledger(db_path)
    try:
        event_id = _append_checked(conn, season, session, type_,
                                   args.actor,
                                   {"points": args.points,
                                    "reason": args.reason})
        state = model.fold(store.read_events(conn))[args.actor]
    finally:
        conn.close()
    print("event %d: %s confidence %s %d -> %d points"
          % (event_id, args.actor, args.op, args.points,
             state.confidence))


def cmd_warping(args) -> None:
    config, _, db_path = resolve_saga(args.saga)
    _warn_roster(config, args.actor)
    season, session = _event_common(args)
    conn = open_ledger(db_path)
    try:
        event_id = _append_checked(conn, season, session, "warping_gain",
                                   args.actor,
                                   {"points": args.points,
                                    "cause": args.cause})
        state = model.fold(store.read_events(conn))[args.actor]
    finally:
        conn.close()
    print("event %d: %s warping + %d -> %d points"
          % (event_id, args.actor, args.points, state.warping))


def cmd_item(args) -> None:
    config, _, db_path = resolve_saga(args.saga)
    _warn_roster(config, args.actor)
    season, session = _event_common(args)
    type_ = "item_lose" if args.op == "lose" else "item_gain"
    conn = open_ledger(db_path)
    try:
        event_id = _append_checked(conn, season, session, type_,
                                   args.actor,
                                   {"item": args.item,
                                    "quantity": args.qty})
        state = model.fold(store.read_events(conn))[args.actor]
    finally:
        conn.close()
    held = state.inventory.get(args.item, 0)
    print("event %d: %s item %s %s x%d -> %d held"
          % (event_id, args.actor, args.op, args.item, args.qty, held))


def cmd_note(args) -> None:
    config, _, db_path = resolve_saga(args.saga)
    _warn_roster(config, args.actor)
    season, session = _event_common(args)
    key = "%s:%s" % (args.target, args.name)
    conn = open_ledger(db_path)
    try:
        event_id = _append_checked(conn, season, session, "note_set",
                                   args.actor,
                                   {"target": args.target,
                                    "key": key,
                                    "text": args.text})
        state = model.fold(store.read_events(conn))[args.actor]
    finally:
        conn.close()
    shown = state.notes.get(key, "")
    print("event %d: %s note %s -> %s"
          % (event_id, args.actor, key, shown))


def _reputation_raise_cost(rep: dict) -> int:
    """RAW: a Reputation advances like an Ability (rules/10)."""
    return (rep["score"] + 1) * 5


def cmd_reputation(args) -> None:
    """Bank Reputation points; raise the score per RAW or the drip.

    RAW (no house rule): a raise lands when the bank reaches the
    ability-style cost, and the cost leaves the bank. With the
    reputation drip on, the score HOLDS while the news spreads and
    the SG lands the raise with --raise. House Acclaim keeps its own
    cumulative ladder: its score is only ever set with --score.
    """
    config, _, db_path = resolve_saga(args.saga)
    _warn_roster(config, args.actor)
    season, session = _event_common(args)
    if args.raise_ and (args.points is not None or args.score is not None):
        raise CliError("--raise lands a banked raise; it takes no"
                       " --points or --score")
    if not args.raise_ and args.points is None:
        raise CliError("--points is required (or --raise)")
    key = "%s (%s)" % (args.name, args.group)
    acclaim = model.is_acclaim(key)
    drip = houserule(config, "reputation_drip")
    conn = open_ledger(db_path)
    lines = []
    try:
        states = model.fold(store.read_events(conn))
        before = (states[args.actor].reputations.get(key)
                  if args.actor in states else None)
        if args.raise_:
            if acclaim:
                raise CliError("House Acclaim reads its own ladder; set"
                               " the score with --points/--score")
            if before is None or before["score"] < 1:
                raise CliError("%s has no scored Reputation %s to raise"
                               % (args.actor, key))
            cost = _reputation_raise_cost(before)
            if before["points"] < cost:
                raise CliError("%s banks %d of the %d a raise to %d costs"
                               % (key, before["points"], cost,
                                  before["score"] + 1))
            event_id = _append_checked(
                conn, season, session, "reputation_gain", args.actor,
                {"name": args.name, "group": args.group, "points": -cost,
                 "score": before["score"] + 1,
                 "reason": "raise lands: %s" % args.reason})
        else:
            payload = {"name": args.name, "group": args.group,
                       "points": args.points, "reason": args.reason}
            if args.score is not None:
                payload["score"] = args.score
            elif before is None or before["score"] < 1:
                lines.append(
                    "note: %s has no score yet; a new Reputation starts at"
                    " 1 (rules/10) -- pass --score 1 when it is earned"
                    % key)
            event_id = _append_checked(conn, season, session,
                                       "reputation_gain", args.actor,
                                       payload)
            rep = model.fold(store.read_events(conn))[args.actor] \
                .reputations[key]
            while (not acclaim and rep["score"] >= 1
                   and rep["points"] >= _reputation_raise_cost(rep)):
                cost = _reputation_raise_cost(rep)
                if drip:
                    lines.append(
                        "held: the bank reaches the raise to %d (%d/%d);"
                        " the score holds until the news has spread"
                        " (saga.md, the reputation drip) -- land it with"
                        " `reputation %s --name %r --group %r --raise"
                        " --reason ...`"
                        % (rep["score"] + 1, rep["points"], cost,
                           args.actor, args.name, args.group))
                    break
                raise_id = _append_checked(
                    conn, season, session, "reputation_gain", args.actor,
                    {"name": args.name, "group": args.group,
                     "points": -cost, "score": rep["score"] + 1,
                     "reason": "raise (RAW, rules/10): the bank reaches"
                               " %d" % cost})
                lines.append("event %d: raise to %d (RAW: %d points"
                             " spent from the bank)"
                             % (raise_id, rep["score"] + 1, cost))
                rep = model.fold(store.read_events(conn))[args.actor] \
                    .reputations[key]
        state = model.fold(store.read_events(conn))[args.actor]
    finally:
        conn.close()
    print("event %d: %s reputation %s -> %s"
          % (event_id, args.actor, key,
             model.reputation_display(key, state.reputations[key])))
    for line in lines:
        print(line)


def cmd_spell(args) -> None:
    """learn / forget / correct a spell. ``correct`` is forget + learn:
    the way to fix a snapshot's spell without touching the snapshot
    (CLOSE.md, "Snapshots are cutover-only")."""
    config, _, db_path = resolve_saga(args.saga)
    _warn_roster(config, args.actor)
    season, session = _event_common(args)
    if args.op in ("learn", "correct"):
        missing = [f for f in ("technique", "form", "level")
                   if getattr(args, f) is None]
        if missing:
            raise SystemExit("spell %s: needs --%s" % (
                args.op, ", --".join(missing)))
    conn = open_ledger(db_path)
    try:
        if args.op in ("forget", "correct"):
            # Refuse before writing: a forget of an unknown spell would
            # break the fold for every later read.
            states = model.fold(store.read_events(conn))
            target = args.old_name or args.name
            spells = states[args.actor].spells if args.actor in states else []
            if not any(sp.get("name") == target for sp in spells):
                raise CliError("%r does not know %r" % (args.actor, target))
        ids = []
        if args.op in ("forget", "correct"):
            ids.append(_append_checked(
                conn, season, session, "spell_forget", args.actor,
                {"name": args.old_name or args.name,
                 "reason": args.reason}))
        if args.op in ("learn", "correct"):
            ids.append(_append_checked(
                conn, season, session, "learn_spell", args.actor,
                {"name": args.name, "technique": args.technique,
                 "form": args.form, "level": args.level,
                 "source": args.source, "note": args.reason}))
        state = model.fold(store.read_events(conn))[args.actor]
    finally:
        conn.close()
    known = [sp for sp in state.spells if sp.get("name") == args.name]
    shown = ("%s (%s%s %d)" % (args.name, known[0]["technique"][:2],
                                known[0]["form"][:2], known[0]["level"])
             if known else "%s -- not known" % args.name)
    print("event%s %s: %s spell %s -> %s" % (
        "s" if len(ids) > 1 else "", ", ".join(map(str, ids)),
        args.actor, args.op, shown))


def cmd_cast(args) -> None:
    """Roll a die. Every roll is logged; a sealed roll records the
    purpose and hides the result until the player reveals it."""
    import random
    if args.botch < 0:
        raise CliError("--botch must be >= 0")
    if args.type == "simple" and args.botch:
        raise CliError("--botch only applies to stress rolls")
    config, _, db_path = resolve_saga(args.saga)
    if args.actor:
        _warn_roster(config, args.actor)
    rng = random.SystemRandom()
    if args.type == "simple":
        value = rules.roll_simple(rng)
        result = rules.CastResult(value=value,
                                  lines=["simple die: %d" % value])
    else:
        result = rules.roll_stress(rng, botch_dice=args.botch)
    conn = open_ledger(db_path)
    try:
        season = args.season
        if not season:
            season = model.current_season(store.read_events(conn))
            if not season:
                raise CliError("--season is required (the ledger has"
                               " no season stamp yet)")
        roll_id = store.append_roll(
            conn, season, args.session, args.actor or "", args.type,
            args.botch, args.secret, result.value, result.botched,
            result.botch_count, args.purpose, result.lines)
    finally:
        conn.close()
    if args.secret:
        print("sealed roll %d: purpose recorded, result sealed" % roll_id)
        return
    for line in result.lines:
        print(line)
    print("roll %d logged (%s)" % (roll_id, season))


def cmd_rolls(args) -> None:
    """The dice log; sealed results stay hidden until --reveal."""
    _, _, db_path = resolve_saga(args.saga)
    conn = open_ledger(db_path)
    try:
        rolls = store.read_rolls(conn, actor=args.actor,
                                  season=args.season, limit=args.limit)
    finally:
        conn.close()
    for r in rolls:
        print("%4d  %-15s %-6s %-12s %-7s %s"
              % (r["id"], r["season"],
                 ("s%s" % r["session"]) if r["session"] else "-",
                 r["actor"] or "-", r["kind"], r["purpose"]))
        if r["secret"] and not args.reveal:
            print("        sealed")
        else:
            for line in r["lines"]:
                print("        %s" % line)


def cmd_exchange(args) -> None:
    """State or resolve one combat exchange.

    Stateless arithmetic over stated numbers (README.md, "Resolution"): no
    ledger, no rolls -- the dice stay in `cast`, the roller of record.
    Run once without --attack-roll to state the exchange the table
    sees; after the player calls the release, cast the dice and re-run
    with the rolled values.
    """
    if args.spell_damage is not None:
        if args.damage_base is not None or args.attack_base is not None:
            raise SystemExit("exchange: --spell-damage replaces"
                             " --attack-base/--damage-base")
        try:
            result = rules.resolve_spell_damage(
                spell_damage=args.spell_damage,
                damage_roll=args.damage_roll,
                soak=args.soak, soak_roll=args.soak_roll, size=args.size,
                attacker=args.attacker or "", defender=args.defender or "")
        except ValueError as exc:
            raise SystemExit("exchange: %s" % exc)
        for line in result.lines:
            print(line)
        return
    if args.attack_base is None or args.damage_base is None:
        raise SystemExit("exchange: --attack-base and --damage-base are"
                         " required (or use --spell-damage)")
    result = rules.resolve_exchange(
        attack_base=args.attack_base,
        attack_roll=args.attack_roll,
        attack_botched=args.attack_botched,
        defense_base=args.defense_base,
        defense_roll=args.defense_roll,
        defense_botched=args.defense_botched,
        damage_base=args.damage_base,
        soak=args.soak,
        size=args.size,
        attacker=args.attacker or "",
        defender=args.defender or "")
    for line in result.lines:
        print(line)


# ---------------------------------------------------------------------------
# Context control: brief and diff (read-side fold output, README.md "Context control")
# ---------------------------------------------------------------------------

def _display_names(config: dict) -> dict:
    names = dict(config.get("characters", {}))
    names.update(config.get("places", {}))
    return names


def _actor_order(config: dict, states: dict) -> list[str]:
    """Config order first, then any ledger-only actors, sorted."""
    names = _display_names(config)
    order = list(names)
    order.extend(sorted(set(states) - set(names)))
    return order


def format_brief(config: dict, events: list[dict],
                 actors: list[str] | None = None) -> list[str]:
    """The session-start pack: the season cursor, each actor's headline
    state, and the current season's ledger tail. Fold output only;
    nothing is stored and no file is touched."""
    states = model.fold(events)
    season = model.current_season(events)
    names = _display_names(config)
    order = _actor_order(config, states)
    if actors:
        wanted = set(actors)
        order = [a for a in order if a in wanted]
    out = ["Season: %s" % (season or "(no events)")]
    rules_on = active_houserules(config)
    if rules_on:
        out.append("House rules on: " + ", ".join(
            name.replace("_", " ") for name in rules_on))
    for problem in houserule_problems(config):
        out.append("WARNING ledger.toml [houserules]: " + problem)
    for actor in order:
        state = states.get(actor)
        if state is None:
            continue
        title = names.get(actor) or state.name or actor
        out.append("")
        out.append("%s — %s%s" % (
            actor, title, "" if state.snapshot else " (no snapshot)"))
        if state.vis:
            out.append("  vis: " + ", ".join(
                "%s %d" % (art, pawns)
                for art, pawns in sorted(state.vis.items())))
        if state.purse:
            out.append("  purse: " + ", ".join(
                "%d %s" % (amount, denom)
                for denom, amount in sorted(state.purse.items())))
        scalars = []
        if state.confidence:
            scalars.append("confidence %d" % state.confidence)
        if state.warping:
            scalars.append("warping %s" % model.warping_progress(state))
        if state.might_max:
            scalars.append("might %d/%d"
                           % (state.might_pool, state.might_max))
        if state.reputations:
            scalars.append("reputations " + ", ".join(
                "%s %d" % (name, rep["score"])
                for name, rep in sorted(state.reputations.items())))
        if scalars:
            out.append("  " + " | ".join(scalars))
        near = model.near_completion(state)
        if near:
            out.append("  toward: " + "; ".join(near))
    if season:
        tail = [e for e in events if e["season"] == season]
        out.append("")
        out.append("Ledger tail — %s (%d events):" % (season, len(tail)))
        for e in tail:
            out.append("  %4d  %-18s %-12s %s" % (
                e["id"], e["type"], e["actor"],
                json.dumps(e["payload"], ensure_ascii=False)))
    return out


def cmd_brief(args) -> None:
    config, _, db_path = resolve_saga(args.saga)
    conn = open_ledger(db_path)
    events = store.read_events(conn)
    conn.close()
    for line in format_brief(config, events, args.actor):
        print(line)


def _diff_actor(before: model.ActorState,
                after: model.ActorState) -> list[str]:
    """The lines that moved between two folds of one actor."""
    lines = []
    for pools_before, pools_after, progress in (
            (before.abilities, after.abilities, model.ability_progress),
            (before.arts, after.arts, model.art_progress)):
        for name in sorted(set(pools_before) | set(pools_after)):
            if pools_before.get(name, 0) != pools_after.get(name, 0):
                lines.append("%s: %s -> %s (%+d xp)" % (
                    name, progress(before, name), progress(after, name),
                    pools_after.get(name, 0) - pools_before.get(name, 0)))
    for label, pb, pa in (("vis", before.vis, after.vis),
                          ("purse", before.purse, after.purse),
                          ("inventory", before.inventory, after.inventory)):
        for key in sorted(set(pb) | set(pa)):
            old, new = pb.get(key, 0), pa.get(key, 0)
            if old != new:
                lines.append("%s %s: %d -> %d (%+d)" % (
                    label, key, old, new, new - old))
    if before.confidence != after.confidence:
        lines.append("confidence: %d -> %d (%+d)" % (
            before.confidence, after.confidence,
            after.confidence - before.confidence))
    if before.warping != after.warping:
        lines.append("warping: %s -> %s (%+d points)" % (
            model.warping_progress(before), model.warping_progress(after),
            after.warping - before.warping))
    if (before.might_max, before.might_pool) != (after.might_max,
                                                 after.might_pool):
        lines.append("might: %d/%d -> %d/%d" % (
            before.might_pool, before.might_max,
            after.might_pool, after.might_max))
    old_spells = {s.get("name") for s in before.spells}
    for spell in after.spells:
        if spell.get("name") not in old_spells:
            lines.append("spell: %s (%s%s %d)" % (
                spell.get("name", "?"), spell.get("technique", "?")[:2],
                spell.get("form", "?")[:2], spell.get("level", 0)))
    for name in sorted(set(before.reputations) | set(after.reputations)):
        old = before.reputations.get(name, {"score": 0, "points": 0})
        new = after.reputations.get(name, {"score": 0, "points": 0})
        if old != new:
            lines.append("reputation %s: %d (%d points) -> %d (%d points)"
                         % (name, old["score"], old["points"],
                            new["score"], new["points"]))
    if len(after.aging) > len(before.aging):
        lines.append("aging rolls: +%d"
                     % (len(after.aging) - len(before.aging)))
    return lines


def format_diff(events: list[dict], since: str,
                actors: list[str] | None = None) -> list[str]:
    """Fold the ledger twice -- stopped before ``since`` and whole --
    and report only what moved between the two states."""
    since_key = model.season_key(since)
    before_events = [e for e in events
                     if model.season_key(e["season"]) < since_key]
    window = [e for e in events
              if model.season_key(e["season"]) >= since_key]
    before = model.fold(before_events)
    after = model.fold(events)
    span = ("events %d-%d" % (window[0]["id"], window[-1]["id"])
            if window else "no events in the window")
    out = ["Diff since %s (%s)" % (since, span)]
    order = sorted(after)
    if actors:
        wanted = set(actors)
        order = [a for a in order if a in wanted]
    moved = False
    for actor in order:
        old = before.get(actor, model.ActorState(actor=actor))
        lines = _diff_actor(old, after[actor])
        if lines:
            moved = True
            out.append("")
            out.append("%s:" % actor)
            out.extend("  " + line for line in lines)
    if not moved:
        out.append("(nothing moved)")
    return out


def cmd_diff(args) -> None:
    _, _, db_path = resolve_saga(args.saga)
    conn = open_ledger(db_path)
    events = store.read_events(conn)
    conn.close()
    for line in format_diff(events, args.since, args.actor):
        print(line)


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ledger",
        description="Ars Magica 5e state ledger (see ledger/README.md)")
    parser.add_argument("--saga", type=Path, default=None,
                        help="config file or saga directory"
                             " (default: state/ledger.toml)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="write the config template and open the ledger")
    p.add_argument("--force", action="store_true",
                   help="overwrite an existing config")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("roster", help="list configured and known actors")
    p.set_defaults(func=cmd_roster)

    p = sub.add_parser("snapshot", help="load a character build snapshot")
    p.add_argument("char")
    p.add_argument("file", type=Path)
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.set_defaults(func=cmd_snapshot)

    p = sub.add_parser("award", help="award XP to an ability or art")
    p.add_argument("char")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--ability", nargs=2, metavar=("NAME", "XP"))
    group.add_argument("--art", nargs=2, metavar=("NAME", "XP"))
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.add_argument("--source", help="story/exposure/practice/teaching/"
                                    "training/book/adventure/other")
    p.add_argument("--reason", default="")
    p.set_defaults(func=cmd_award)

    p = sub.add_parser("vis", help="gain or spend vis")
    p.add_argument("char")
    p.add_argument("op", choices=("gain", "spend"))
    p.add_argument("--art", required=True)
    p.add_argument("--pawns", type=int, required=True)
    p.add_argument("--origin", help="where the vis came from (gain)")
    p.add_argument("--purpose", help="what it is spent on (spend)")
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.set_defaults(func=cmd_vis)

    p = sub.add_parser("purse", help="credit or debit the purse")
    p.add_argument("char")
    p.add_argument("op", choices=("credit", "debit"))
    p.add_argument("--amount", type=int, required=True)
    p.add_argument("--denomination", required=True)
    p.add_argument("--counterparty", default="")
    p.add_argument("--reason", default="")
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.set_defaults(func=cmd_purse)

    p = sub.add_parser("show", help="show an actor's computed state")
    p.add_argument("char")
    for flag in ("abilities", "arts", "vis", "purse", "spells",
                 "confidence", "warping", "might", "inventory",
                 "reputations", "aging"):
        p.add_argument("--" + flag, action="store_true")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser("log", help="show ledger events")
    p.add_argument("--char")
    p.add_argument("--season")
    p.add_argument("--type")
    p.add_argument("--limit", type=int, default=None,
                   help="show only the last N events")
    p.set_defaults(func=cmd_log)

    p = sub.add_parser("reverse", help="append a reversing event")
    p.add_argument("event_id", type=int)
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.add_argument("--reason", required=True)
    p.set_defaults(func=cmd_reverse)

    p = sub.add_parser("might",
                       help="spend or recover Might points")
    p.add_argument("actor")
    p.add_argument("op", choices=("spend", "recover"))
    p.add_argument("--points", type=int, required=True)
    p.add_argument("--reason", required=True,
                   help="the innate creature power used (bond powers cost"
                        " no Might, rules/08-laboratory.md), or the rest")
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.set_defaults(func=cmd_might)

    p = sub.add_parser("confidence", help="bank or spend Confidence points")
    p.add_argument("actor")
    p.add_argument("op", choices=("gain", "spend"))
    p.add_argument("--points", type=int, required=True)
    p.add_argument("--reason", required=True,
                   help="the deed that banked it, or the roll it was"
                        " spent on")
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.set_defaults(func=cmd_confidence)

    p = sub.add_parser("warping",
                       help="gain Warping Points (the drip, botches, auras)")
    p.add_argument("actor")
    p.add_argument("--points", type=int, required=True)
    p.add_argument("--cause", required=True)
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.set_defaults(func=cmd_warping)

    p = sub.add_parser("item", help="gain or lose an inventory item")
    p.add_argument("actor")
    p.add_argument("op", choices=("gain", "lose"))
    p.add_argument("--item", required=True)
    p.add_argument("--qty", type=int, default=1)
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.set_defaults(func=cmd_item)

    p = sub.add_parser("note",
                       help="set a note on a rendered row (specialties, flavor)")
    p.add_argument("actor")
    p.add_argument("--target", required=True,
                   choices=("abilities", "arts", "reputations"),
                   help="which rendered section the note hangs on")
    p.add_argument("--name", required=True,
                   help="the row's name, e.g. the ability as shown in the table")
    p.add_argument("--text", required=True,
                   help="the note text (e.g. the specialty)")
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.set_defaults(func=cmd_note)

    p = sub.add_parser("reputation",
                       help="bank Reputation points (rules/10, Changing"
                            " Reputations); raises per RAW, or held"
                            " under the reputation drip")
    p.add_argument("actor")
    p.add_argument("--name", required=True,
                   help="the content: what the Reputation is for")
    p.add_argument("--group", required=True,
                   help="the type: Local, Ecclesiastical, Hermetic")
    p.add_argument("--points", type=int,
                   help="one per noteworthy deed witnessed")
    p.add_argument("--score", type=int,
                   help="the explicit score (a new Reputation starts at 1)")
    p.add_argument("--raise", dest="raise_", action="store_true",
                   help="land a banked raise (the reputation drip: once"
                        " the news has spread); the cost leaves the bank")
    p.add_argument("--reason", required=True,
                   help="the deeds, and who witnessed them (with --raise:"
                        " where and how the news spread)")
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.set_defaults(func=cmd_reputation)

    p = sub.add_parser("spell",
                       help="learn, forget, or correct a known spell")
    p.add_argument("actor")
    p.add_argument("op", choices=("learn", "forget", "correct"))
    p.add_argument("--name", required=True)
    p.add_argument("--old-name",
                   help="correct: the name being replaced, if it changes")
    p.add_argument("--technique")
    p.add_argument("--form")
    p.add_argument("--level", type=int)
    p.add_argument("--source", default="other",
                   help="learn: lab/teaching/book/build/other")
    p.add_argument("--reason", required=True)
    p.add_argument("--season", required=True)
    p.add_argument("--session", type=int)
    p.set_defaults(func=cmd_spell)

    p = sub.add_parser("cast",
                       help="roll a die; every roll is logged,"
                            " --secret seals the result")
    p.add_argument("--type", choices=("simple", "stress"), default="stress")
    p.add_argument("--botch", type=int, default=0)
    p.add_argument("--secret", action="store_true",
                   help="log the roll but hide the result (SG-side rolls)")
    p.add_argument("--purpose", required=True,
                   help="what the roll is for — the log's story")
    p.add_argument("--actor", default=None,
                   help="who the roll concerns (optional)")
    p.add_argument("--season", default=None,
                   help="defaults to the ledger's season cursor")
    p.add_argument("--session", type=int)
    p.set_defaults(func=cmd_cast)

    p = sub.add_parser("rolls",
                       help="the dice log; sealed results hidden"
                            " until --reveal")
    p.add_argument("--actor")
    p.add_argument("--season")
    p.add_argument("--limit", type=int)
    p.add_argument("--reveal", action="store_true",
                   help="show sealed results (the player's opt-in)")
    p.set_defaults(func=cmd_rolls)

    p = sub.add_parser("exchange",
                       help="state or resolve a combat exchange"
                            " (stateless arithmetic; dice stay in cast)")
    p.add_argument("--attack-base", type=int, default=None,
                   metavar="N",
                   help="attacker's Attack Total without the die"
                        " (Dexterity + ability + weapon)")
    p.add_argument("--attack-roll", type=int, default=None,
                   metavar="N",
                   help="the cast stress-die result; absent = state only")
    p.add_argument("--attack-botched", action="store_true",
                   help="the attack roll botched (total drops to zero)")
    p.add_argument("--defense-base", type=int, default=0, metavar="N",
                   help="defender's Defense Total without the die"
                        " (0 for a target that does not defend)")
    p.add_argument("--defense-roll", type=int, default=None, metavar="N",
                   help="the cast stress-die result")
    p.add_argument("--defense-botched", action="store_true",
                   help="the defense roll botched")
    p.add_argument("--damage-base", type=int, default=None, metavar="N",
                   help="Strength + weapon damage modifier")
    p.add_argument("--spell-damage", type=int, default=None, metavar="X",
                   help="spell mode: the spell's +X (rules/11, Spell"
                        " Damage); stress die + X vs Soak + stress die,"
                        " no Attack Advantage")
    p.add_argument("--damage-roll", type=int, default=None, metavar="N",
                   help="spell mode: the cast stress die added to +X")
    p.add_argument("--soak-roll", type=int, default=None, metavar="N",
                   help="spell mode: the cast stress die added to Soak")
    p.add_argument("--soak", type=int, required=True, metavar="N",
                   help="defender's Soak Total (no penalties apply;"
                        " static in melee, + a stress die in spell mode)")
    p.add_argument("--size", type=int, required=True, metavar="N",
                   help="defender's Size (wound bands)")
    p.add_argument("--attacker", default="",
                   help="name, for the stated lines")
    p.add_argument("--defender", default="",
                   help="name, for the stated lines")
    p.set_defaults(func=cmd_exchange)

    p = sub.add_parser("brief",
                       help="the session-start pack: season, headline "
                            "state, the season's ledger tail")
    p.add_argument("--actor", action="append", default=[],
                   help="limit to this actor (repeatable)")
    p.set_defaults(func=cmd_brief)

    p = sub.add_parser("diff", help="what moved since a season")
    p.add_argument("--since", required=True, metavar="SEASON",
                   help="the first season included, e.g. 'Spring 1230'")
    p.add_argument("--actor", action="append", default=[],
                   help="limit to this actor (repeatable)")
    p.set_defaults(func=cmd_diff)

    p = sub.add_parser("extract",
                       help="dry-run: parse a sheet, print payload or report")
    p.add_argument("file", type=Path)
    p.add_argument("--actor", help="override the actor id"
                                 " (default: first stem segment)")
    p.add_argument("--json", action="store_true",
                   help="print the build-snapshot payload as JSON")
    p.set_defaults(func=cmd_extract)

    p = sub.add_parser("render",
                       help="refresh generated blocks in mirrors and sheets")
    p.add_argument("--file", type=Path, action="append", default=[],
                   help="render this file too (repeatable)")
    p.set_defaults(func=cmd_render)

    p = sub.add_parser("audit", help="recompute and check everything")
    p.add_argument("--file", type=Path, action="append", default=[],
                   help="audit this file too (repeatable)")
    p.add_argument("--strict", action="store_true",
                   help="exit nonzero on any problem")
    p.set_defaults(func=cmd_audit)

    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = args.func(args)
        return result if isinstance(result, int) else 0
    except (CliError, store.LedgerError, model.ModelError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
