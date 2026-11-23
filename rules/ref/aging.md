Ars Magica text, (c) Trident, Inc. d/b/a Atlas Games, used under CC BY-SA 4.0.
Excerpted for quick reference from rules/10-long-term-events.md ("Aging", "Warping"), by tools/build_ref_cards.py. The chapter files are the source of truth; read them for full context and nuance.

# Aging, Decrepitude & Warping

## Aging

Characters begin aging in the Winter after they turn 35. Every year, a character must roll on the aging table.

**AGING TOTAL: Stress die (no botch) + age/10 (round up)**<br>
**– Living Conditions modifier**<br>
**– Longevity Ritual modifier**

As a high roll generally indicates more serious effects of age, a high Longevity Ritual modifier and a high Living Conditions modifier both indicate longer life.

A Longevity Ritual is effective until the character suffers a crisis. When the crisis occurs, the ritual assures that the character survives, but its power is spent, and the focal ritual must be performed again (see [page 261](../08-laboratory.md#page-261)).

A character under the influence of a Longevity Ritual should roll on the table no matter what his age, but treats all rolls of 10 or more as rolls of 9 until he reaches the age of 35. His apparent age may be younger than his actual age, but he is at no risk of actually aging before any other characters. At the player's and storyguide's discretion, this may also apply to characters with modifiers to the aging roll from other sources.

**Apparent age increases:** Particularly low rolls on the table mean that the character appears no older. Otherwise, the character's apparent age increases by one year. The modifier to rolls depends on the character's actual, not apparent, age.

**Aging points:** Aging points are accumulated in each Characteristic. Once a character has a number of Aging Points greater than the absolute value of the Characteristic, the Characteristic drops by one point and all Aging Points are lost.

| Living Conditions                              | Modifier |
| ---------------------------------------------- | -------- |
| Wealthy, or healthy location                   | +2       |
| Typical Summer or Autumn covenant (magus)      | +2       |
| Typical Summer or Autumn covenant (mundane)    | +1       |
| Typical Spring or Winter covenant (magus)      | +1       |
| Average peasant                                | 0        |
| Live in a leper colony*                        | –1       |
| Work in a bad air trade*                       | –1       |
| Work in a mine*                                | –1       |
| Poor, or unhealthy location; typical town*     | –2       |
| Leper*                                         | –2       |

\* Modifiers marked with an asterisk are cumulative with each other.

<!-- p. 392 --><a id="page-392"></a>

| Aging Roll | Result                                                                                                         |
| ---------- | -------------------------------------------------------------------------------------------------------------- |
| 2 or less  | No apparent aging                                                                                              |
| 3 or more  | Apparent age increases by one year                                                                             |
| 10–12      | 1 Aging Point in any Characteristic                                                                            |
| 13         | Gain sufficient Aging Points (in any Characteristics) to reach the next level in Decrepitude, and Crisis       |
| 14         | 1 Aging Point in Qik                                                                                           |
| 15         | 1 Aging Point in Sta                                                                                           |
| 16         | 1 Aging Point in Per                                                                                           |
| 17         | 1 Aging Point in Prs                                                                                           |
| 18         | 1 Aging Point in Str and Sta                                                                                   |
| 19         | 1 Aging Point in Dex and Qik                                                                                   |
| 20         | 1 Aging Point in Com and Prs                                                                                   |
| 21         | 1 Aging Point in Int and Per                                                                                   |
| 22+        | Gain sufficient Aging Points (in any Characteristics) to reach the next level in Decrepitude, and Crisis       |

Thus, a character with a Communication of +2 drops to +1 in the year when he gains his third Aging Point in that Characteristic. A character with a Stamina of –3 drops to –4 in the year when he gains his fourth Aging Point in that Characteristic.

If an Aging Point 'in any Characteristic' is gained, the player may choose the Characteristic.

**Decrepitude:** Every Aging Point also counts as an experience point towards Decrepitude, which increases as an Ability. Thus, a character who has gained seventeen Aging Points has a Decrepitude score of 2. Characters with a Decrepitude score of 4 are extremely frail, and must roll on the Crisis Table if they undertake stressful activities, such as long journeys, or any combat. Characters with a Decrepitude score of 5 are bedridden and will die within a few months at most. They cannot be saved by mortal intervention.

**Crisis:** Increase the character's Decrepitude first, and then roll on the Crisis Table.

**CRISIS TOTAL: Simple die + age/10 (round up) + Decrepitude Score**

| Crisis Roll | Result                                                                                         |
| ----------- | ---------------------------------------------------------------------------------------------- |
| 8 or less   | Bedridden for a week                                                                           |
| 9–14        | Bedridden for a month.                                                                         |
| 15          | **Minor illness**. Stamina stress roll against an Ease Factor of 3 or CrCo20 to survive.       |
| 16          | **Serious illness**. Stamina stress roll against an Ease Factor of 6 or CrCo25 to survive.     |
| 17          | **Major illness**. Stamina stress roll against an Ease Factor of 9 or CrCo30 to survive.       |
| 18          | **Critical illness**. Stamina stress roll against an Ease Factor of 12 or CrCo35 to survive.   |
| 19+         | **Terminal illness**. CrCo40 required to survive.                                              |

Medical attention may help someone through a crisis. An Int + Medicine roll against an Ease Factor of 6 allows the character to add the attendant's Medicine score to the roll to survive the crisis. Only one doctor may usefully attend a patient, and if the doctor botches the character must subtract 3 from the survival roll.

Virtues that affect aging rolls do not affect crisis survival rolls.

Creo Corpus magic can postpone a crisis, or resolve it if cast as a Momentary Ritual. The level of spell required depends on the severity of the crisis, as noted on the table. Note that the magic required to resolve a crisis that is major or worse is powerful enough to cause warping.

A character who survives a crisis, even through magic, needs the rest of the season to recover fully, and thus cannot undertake any other activities.

## Warping

Warping is the side effect of living in a strong supernatural aura, or being subject to supernatural effects over a long period of time. Every character has a Warping Score, which is increased like an Ability, but by Warping Points rather than experience points. To increase the Warping Score by one point, a character needs five times the new score extra Warping Points. Thus, to increase from a Warping Score of 2 to one of 3, a character must gain 15 Warping Points.

Warping Points can be gained from exposure to any of the supernatural realms, Divine, Faerie, Infernal, or Magic. The points are not distinguished based on their source.

> ### Warping Points and Score
>
> | Warping Score    | Warping Points to Reach | Warping Points to Increase To    |
> | ---------------- | ----------------------- | -------------------------------- |
> | 1                | 5                       | 5                                |
> | 2                | 15                      | 10                               |
> | 3                | 30                      | 15                               |
> | 4                | 50                      | 20                               |
> | 5                | 75                      | 25                               |
> |                  | and so on…              |                                  |

> ### Warping and Non-Humans
>
> Other mundane creatures and things are also warped by mystical effects. However, keeping track of the Warping Scores of every table in the covenant is unlikely to be fun. Instead, the storyguide should just describe interesting effects, as required. The rules for humans give an idea as to when the effects should be visible, and as to how serious they should be.
>
> Creatures with a Might score are absolutely immune to warping. They are already fully part of one of the supernatural realms.

### Gaining Warping Points

There are four main sources of Warping Points:

1. Living in a strong (6 or higher) supernatural aura.
2. Being affected by a powerful supernatural effect, unless you created the effect, or it was designed especially for you.
3. Being continuously under the influence of a supernatural effect, whether powerful or not.
4. Botching a roll to use a supernatural ability.

Note that these are separate sources of Warping Points. Thus, if a magus designs a powerful supernatural effect, such as a Longevity Ritual, for himself, he doesn't gain Warping Points for being under a powerful supernatural effect, but he does gain them from being under a continuous supernatural effect.

All sources of Warping Points stack. A character continuously affected by a strong supernatural effect that wasn't designed for him and that he didn't cast gains Warping Points both from being affected by a strong supernatural effect, and for being continuously under the influence of a supernatural effect.

<!-- p. 390 --><a id="page-390"></a>

#### Living in Strong Auras

Auras of over five points have an effect on anyone living within them, reflected in gaining Warping Points. The number of points gained depends on the strength of the aura and the length of time spent there.

A character is 'always within' an aura if she lives, works, and sleeps there. Occasional visits outside the aura do not matter. 'Half time within' applies to someone who sleeps in the aura but works elsewhere, or vice-versa. It also covers someone who spends two weeks constantly in an aura, and two weeks outside. 'Frequent visits' means that the character spends about a quarter of her time in the aura.

This time refers to the total length of time spent in an aura, even if there are several different auras involved. Time spent in higher auras may be treated as time in a lower aura if this increases the number of Warping Points gained. For example, a character who spends half her time in a level 6 aura, with frequent visits to level 7 and 8 auras, should gain one Warping Point per year, because she is always in an aura of at least level 6.

| Aura Strength | Always Within | Half time Within | Frequent Visits |
| ------------- | ------------- | ---------------- | --------------- |
| 6             | 1/year        | None             | None            |
| 7             | 1/year        | 1/2 years        | None            |
| 8             | 2/year        | 1/year           | None            |
| 9             | 1/season      | 2/year           | 1/year          |
| 10            | 1/month       | 1/season         | 2/year          |

Characters with supernatural abilities arising from the same realm as the aura (for example, Hermetic magi in a Magical aura) do not gain Warping Points from living in the aura. They may gain them from other sources.

#### Powerful Supernatural Effects

Anyone subjected to a powerful supernatural effect gains a Warping Point, unless they themselves were responsible for the effect or it was specifically and carefully designed to work on them. 'Powerful effect' is subjective, but any Hermetic spell of sixth magnitude or higher counts. Designing an effect for a particular target requires, in Hermetic terms, that a special version of a Formulaic spell be invented. The spell has its effect on anyone, but only the designated target, and the caster, do not suffer Warping unless the effect is also continuous. Hermetic Longevity Rituals are always designed for a specific target. If the effect is continuous, a Warping Point is gained when it begins and every season thereafter. Ritual effects with Momentary duration are not continuous, but do grant a Warping Point when first applied if they are neither cast by the target nor specifically designed for the target.

#### Constant Supernatural Effects

A character who is constantly under the influence of one or more active supernatural effects gains one Warping Point per year for each effect. The strength of the effect is irrelevant, as is the caster, and whether or not the effect was designed specifically for a certain person.

A character is only under the influence of an effect if she is affected directly and personally. Thus, a character enchanted to fly at all times is under the influence of an effect, but a character living in a flying castle need not be; the castle is directly affected by the magic.

Wards are active mystical effects as long as they are protecting someone. Two notable exceptions are Parma Magica and the Aegis of the Hearth, which are based on the same breakthrough by Bonisagus.

Effects with Momentary duration are not continuing effects. A Hermetic Longevity Ritual is, and thus grants one Warping Point per year as a continuing supernatural effect even though it does not grant any Warping Points as a powerful supernatural effect.

The binding between a Hermetic magus and his familiar or Talisman does not grant Warping Points, nor do any powers enchanted into the bond.

An effect which is active for half the time counts as constant for these purposes. Less than that, and it does not. Further, it also counts if the character is under the influence of some supernatural effect or other for half the time, even if the particular supernatural effect changes. A character under the effect of a different Sun Duration spell from sunrise to sunset every day for a year would gain a Warping Point.

A powerful, continuous effect that is not specifically designed for an individual grants one Warping Point when first applied, and five every year thereafter: one because it is a continuous supernatural effect and one per season (four total) because it is a continuous powerful supernatural effect.

#### Supernatural Botches

When a character botches the roll to invoke a supernatural effect (for example, a Hermetic spell or a Supernatural Ability), she gains one Warping Point for every zero on the botch dice.

<!-- p. 391 --><a id="page-391"></a>

> ### Warping Points and Constant Effects
>
> |                             | Designed For/Cast By Subject | Not Designed For or Cast By Subject |
> | --------------------------- | ---------------------------- | ----------------------------------- |
> | Brief Effect, Low Power     | 0                            | 0                                   |
> | Brief Effect, High Power    | 0                            | 1                                   |
> | Constant Effect, Low Power  | 1/year                       | 1/year                              |
> | Constant Effect, High Power | 1/year                       | 1 when cast, +1/year, +1/season     |

### Effects of Warping

The effects of warping depend on a character's Warping Score, the nature of the character, and the source of the warping.

Hermetic magi are made more prone to Wizard's Twilight by their Warping Score. This replaces the normal effects.

Mundane characters gain a Minor Flaw when they reach a Warping Score of one. Note that most inhabitants of Mythic Europe have no Warping Points at all, because they live in a low aura and have never been the subject of a supernatural effect. Even those who have been affected by a powerful supernatural effect once only have one Warping Point, not enough for a Minor Flaw.

This Minor Flaw should reflect the predominant source of the Warping Points. If they are mainly due to an aura, the Minor Flaw will reflect the aura, and most characters will get the same Minor Flaw. If they are mainly due to magical effects, they will reflect the effect. For example, a character who has been repeatedly healed with powerful magic might gain a stigmatic wound, which neither hurts nor causes damage, but looks and feels real.

When the Warping Score reaches 3, the character gains a second Minor Flaw.

At a Warping Score of 5, the character gains a supernatural Minor Virtue attuned to the primary source of Warping Points. This stops any further gain of points from living in a strong aura of the same type as the Minor Virtue.

At a Warping Score of 6, and every point thereafter, the character gains a Major Flaw appropriate to the main sources of the warping.
