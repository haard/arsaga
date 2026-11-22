"""State derivation: fold the ledger into current mechanical state.

Nothing here is stored. Every score and balance is computed by folding
the event log; the build snapshot sets the base pools and every later
event accumulates on top (README.md, "Design principles").

Mistaken events are not edited out: a ``reverse`` event marks its
target, and the fold skips it.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import rules
from .store import LedgerError


@dataclass
class ActorState:
    actor: str
    name: str | None = None
    snapshot: dict | None = None
    abilities: dict[str, int] = field(default_factory=dict)   # XP pools
    arts: dict[str, int] = field(default_factory=dict)         # XP pools
    spells: list[dict] = field(default_factory=list)
    vis: dict[str, int] = field(default_factory=dict)
    purse: dict[str, int] = field(default_factory=dict)
    inventory: dict[str, int] = field(default_factory=dict)
    confidence: int = 0
    warping: int = 0                                          # points pool
    reputations: dict[str, dict] = field(default_factory=dict)
    # {"Name (Group)": {"score": int, "points": int}} -- two grammars:
    # a GENERAL reputation banks its points per RAW, read against the
    # ability-style next cost (a raise spends the cost from the bank),
    # and House Acclaim's points hold the SPREAD total, read against
    # the cumulative ladder below. Either way the score is an explicit
    # fact, never derived from the pool: the CLI lands raises -- at
    # once per RAW, or when the news has spread under the optional
    # reputation drip (saga.md; ledger.toml [houserules]).
    notes: dict[str, str] = field(default_factory=dict)
    aging: list[dict] = field(default_factory=list)
    might_max: int = 0    # Might score; 0 = no Might (humans)
    might_pool: int = 0    # current Might points


class ModelError(Exception):
    """The ledger is internally inconsistent; nothing was changed."""


def _fold_snapshot(state: ActorState, payload: dict) -> None:
    if state.snapshot is not None:
        raise ModelError(
            "%s already has a build snapshot; reverse it first (event ids: %s)"
            % (state.actor, state.snapshot))
    state.snapshot = payload
    state.name = payload["name"]
    for name, entry in payload.get("abilities", {}).items():
        cost = rules.ability_cost_to(entry["score"])
        step = rules.increment_to(entry["score"], rules.ability_cost_to)
        if entry["xp"] >= step:
            raise ModelError(
                "abilities[%s]: xp %d is ambiguous at score %d "
                "(next raise costs %d) -- lower the xp or raise the score"
                % (name, entry["xp"], entry["score"], step))
        state.abilities[name] = cost + entry["xp"]
    for name, entry in payload.get("arts", {}).items():
        cost = rules.art_cost_to(entry["score"])
        step = rules.increment_to(entry["score"], rules.art_cost_to)
        if entry["xp"] >= step:
            raise ModelError(
                "arts[%s]: xp %d is ambiguous at score %d "
                "(next raise costs %d)" % (name, entry["xp"], entry["score"], step))
        state.arts[name] = cost + entry["xp"]
    state.spells.extend(payload.get("spells", []))
    for art, pawns in payload.get("vis", {}).items():
        state.vis[art] = state.vis.get(art, 0) + pawns
    for denom, amount in payload.get("purse", {}).items():
        state.purse[denom] = state.purse.get(denom, 0) + amount
    for item, qty in payload.get("inventory", {}).items():
        state.inventory[item] = state.inventory.get(item, 0) + qty
    state.confidence += payload.get("confidence", 0)
    state.warping += payload.get("warping", 0)
    might = payload.get("might")
    if might:
        state.might_max = might["max"]
        state.might_pool = might["pool"]
    for rep, entry in payload.get("reputations", {}).items():
        if isinstance(entry, int):
            entry = {"score": entry, "points": 0}
        state.reputations[rep] = {
            "score": entry["score"], "points": entry["points"]}


def fold(events: list[dict]) -> dict[str, ActorState]:
    """Fold events (ledger order) into per-actor state."""
    reversed_ids = {e["payload"]["event_id"] for e in events
                     if e["type"] == "reverse"}
    states: dict[str, ActorState] = {}
    for event in events:
        if event["id"] in reversed_ids:
            continue
        actor = event["actor"]
        if actor == "ledger":
            continue
        state = states.setdefault(actor, ActorState(actor=actor))
        payload = event["payload"]
        type_ = event["type"]
        if type_ == "reverse":
            continue
        if type_ == "build_snapshot":
            _fold_snapshot(state, payload)
        elif type_ == "award_xp":
            target = state.abilities if payload["target"] == "ability" else state.arts
            target[payload["name"]] = target.get(payload["name"], 0) + payload["amount"]
        elif type_ == "learn_spell":
            state.spells.append(payload)
        elif type_ == "spell_forget":
            keep = [sp for sp in state.spells
                    if sp.get("name") != payload["name"]]
            if len(keep) == len(state.spells):
                raise ModelError("spell_forget: %s does not know %r"
                                 % (actor, payload["name"]))
            state.spells = keep
        elif type_ == "vis_gain":
            state.vis[payload["art"]] = state.vis.get(payload["art"], 0) + payload["pawns"]
        elif type_ == "vis_spend":
            state.vis[payload["art"]] = state.vis.get(payload["art"], 0) - payload["pawns"]
        elif type_ == "purse_credit":
            d = payload["denomination"]
            state.purse[d] = state.purse.get(d, 0) + payload["amount"]
        elif type_ == "purse_debit":
            d = payload["denomination"]
            state.purse[d] = state.purse.get(d, 0) - payload["amount"]
        elif type_ == "item_gain":
            state.inventory[payload["item"]] = (
                state.inventory.get(payload["item"], 0) + payload["quantity"])
        elif type_ == "item_lose":
            state.inventory[payload["item"]] = (
                state.inventory.get(payload["item"], 0) - payload["quantity"])
        elif type_ == "confidence_gain":
            state.confidence += payload["points"]
        elif type_ == "confidence_spend":
            state.confidence -= payload["points"]
        elif type_ == "warping_gain":
            state.warping += payload["points"]
        elif type_ == "might_spend":
            state.might_pool -= payload["points"]
        elif type_ == "might_recover":
            state.might_pool += payload["points"]
        elif type_ == "aging_roll":
            state.aging.append({"season": event["season"], **payload})
        elif type_ == "reputation_gain":
            key = "%s (%s)" % (payload["name"], payload["group"])
            rep = state.reputations.setdefault(key, {"score": 0, "points": 0})
            rep["points"] += payload["points"]
            if "score" in payload:
                # The drip lands: the score is set explicitly.
                rep["score"] = payload["score"]
        elif type_ == "note_set":
            state.notes[payload["key"]] = payload["text"]
        else:
            raise ModelError("fold does not know event type %r" % type_)

    for state in states.values():
        for pool_name, pool in (("vis", state.vis), ("purse", state.purse),
                                ("inventory", state.inventory)):
            negative = {k: v for k, v in pool.items() if v < 0}
            if negative:
                raise ModelError(
                    "%s: negative %s balance %r -- the ledger spends more "
                    "than it holds" % (state.actor, pool_name, negative))
        if state.confidence < 0:
            raise ModelError("%s: negative confidence pool" % state.actor)
        if state.might_pool < 0:
            raise ModelError("%s: negative Might pool" % state.actor)
        if state.might_pool > state.might_max:
            raise ModelError("%s: Might pool %d over max %d"
                             % (state.actor, state.might_pool, state.might_max))
        if state.warping > 0 and state.might_max > 0:
            raise ModelError(
                "%s: a creature with Might is absolutely immune to warping"
                " (rules/10-long-term-events.md)" % state.actor)
    return states


def check_spend(state: ActorState, type_: str, payload: dict) -> None:
    """Reject a spend event at write time if the balance cannot cover it."""
    if type_ == "vis_spend":
        held = state.vis.get(payload["art"], 0)
        if held < payload["pawns"]:
            raise LedgerError(
                "%s holds %d pawns of %s; cannot spend %d"
                % (state.actor, held, payload["art"], payload["pawns"]))
    elif type_ == "purse_debit":
        held = state.purse.get(payload["denomination"], 0)
        if held < payload["amount"]:
            raise LedgerError(
                "%s holds %d %s; cannot debit %d"
                % (state.actor, held, payload["denomination"], payload["amount"]))
    elif type_ == "confidence_spend":
        if state.confidence < payload["points"]:
            raise LedgerError(
                "%s holds %d confidence points; cannot spend %d"
                % (state.actor, state.confidence, payload["points"]))
    elif type_ == "item_lose":
        held = state.inventory.get(payload["item"], 0)
        if held < payload["quantity"]:
            raise LedgerError(
                "%s holds %d x %s; cannot lose %d"
                % (state.actor, held, payload["item"], payload["quantity"]))
    elif type_ == "might_spend":
        if state.might_pool < payload["points"]:
            raise LedgerError(
                "%s holds %d Might points; cannot spend %d"
                % (state.actor, state.might_pool, payload["points"]))
    elif type_ == "might_recover":
        room = state.might_max - state.might_pool
        if room < payload["points"]:
            raise LedgerError(
                "%s has room for %d Might points; cannot recover %d"
                % (state.actor, room, payload["points"]))
    elif type_ == "warping_gain":
        if state.might_max > 0:
            raise LedgerError(
                "%s: a creature with Might is absolutely immune to warping"
                " (rules/10-long-term-events.md)" % state.actor)


def ability_progress(state: ActorState, name: str) -> rules.Progress:
    return rules.progress_from_pool(
        state.abilities.get(name, 0), rules.ability_cost_to)


def art_progress(state: ActorState, name: str) -> rules.Progress:
    return rules.progress_from_pool(state.arts.get(name, 0), rules.art_cost_to)


def warping_progress(state: ActorState) -> rules.Progress:
    return rules.progress_from_pool(state.warping, rules.warping_cost_to)


# House Acclaim spreads on its own ladder (saga.md, "The House
# Acclaim drip"): the spread total is read against the cumulative
# thresholds 5/15/30/50 (boukoloi/daduchos/cannophori/dendrophori),
# never against an ability-style incremental cost.
ACCLAIM_THRESHOLDS = (5, 15, 30, 50)


def is_acclaim(name: str) -> bool:
    return name.startswith("House Acclaim")


def reputation_display(name: str, rep: dict) -> str:
    """The one-line progress a reputation shows in show and render.

    General reputations: points are the bank since the last scored
    raise, against the ability-style next cost. House Acclaim:
    points are the spread total, against the cumulative ladder.
    """
    score, points = rep["score"], rep["points"]
    if is_acclaim(name):
        if score < len(ACCLAIM_THRESHOLDS):
            return "%d (%d/%d toward %d)" % (
                score, points, ACCLAIM_THRESHOLDS[score], score + 1)
        return "%d (%d spread -- the ladder's ceiling)" % (score, points)
    return "%d (%d/%d toward %d)" % (score, points, (score + 1) * 5,
                                     score + 1)


def near_completion(state: ActorState) -> list[str]:
    """Rows at least halfway to their next raise -- the "toward" lines.

    Abilities and arts only: reputations hold explicit scores under
    the drip rule, so they have no derived progress to be near.
    """
    out = []
    for pools, progress in ((state.abilities, ability_progress),
                            (state.arts, art_progress)):
        for name in sorted(pools):
            prog = progress(state, name)
            if prog.within and prog.within * 2 >= prog.needed:
                out.append("%s %s" % (name, prog))
    return out


# ---------------------------------------------------------------------------
# Seasons (the ledger's ordering of time)
# ---------------------------------------------------------------------------

SEASON_ORDER = {"Spring": 0, "Summer": 1, "Autumn": 2, "Fall": 2, "Winter": 3}


def season_key(season: str) -> tuple[int, int]:
    """Sort key for an in-game season stamp, e.g. ``Winter 1230-31``.

    The year is the stamp's first number: Winter 1230-31 is the
    winter that follows Autumn 1230, and Spring 1231 follows it.
    """
    words = season.split()
    if not words:
        raise ModelError("empty season stamp")
    name = words[0].capitalize()
    if name not in SEASON_ORDER:
        raise ModelError(
            "unknown season %r (want Spring/Summer/Autumn/Winter)" % season)
    year = None
    for token in words[1:]:
        head = token.split("-")[0]
        if head.isdigit():
            year = int(head)
            break
    if year is None:
        raise ModelError("no year in season stamp %r" % season)
    return (year, SEASON_ORDER[name])


def current_season(events: list[dict]) -> str | None:
    """The season cursor: the ledger's latest season stamp.

    Derived, never stored (README.md, "Context control"): the game's
    current season is whatever the newest stamp says it is. A
    backfill stamped with an older season cannot move the cursor.
    """
    best = None
    best_key = None
    for event in events:
        key = (season_key(event["season"]), event["id"])
        if best_key is None or key > best_key:
            best_key = key
            best = event["season"]
    return best
