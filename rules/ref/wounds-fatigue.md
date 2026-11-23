Ars Magica text, (c) Trident, Inc. d/b/a Atlas Games, used under CC BY-SA 4.0.
Excerpted for quick reference from rules/11-obstacles.md ("Encumbrance", "Fatigue", "Wounds"; "Other Perils" is omitted here), by tools/build_ref_cards.py. The chapter files are the source of truth; read them for full context and nuance.

# Wounds, Fatigue & Encumbrance

## Encumbrance

Characters who are carrying a great deal of equipment are hindered in many of their actions. This is represented by subtracting the character's Encumbrance score from the relevant rolls. Most athletic activities are penalized, as is spell casting (see [page 213](../07-hermetic-magic.md#casting-spells)), but, in combat, Attack and Defense are not, as long as the Encumbrance is largely due to weapons and armor.

Encumbrance is calculated in two stages. Heavy or bulky items have a Load value (listed in the Armor and Weapons tables on [pages 400 and 401](../11-obstacles.md#armor-table)). Add up the total Load that a character is carrying, and use it to calculate the character's Burden. Burden increases when Load reaches the level for that Burden, so that a character with a Load of 9 has a Burden of 3.

| Total Load | Burden |
| ---------- | ------ |
| 0          | 0      |
| 1          | 1      |
| 3          | 2      |
| 6          | 3      |
| 10         | 4      |
| 15         | 5      |
| 21         | 6      |
| 28         | 7      |
| 36         | 8      |
| 45         | 9      |
| 55         | 10     |

If the character's Strength is zero or negative, his Encumbrance is the same as his Burden. If the character has positive Strength, his Encumbrance is the amount by which his Burden exceeds his Strength. Thus, if a character has a Burden of 2 and a Strength of 0 or less, he has an Encumbrance of 2. If a character has a Burden of 2 and a Strength of +1, he has an Encumbrance of 1. A Burden of 2 and a Strength of +3 gives Encumbrance 0; the character does not get bonuses.

## Fatigue

Characters who exert themselves in combat and other strenuous activities can become tired and even exhausted. This is measured using Fatigue levels. Most characters have six Fatigue levels, and each is given a name. Listed in order from least fatigued to most fatigued, they are Fresh, Winded, Weary, Tired, Dazed, and Unconscious. Fatigue levels can be lost as Short-Term Fatigue or Long-Term Fatigue, but both kinds come off the same set of levels. Thus, a character who has lost one Short-Term and two Long-Term Fatigue levels is Tired, and takes a –3 penalty to all actions.

Each Fatigue level above Winded has a penalty associated with it (except for Unconscious, which is its own penalty). Fatigued characters must apply the relevant penalty to all rolls, including further Fatigue tests, but not Soak attempts. These penalties represent the effects of growing exhaustion, and are cumulative with those resulting from Wounds ([page 404](../11-obstacles.md#wounds)) The penalty for Weary is –1, for Tired –3, and for Dazed –5.

### Short-Term Fatigue

Characters are normally Fresh until they perform some strenuous action, such as engaging in combat, casting Spontaneous spells, or sprinting. Brief strenuous actions require a Fatigue roll: roll Stamina – Encumbrance on a stress die against an Ease Factor of 6. Failure means the loss of one Short-Term Fatigue level. A botch costs two. Combat and magic use have different rules for Fatigue loss that replace those given here. See [pages 213, 231](../07-hermetic-magic.md#page-213), and 397.

#### Recovery from Short-Term Fatigue

A character recovers from Fatigue one level at a time, starting with the most exhausted level. The table below is a guideline to help you determine how long it will take a character to recover. Recovery from Fatigue requires quiet rest; if the character remains active, recovery time is doubled. At the storyguide's option, fatigued characters may make a Stamina roll against an Ease Factor of 9 when they are recovering. Success allows recovery in half the normal time.

If characters take Fatigue levels above Unconscious, each additional Fatigue level adds one hour to the time required to recover to Dazed.

<!-- p. 404 --><a id="page-404"></a>

### Long-Term Fatigue

Long-Term Fatigue levels are lost from extended tiring activities, such as hiking all day under a hot sun, or running to carry a message between cities. The levels are lost automatically, and the number of levels lost is at the storyguide's discretion. These levels are only regained after a good night's rest. One night's rest removes one Long-Term Fatigue level.

If a character has lost both Long- and Short-Term Fatigue levels, the more serious levels are treated as short term. Thus, a character who climbed a wall while being chased by dogs, losing one Short-Term Fatigue level, and then was pursued all afternoon by the same dogs, losing two Long-Term Fatigue levels, would be Tired. After half an hour's rest, he would recover to Weary, but any further improvement requires a night's rest.

### Fatigue Recovery Chart

| Fatigue Level | Time to Recover to Next Lower Level                  |
| ------------- | ---------------------------------------------------- |
| Winded        | 2 minutes                                            |
| Weary         | 10 minutes                                           |
| Tired         | 30 minutes                                           |
| Dazed         | 60 minutes                                           |
| Unconscious   | 2 hours + 1 hour for every additional Fatigue level. |

## Wounds

When characters take damage from any source, they suffer wounds. The severity of the wound depends on the amount by which the Damage Total exceeds the character's Soak Total. (See [page 394](../11-obstacles.md#page-394) for how to calculate these totals in combat, and [page 407](../11-obstacles.md#page-407) for how to calculate them in other situations.)

### Wound Table

| Wound Taken   | Penalty per Wound |
| ------------- | ----------------- |
| Light         | –1                |
| Medium        | –3                |
| Heavy         | –5                |
| Incapacitated | \*                |

\*The character may not undertake any actions.

Characters may have any number of any type of wound, in any combination. The character suffers a penalty to all actions (rolls and totals) equal to the sum of all penalties due to his wounds, and the activities he can safely undertake are restricted (see Activities While Injured, below). Note that Soak is not an action, and thus does not take the Wound Penalty.

For example, a grog has taken one Heavy Wound. He has a total Wound Penalty of –5. Another grog has taken two Light Wounds and one Medium Wound. He also has a total Wound Penalty of –5, but his wounds will heal more quickly (see [page 405](../11-obstacles.md#page-405)).

### Damage Table

| Size       | Light | Medium | Heavy | Incapacitating | Dead |
| ---------- | ----- | ------ | ----- | -------------- | ---- |
| –4 or less | 1     | 2      | 3     | 4              | 5+   |
| –3         | 1–2   | 3–4    | 5–6   | 7–8           | 9+   |
| –2         | 1–3   | 4–6    | 7–9   | 10–12         | 13+  |
| –1         | 1–4   | 5–8    | 9–12  | 13–16         | 17+  |
| 0          | 1–5   | 6–10   | 11–15 | 16–20         | 21+  |
| +1         | 1–6   | 7–12   | 13–18 | 19–24         | 25+  |
| +2         | 1–7   | 8–14   | 15–21 | 22–28         | 29+  |
| +3         | 1–8   | 9–16   | 17–24 | 25–32         | 33+  |

Each further +1 size adds +1 to each wound range. For every 5 + size points by which the Damage Total exceeds the Soak Total, the wound level increases by one.

<!-- p. 405 --><a id="page-405"></a>

There is no maximum limit to a character's Wound Penalty, and characters cannot die immediately from non-fatal wounds, no matter how many there are. However, less serious wounds can worsen and become Incapacitating, and an Incapacitated character can still die (see below).

### Activities While Injured

Characters are severely limited in what they can safely do while injured. Obviously, Incapacitated characters can do nothing. Less wounded characters are also limited. Any character who does more than his injuries allow must make an immediate Recovery roll for his most serious wound. This roll can result in the wound worsening, but not in a bonus to future rolls or improvement.

Characters who are injured in a combat need not make Recovery rolls for further activities within that combat, but must make the rolls if they take excessive action afterwards.

Wound Penalty –6 or greater: The character can talk, eat, and move himself short distances given time and assistance. Productive activities (including study, Hermetic Lab work, and craft work) are impossible.

Wound Penalty –3 to –5: The character can walk, provided he is allowed to go slowly and take frequent rests. All long-distance travel rates are halved. The character may study, but his Advancement Total is halved if he is at this level of penalty for one month or more of the season. Hermetic Lab work and craft work are impossible.

Wound Penalty –1 or –2: The character can travel and study normally, but cannot undertake strenuous activities, including casting spells that cost Fatigue. Hermetic Lab work and craft work can be undertaken as normal.

### Recovering From Wounds

Players must make Recovery rolls for each wound that a character has. This roll generates a Recovery Total:

**RECOVERY TOTAL: Stamina + Medic's Chirurgy or Medicine score + Magical Aid + Stress Die**

Recovery rolls are made at intervals determined by the severity of the wound, and there are two Ease Factors. If the Recovery Total equals or exceeds the Improvement Ease Factor, the wound improves by one level, for example from Medium to Light. If it equals or exceeds the Stable Ease Factor, the character remains at the same level of wounds, and gains a +3 bonus to future rolls. These bonuses are cumulative until the wound improves or gets worse. If the Recovery Total is less than the Stable Ease Factor, the wound becomes one level worse due to infection.

Recovery rolls do not suffer from the Wound Penalty.

| Wound Level   | Interval   | Stable Ease Factor | Improvement Ease Factor |
| ------------- | ---------- | --- | --- |
| Light         | One week   | 4   | 10  |
| Medium        | One month  | 6   | 12  |
| Heavy         | One season | 9   | 15  |
| Incapacitated | See below  | —   | —   |

Characters recover from all their wounds at the same time. Thus, a character with three Light and one Medium Wounds would make three Recovery rolls every week until the Light Wounds heal, and one every month until the Medium Wound became a Light Wound, at which point he would start making rolls every week for that wound.

#### Recovery from Incapacitation

For an Incapacitated character, the outlook is grim — death could come at any time. The player must make two Recovery rolls each day (at sunrise and sunset) that the character has an Incapacitating Wound. On a roll of 0 or less, the character dies. A roll of 9+ improves all Incapacitating Wounds to Heavy Wounds, and recovery then proceeds normally. Any other roll means a somewhat worsened condition, and all subsequent Recovery rolls are made at a cumulative –1 penalty until the wounds improve or the character dies. If the character is attended by a chirurgeon or medic, a bonus equal to the relevant Ability applies.

These are standard Recovery rolls, and magic that helps normal Recovery rolls also helps these.

#### Medical Attention

As noted above, a character's recovery may be aided by medical attention. The relevant sort of attention depends on the source of the wounds. Combat wounds and similar injuries require Chirurgy, while diseases and poison require Medicine. Only one Ability can help with a given wound. An attending medic's player does not need to make any die rolls.

More detail on medicine is given in *Art and Academe*, Chapter 4.

<!-- p. 406 --><a id="page-406"></a>

#### Healing Spells

Certain Creo Corpus rituals can heal wounds immediately, without requiring a roll (see *The Chirurgeon's Healing Touch* on [page 332](../09-spells.md#the-chirurgeons-healing-touch)).

Other Creo Corpus spells provide a bonus to the Recovery roll (see *Purification of the Festering Wound* on [page 332](../09-spells.md#purification-of-the-festering-wounds)). This bonus adds to any bonus due to medical attention. These spells must be in effect for the whole of the recovery period, either because their duration exceeds the recovery period, or because they are recast. They can cause Warping (see [page 389](../10-long-term-events.md#warping)).
