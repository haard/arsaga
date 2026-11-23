"""Pure Ars Magica 5th Edition mechanics.

Every constant and behavior is traceable to the saga's rules corpus:

- Die mechanics: rules/ref/die-rolls.md (excerpts of rules/01-introduction.md,
  "Die Rolls")
- Combat: rules/ref/combat.md and rules/ref/wounds-fatigue.md (excerpts
  of rules/11-obstacles.md)
- Ability and Art XP costs: rules/10-long-term-events.md, "Using
  Experience Points" and its "Advancement Tables" (also
  rules/ref/advancement.md): an Ability raises at
  (current score + 1) x 5 XP, an Art at (Art + 1) XP
- Warping: rules/10-long-term-events.md, "Warping Points and Score" --
  increased like an Ability, from Warping Points, at five times the
  new score

No I/O, no saga facts. Pure functions only.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Advancement costs
# ---------------------------------------------------------------------------

def ability_cost_to(score: int) -> int:
    """Total XP to raise an Ability from 0 to ``score``.

    Each raise from s to s+1 costs (s+1) x 5 XP, so the cumulative cost
    is 5 * s * (s + 1) / 2. Matches the reference table (score 3 -> 30,
    score 15 -> 600, score 20 -> 1050).
    """
    if score < 0:
        raise ValueError("score must be >= 0")
    return 5 * score * (score + 1) // 2


def art_cost_to(score: int) -> int:
    """Total XP to raise an Art from 0 to ``score``.

    Each raise from s to s+1 costs (s+1) XP, so the cumulative cost is
    s * (s + 1) / 2. Matches the reference table (score 3 -> 6,
    score 15 -> 120, score 20 -> 210).
    """
    if score < 0:
        raise ValueError("score must be >= 0")
    return score * (score + 1) // 2


def warping_cost_to(score: int) -> int:
    """Warping Points needed to reach Warping Score ``score``.

    rules/10-long-term-events.md: "increased like an Ability, but by
    Warping Points" -- five times the new score per raise. Matches the
    table (score 1 -> 5, 2 -> 15, 3 -> 30, 4 -> 50, 5 -> 75).
    """
    return ability_cost_to(score)


def increment_to(score: int, cost_to) -> int:
    """Cost of the single raise from ``score`` to ``score + 1``."""
    return cost_to(score + 1) - cost_to(score)


def score_from_pool(pool: int, cost_to) -> int:
    """The score a pool of XP/points buys, given a cumulative-cost function.

    The score is never stored; it is always derived from the pool.
    """
    if pool < 0:
        raise ValueError("pool must be >= 0")
    score = 0
    while cost_to(score + 1) <= pool:
        score += 1
    return score


@dataclass
class Progress:
    score: int
    within: int          # points into the current score
    needed: int          # points needed for the next raise
    pool: int

    def __str__(self) -> str:
        """House notation: ``4 (7/25 toward 5)``."""
        return "%d (%d/%d toward %d)" % (
            self.score, self.within, self.needed, self.score + 1)


def progress_from_pool(pool: int, cost_to) -> Progress:
    if pool < 0:
        raise ValueError("pool must be >= 0")
    score = score_from_pool(pool, cost_to)
    within = pool - cost_to(score)
    needed = increment_to(score, cost_to)
    return Progress(score, within, needed, pool)


# ---------------------------------------------------------------------------
# Combat (rules/ref/combat.md, excerpted from rules/11-obstacles.md)
# ---------------------------------------------------------------------------

WOUND_PENALTIES = {"Light": -1, "Medium": -3, "Heavy": -5}
# "Incapacitated: the character may not undertake any actions"
# (rules/ref/wounds-fatigue.md, Wound Table) -- no numeric penalty.


def wound_band(damage_through: int, size: int) -> str:
    """Wound severity from damage through soak, by the target's Size.

    rules/ref/combat.md, Damage Table: at Size 0 the bands are Light
    1-5, Medium 6-10, Heavy 11-15, Incapacitating 16-20, Dead 21+;
    "each further +1 size adds +1 to each wound range." So every band
    is ``5 + size`` points wide (the "for every 5 + size points" line
    confirms the width), floored at one point for Size -4 or less
    (that row: 1 / 2 / 3 / 4 / 5+). Verified against every row of the
    table and both worked exchanges in rules/11-obstacles.md.
    """
    if damage_through <= 0:
        return "None"
    width = max(1, 5 + size)
    band = (damage_through - 1) // width + 1
    return ("Light", "Medium", "Heavy", "Incapacitating", "Dead")[
        min(band, 5) - 1]


def wound_penalty(wounds: list[str]) -> int:
    """Total wound penalty for the wounds a character holds.

    rules/ref/wounds-fatigue.md, Wound Table: Light -1, Medium -3,
    Heavy -5, no limit on the total. Soak is not an action and never
    takes the Wound Penalty -- enforced structurally by ``soak_total``
    taking no penalty argument at all.
    """
    return sum(WOUND_PENALTIES.get(w, 0) for w in wounds)


def soak_total(stamina: int, armor: int = 0, form_bonus: int = 0) -> int:
    """Soak Total: Stamina + Armor Protection (+ Form Bonus, for magi).

    rules/ref/combat.md. STATIC in combat: the defender's Soak Total
    is subtracted from the Damage Total with no die and no wound or
    fatigue penalty. The "Soak Total + Stress Die" line belongs to
    spell damage only (rules/ref/combat.md, "Spell Damage") -- it is
    not applied here.
    """
    return stamina + armor + form_bonus


def combat_total(base: int, roll: int | None = None,
                 botched: bool = False) -> int:
    """A rolled combat total: base + stress die result.

    rules/ref/combat.md, "Combat Botches": a botch reduces the total
    to zero -- unless the base is already negative, in which case the
    botch adds zero and leaves the full negative value.
    """
    if botched:
        return min(0, base)
    return base + (roll if roll is not None else 0)


@dataclass
class ExchangeResult:
    lines: list[str] = field(default_factory=list)
    attack_total: int = 0
    defense_total: int = 0
    advantage: int = 0
    damage_total: int = 0
    through: int = 0
    wound: str = ""


def resolve_exchange(attack_base: int,
                     attack_roll: int | None = None,
                     attack_botched: bool = False,
                     defense_base: int = 0,
                     defense_roll: int | None = None,
                     defense_botched: bool = False,
                     damage_base: int = 0,
                     soak: int = 0,
                     size: int = 0,
                     attacker: str = "",
                     defender: str = "") -> ExchangeResult:
    """One combat exchange, stated or resolved.

    With no ``attack_roll`` the exchange is only STATED -- the totals
    and bands the table will see, before any die is cast. The dice
    stay in ``cast`` (the roller of record); the caller re-runs with
    the rolled values once the player has called for them.

    Resolution (rules/ref/combat.md, "Combat Sequence"): Attack Total
    vs Defense Total; the excess is the Attack Advantage; Damage Total
    is damage base (Strength + weapon modifier) + advantage; subtract
    the Soak Total; the wound comes from the Damage Table by Size.
    A miss does no damage "no matter how high your Damage Total".
    """
    def who(noun: str, name: str) -> str:
        return "%s (%s)" % (noun, name) if name else noun

    result = ExchangeResult()
    if attack_roll is None and not attack_botched:
        result.lines.append(
            "Exchange stated -- %s vs %s:"
            % (who("attack", attacker) or "attack",
               who("defense", defender) or "defense"))
        result.lines.append("  Attack Total:  %d + stress die" % attack_base)
        result.lines.append("  Defense Total: %d + stress die" % defense_base)
        result.lines.append("  Damage Total:  %d + Attack Advantage"
                            % damage_base)
        result.lines.append("  Soak Total:   %d (static)" % soak)
        result.lines.append("  Size:         %+d" % size)
        result.lines.append(
            "  roll with `ledger cast`, then re-run with"
            " --attack-roll/--defense-roll")
        return result

    result.attack_total = combat_total(attack_base, attack_roll,
                                       attack_botched)
    result.defense_total = combat_total(defense_base, defense_roll,
                                        defense_botched)
    result.advantage = result.attack_total - result.defense_total
    atk_bits = "%d" % attack_base if attack_roll is None else \
        "%d + %d" % (attack_base, attack_roll)
    result.lines.append("Attack Total %d (%s)%s" % (
        result.attack_total, atk_bits, " -- botched" if attack_botched
        else ""))
    result.lines.append("Defense Total %d%s" % (
        result.defense_total, " -- botched" if defense_botched else ""))
    if result.advantage <= 0:
        result.wound = "None"
        result.lines.append(
            "Attack Advantage %d -- miss, no damage" % result.advantage)
        return result
    result.lines.append("Attack Advantage %d" % result.advantage)
    result.damage_total = damage_base + result.advantage
    result.through = result.damage_total - soak
    result.wound = wound_band(result.through, size)
    result.lines.append("Damage Total %d (%d + %d) vs Soak %d"
                        % (result.damage_total, damage_base,
                           result.advantage, soak))
    penalty = WOUND_PENALTIES.get(result.wound)
    if result.wound == "None":
        result.lines.append("%d through -- no wound" % result.through)
    elif penalty is not None:
        result.lines.append("%d through -- %s wound (penalty %d)"
                            % (result.through, result.wound, penalty))
    elif result.wound == "Incapacitating":
        result.lines.append("%d through -- Incapacitating wound"
                            " (no actions possible)" % result.through)
    else:
        result.lines.append("%d through -- dead" % result.through)
    return result


def resolve_spell_damage(spell_damage: int,
                         damage_roll: int | None = None,
                         soak: int = 0,
                         soak_roll: int | None = None,
                         size: int = 0,
                         attacker: str = "",
                         defender: str = "") -> ExchangeResult:
    """Spell damage, stated or resolved.

    rules/11-obstacles.md, "Spell Damage": "Spells list their damage
    as '+X'. This means roll a stress die and add X to calculate the
    Damage Total. The target's Soak Total + Stress Die is then
    subtracted from this to determine the wounds suffered. When a
    spell is aimed, an Attack Advantage is calculated, but it does not
    affect the damage dealt." So there is no Attack Advantage term; an
    aimed spell's hit or miss is decided before this is called. Magic
    Resistance and Penetration are also settled first.

    With neither roll given, the damage is only STATED. Both dice are
    cast with ``ledger cast --type stress`` and passed in.
    """
    def who(noun: str, name: str) -> str:
        return "%s (%s)" % (noun, name) if name else noun

    result = ExchangeResult()
    if damage_roll is None and soak_roll is None:
        result.lines.append("Spell damage stated -- %s vs %s:"
                            % (who("spell", attacker),
                               who("soak", defender)))
        result.lines.append("  Damage Total: %+d + stress die"
                            % spell_damage)
        result.lines.append("  Soak Total:   %d + stress die" % soak)
        result.lines.append("  Size:         %+d" % size)
        result.lines.append(
            "  roll both with `ledger cast --type stress`, then re-run"
            " with --damage-roll/--soak-roll")
        return result
    if damage_roll is None or soak_roll is None:
        raise ValueError("spell damage needs both --damage-roll and"
                         " --soak-roll (or neither, to state it)")
    result.damage_total = spell_damage + damage_roll
    soak_total_rolled = soak + soak_roll
    result.through = result.damage_total - soak_total_rolled
    result.wound = wound_band(result.through, size)
    result.lines.append("Damage Total %d (%+d + %d) vs Soak %d (%d + %d)"
                        % (result.damage_total, spell_damage, damage_roll,
                           soak_total_rolled, soak, soak_roll))
    penalty = WOUND_PENALTIES.get(result.wound)
    if result.wound == "None":
        result.lines.append("%d through -- no wound" % result.through)
    elif penalty is not None:
        result.lines.append("%d through -- %s wound (penalty %d)"
                            % (result.through, result.wound, penalty))
    elif result.wound == "Incapacitating":
        result.lines.append("%d through -- Incapacitating wound"
                            " (no actions possible)" % result.through)
    else:
        result.lines.append("%d through -- dead" % result.through)
    return result


# ---------------------------------------------------------------------------
# Dice (rules/ref/die-rolls.md)
# ---------------------------------------------------------------------------

@dataclass
class CastResult:
    lines: list[str] = field(default_factory=list)
    value: int = 0
    botched: bool = False
    botch_count: int = 0   # zero botch dice showing zero


def roll_simple(rng: random.Random) -> int:
    """Simple die: a ten-sided die where zero counts as ten."""
    d = rng.randrange(10)
    return 10 if d == 0 else d


def roll_stress(rng: random.Random, botch_dice: int = 0) -> CastResult:
    """Stress die per rules/ref/die-rolls.md.

    - 2-9: face value.
    - 1: re-roll and double; further ones double again; zeros count as
      ten on re-rolls.
    - 0: check for a botch with ``botch_dice`` dice; any zero botches;
      no zeroes means the die roll is simply 0. With no botch dice the
      roll cannot botch.
    """
    if botch_dice < 0:
        raise ValueError("botch_dice must be >= 0")
    result = CastResult()
    first = rng.randrange(10)
    if first == 0:
        result.lines.append("stress die: 0")
        if botch_dice > 0:
            botches = [rng.randrange(10) for _ in range(botch_dice)]
            result.lines.append("botch dice: " + ", ".join(str(d) for d in botches))
            result.botch_count = botches.count(0)
            if result.botch_count > 0:
                result.lines.append("botched: %d" % result.botch_count)
                result.botched = True
                return result
        result.lines.append("result 0")
        return result
    if first != 1:
        result.lines.append("stress die: %d" % first)
        result.lines.append("result %d" % first)
        result.value = first
        return result
    # A roll of one doubles the next roll; further ones double again.
    multiplier = 1
    result.lines.append("stress die: 1")
    while True:
        reroll = rng.randrange(10)
        value = 10 if reroll == 0 else reroll
        multiplier *= 2
        result.value = value * multiplier
        result.lines.append("re-roll: %d" % value)
        if reroll != 1:
            break
    result.lines.append("result %d" % result.value)
    return result
