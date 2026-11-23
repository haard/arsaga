Ars Magica text, (c) Trident, Inc. d/b/a Atlas Games, used under CC BY-SA 4.0.
Excerpted for quick reference from rules/07-hermetic-magic.md ("Casting Spells", "Penetration", "Magic Resistance"), by tools/build_ref_cards.py. The chapter files are the source of truth; read them for full context and nuance.

# Spellcasting

## Casting Spells

Spellcasting is based on the maga's *Casting Score*:

**CASTING SCORE: Technique + Form + Stamina – Encumbrance + Aura Modifier**

When casting a spell, success is determined from the maga's *Casting Total*. This is calculated in different ways, depending on the type of spell.

If the generation of the casting total involves rolling a stress die, a botch is normally possible. If the casting roll botches, the casting total is treated as zero, in addition to any other effects.

### Spell Basics

All Hermetic spells have a Technique, Form, and Level. The Technique and Form are determined by the kind of effect that the spell has, while the Level is determined by how powerful that effect is. Spells also have a magnitude, which is equal to the level divided by five, rounded up. These terms are discussed in more detail in the remainder of this chapter and in the introduction to the Spells chapter, [page 301](../09-spells.md#chapter-9-spells).

### Formulaic Magic

Formulaic magic is the use of spells that the maga already knows. The casting total is the casting score plus a die roll.

**FORMULAIC CASTING TOTAL: Casting Score + Die Roll**

The type of die rolled depends on the situation. If the maga is not under any pressure, it is a simple die. If she is in a stressful situation, it is a stress die. If the maga has mastered the spell, the die is always a stress die, but in a calm situation there are no botch dice, even if the maga is in a non-Magic aura (see below, [page 225](../07-hermetic-magic.md#page-225)).

If the casting total equals or exceeds the level of the spell, the spell is cast and the maga suffers no ill-effects. If the casting total falls short of the spell level by ten or less, the spell takes effect and the maga loses a Fatigue level. If the casting total falls short of the spell level by more than ten the spell fails to take effect, but the maga still loses a Fatigue level.

| Casting Total – Spell Level | Spell Cast? | Fatigue Levels Lost |
| --------------------------- | ----------- | ------------------- |
| 0 or higher                 | Yes         | 0                   |
| –1 to –10                   | Yes         | 1                   |
| –11 or lower                | No          | 1                   |

It takes only a few seconds to cast a Formulaic spell.

### Ritual Magic

Ritual spells are like Formulaic spells, but they take longer to cast, and involve both elaborate rituals and the expenditure of raw vis. It takes fifteen minutes per magnitude to cast a Ritual spell, and the maga must expend one pawn of vis per magnitude of the spell.

**RITUAL CASTING TOTAL: Casting Score + Artes Liberales + Philosophiae + Stress Die**

The more elaborate process of casting a Ritual spell allows the maga to incorporate astrological calculations and to draw on the powers of natural magic. This is reflected in the addition of the maga's Artes Liberales and Philosophiae scores to the casting total. However, a maga with no experience points in either Ability may still cast Ritual Magic.

The vis used in a Ritual spell must match either the Technique or the Form of the spell. It is possible to use both types of vis at once. In addition, the maximum number of pawns of a given type that a magus may use in spellcasting is his score in the corresponding Art.

The magnitude of Ritual spells, and the need to incorporate many elements, means that a stress die is always rolled, which normally creates the possibility of a botch. However, if the maga has mastered the spell, there are no botch dice in a calm situation, as for Formulaic spells.

See the table to determine whether the spell succeeds or not, and how many Fatigue levels are lost. Fatigue levels lost to Ritual Magic are long-term Fatigue levels, which can only be regained by a good night's sleep (see [page 404](../11-obstacles.md#long-term-fatigue)). If the maga does not have enough Fatigue levels remaining, she takes wounds as well. If she would have taken one more Fatigue level, the wound is minor, if two more, medium, if three more, heavy, and if four more, incapacitating. For example, consider a maga with two remaining Fatigue levels who is casting a level 30 Ritual spell. She generates a casting total of 22, 8 less than the spell level. The spell is cast, but the maga loses her remaining two Fatigue levels, falling unconscious, and then takes a Light wound.

| Casting Total-Spell Level   | Spell Cast? | Fatigue Levels Lost |
| --------------------------- | ----------- | ------------------- |
| 0 or higher                 | Yes         | One                 |
| –1 to –5                    | Yes         | Two                 |
| –6 to –10                   | Yes         | Three               |
| –11 to –15                  | No          | Four                |
| –16 or more                 | No          | Five                |

<!-- p. 214 --><a id="page-214"></a>

### Spontaneous Magic

Spontaneous magic involves the production of effects which do not correspond to a spell the magus knows. Magi may choose whether or not to exert themselves when casting Spontaneous magic, but this affects the casting total. If a maga exerts herself, she loses a Fatigue level immediately after the spell is cast, so that if this loss renders her unconscious the spell takes effect first. Casting fatiguing Spontaneous magic is inherently stressful, and so it always uses a stress die, with the risk of a botch, no matter how calm the environment and the maga may otherwise be.

**FATIGUING SPONTANEOUS MAGIC CASTING TOTAL: (Casting Score + Stress Die)/2**

**NON-FATIGUING SPONTANEOUS MAGIC CASTING TOTAL: Casting Score/5**

Before casting the spell, the maga must decide on the effect she is trying to create. If her final total is too low for that effect, the spell fails. The chosen effect may be open ended. For example, the maga may want to create the brightest light she can. In this case, the spell will fail if the final level cannot produce any light, but otherwise greater totals will produce brighter light.

If the maga rolls well, she may choose to increase any or all of the Range, Duration, or Target of the spell, but may not change the basic effect. If the effect was open ended, the maga may choose how much of the casting total to devote to the power of the effect, and how much to devote to Range, Duration, and Target. She may also choose to cast the spell at a lower level than her casting total, to increase its Penetration.

Modifiers from circumstances that affect the casting score are divided just like the basic casting score. Modifiers that affect the casting total are not divided.

<!-- p. 215 --><a id="page-215"></a>

### Penetration Total

The maga's casting total measures the total amount of power that she can channel to the spell. The spell's level determines how much power is needed to create the intended effect. Any excess power is used to overcome, or Penetrate, magical defenses. It is possible for the casting total to be lower than the spell level, in which case the maga has no spare energy for penetrating defenses, and even the weakest defense stops the spell.

The Penetration Total measures how effectively the spell can overcome the Magic Resistance of its targets. It is calculated in the same way for all spells.

**PENETRATION TOTAL: Casting Total + Penetration Bonus – Spell Level**

The Penetration Bonus is at least equal to the magus's score in the Penetration Ability, but may be increased in various ways; see the Penetration section on [page 219](../07-hermetic-magic.md#penetration), below. This may mean that a spell has different Penetration Totals for different targets.

The Penetration Total may be zero or negative. For example, if a magus with a Penetration Bonus of 0, because he has no score in Penetration, casts a Formulaic spell with a Casting Total 5 less than the spell's level, his Penetration Total is –5. If the Penetration is zero or negative, the spell cannot affect any target with Magic Resistance, even if the score of the Magic Resistance is 0. However, it can still affect targets with no Magic Resistance.

If the Penetration Total exceeds a target's Magic Resistance, the spell affects that target. If a spell is targeted at several individuals who have different levels of Magic Resistance, it is possible for the spell to affect some but not others.

The rules for calculating Penetration for the powers of supernatural creatures are given in the Bestiary chapter ([page 426](../13-bestiary.md#creature-powers)). The rules for the Penetration of other supernatural abilities are given on [page 412](../12-realms.md#page-412), or in the supplement with the rules for the ability; in most cases, the Penetration is the total generated for the ability plus Penetration Bonus, minus the Ease Factor for the effect.

### Concentration

A maga must concentrate in order to cast a spell. If she is distracted, she must make a concentration roll.

**CONCENTRATION ROLL: Stamina + Concentration + Stress Die**

If the concentration roll fails, the spell fails. If the spell casting roll involved a stress die, you must still roll to see whether the maga botches, and you get one extra botch die. The Ease Factor for the concentration roll depends on the distraction.

| Situation                         | Ease Factor    |
| --------------------------------- | -------------- |
| Still                             | Trivial (0)    |
| Walking                           | Simple (3)     |
| Running                           | Average (9)    |
| Dodging                           | Hard (12)      |
| Jostled                           | Average (9)    |
| Sudden noise or<br>flash of light | Average (9)    |
| Knocked Down                      | Hard (12)      |
| Damaged this round                | Very Hard (15) |

Some spells are also maintained for as long as the maga concentrates. In that case, the Ease Factors on the above table are reduced by three points each.

There are some things it is possible to do while maintaining a spell, but impossible to do while casting. These still distract magi who are concentrating on maintaining a spell, and so concentration rolls are necessary, but the Ease Factors on the following table are already correct, and should not be reduced by three points.

| Situation                               | Ease Factor                                                                                   |
| --------------------------------------- | --------------------------------------------------------------------------------------------- |
| Answering a single easy yes/no question | Hard (12)                                                                                     |
| Conversation                            | Very Hard (15)                                                                                |
| Casting another spell                   | Very Hard (15)                                                                                |
| Maintaining another spell               | Hard (12), +3 for each spell beyond the second                                                |
| Injured                                 | 3 times wound penalty to Concentration rolls<br>(this is instead of the normal penalty) |

For a continuing situation, such as injury or maintaining another spell, you must make a concentration roll every two minutes (Diameter duration). If you are undistracted, you can maintain concentration for fifteen minutes for every point you have in the Concentration Ability.

Note, if a spell is designed to let the magus do something, doing that thing does not interfere with concentrating on the spell. This applies to spells that let the magus talk to animals, plants, or water, or to spells that let the magus run very quickly.

<!-- p. 216 --><a id="page-216"></a>

## Penetration

Penetration is the ability of a spell or other magical ability to affect something that has Magic Resistance. If something has no Magic Resistance, Penetration is irrelevant. A single spell may have several targets, for example all the members of a Group. In that case, any targets without Magic Resistance are affected no matter what the Penetration of the spell, but any targets with Magic Resistance are only affected if the spell Penetrates that target's Magic Resistance.

Any character with the Penetration Ability can use sympathetic magic to increase the Penetration of her magic. The Penetration Bonus starts at one times the character's Penetration Ability, and the multiplier can be increased. This requires that the character have an Arcane Connection to the target of the magic.

| Arcane Connection        | Bonus to Multiplier |
| ------------------------ | ------------------- |
| Lasts hours or days      | +1                  |
| Lasts weeks or months    | +2                  |
| Lasts years or decades   | +3                  |
| Lasts indefinitely       | +4                  |

The same Arcane Connection can be used to both allow the use of Arcane Connection Range, and to boost Penetration. Only one Arcane Connection can be used to give a bonus to Penetration against a single target, but it is possible to use Arcane Connections on multiple targets to boost the Penetration of a single spell. The spell might then have a different Penetration against each of its targets. Note that a caster might think she has an Arcane Connection to a target, but be mistaken. In that case, the Arcane Connection does "work", but the increased Penetration is irrelevant as that individual is not targeted by the spell.

Once a character has an Arcane Connection she can use other sympathetic magic to increase the multiplier further. Any number of sympathetic connections may be used, and their bonuses stack. The following table provides some examples, but is not exhaustive. Each troupe should specify the kinds of sympathetic connection it allows, but no single connection should give a bonus of greater than +2.

<!-- p. 220 --><a id="page-220"></a>

> ### Forceless Casting
>
> A maga can deliberately ensure the Penetration Total of a spell does not exceed 0. In essence, the maga casts the spell with no more effort than is required to avoid Fatigue and opts not to use her Penetration skill. As most magi have at least a Magic Resistance of 0, she can ensure her spell will not affect them, provided she does not botch. It is not possible for a maga to choose a Penetration Total other than 0, although mystery cults may know secret techniques that permit this, and original research might also reveal a method.
>
> Forceless casting requires no particular skill or effort. It is useful in magical tournaments, or when a maga casts a spell covering a large area and wants to avoid inadvertently affecting any magi who may be within the target area.

> ### Sympathetic Connections
>
> | Sympathetic Connection                   | Bonus to Multiplier |
> | ---------------------------------------- | --------------------|
> | Caster is blood relative of target       | +1                  |
> | Signature of target                      | +1                  |
> | Target's nickname or birth name\*         | +1                  |
> | Name target uses in secret magic rituals | +1                  |
> | Target's horoscope for today\*\*           | +1                  |
> | Target's nativity horoscope\*\*\*           | +2                  |
> | Symbolic representation of target\*\*\*\*    | +2                  |
>
> \*Baptismal names cannot be used in sympathetic magic.
>
> \*\*Caster must know the target's current location, and succeed in an Int + Artes Liberales (Astronomy) roll against an Ease Factor of 9. Casting such a horoscope takes an hour.
>
> \*\*\*Caster must know the target's place and time of birth, and succeed in an Int + Artes Liberales (Astronomy) roll against an Ease Factor of 9. Casting such a horoscope takes a day's work.
>
> \*\*\*\*An illustration or model of some sort. A simple representation, good for one use, takes several hours and a Dexterity + Craft roll of 9+ to create. A permanent representation takes a month of work and a Dexterity + Craft roll of 12+. The representation can only be used by the person who made it.

> ### Penetration Example
>
> For example, Mari Amwithig wants to be able to cast Agony of the Beast on the dragon that has been causing problems for the covenant. She has a Penetration score of 3, specialized in Perdo, so it is effectively 4. That would typically give her a Penetration of around 20, because she can expect to exceed the spell level by 16 on most rolls. That isn't enough to affect the dragon.
>
> The first thing she does is obtain an Arcane Connection to the dragon, and fix it in the laboratory. This gives her a bonus of +4 to the Penetration multiplier, so now her Penetration score is multiplied by 5 (1 + 4) when determining her penetration bonus. Her typical penetration is now around 36, which is better but still not quite good enough, she thinks.
>
> Mari's player argues that dragons have horoscopes just like anyone else, and the storyguide agrees. Unfortunately, Mari has no idea when, or even if, the dragon was born, so she can only make a daily horoscope. That increases the Penetration multiplier by +1, so her Penetration score is now multiplied by 6. This makes her typical Penetration total 40.
> 
> Mari has also Mastered the spell (see [page 225](../07-hermetic-magic.md#page-225)) and taken the Penetration Mastery special ability. She has a score of 1 in the Mastery Ability for the spell, and this adds to her Penetration score, so that instead of multiplying 4 by 6, she multiplies 5 (4 for Penetration, 1 for the Mastery Ability) by 6. This raises her typical penetration total to 46, which she thinks will be enough to get the dragon's attention. Arcane Connection and horoscope in hand, she sets off.

<!-- p. 221 --><a id="page-221"></a>

## Magic Resistance

Most human beings have no Magic Resistance. If the target of a spell has no Magic Resistance, then he suffers its effects no matter how low the Penetration total, even if it is negative. Humans can gain general Magic Resistance from three sources: the Divine, the Infernal, and Hermetic magic. No other magical or faerie powers are able to provide general Magic Resistance to humans, but creatures with a Might score have Magic Resistance equal to their Might (see [page 427](../13-bestiary.md#page-427)).

Hermetic magi have a base Magic Resistance equal to their score in the Form most applicable to the spell cast. In case of doubt, Vim is a safe default. Thus, a maga attacked with magical fire would have Magic Resistance at least equal to her Ignem score. Since all Hermetic magi have a score of at least 0 in every Form, a maga never has a Magic Resistance of less than zero.

If the target of a spell has Magic Resistance of 0, she is only affected if the Penetration total is 1 or greater. Thus, Magic Resistance 0 is substantially better than no Magic Resistance.

### Parma Magica

The Parma Magica, Bonisagus's great invention, is an Ability that grants Magic Resistance that adds to the resistance arising from a maga's Form scores.

Parma Magica adds Magic Resistance equal to five times the maga's score in the Ability to the resistance based on her Forms. It takes two minutes to perform the Parma Magica ritual, and the Magic Resistance granted lasts until sunset or sunrise, whichever comes first. A magus can suppress his Parma by concentrating, and this also suppresses his Form resistance. This suppression lasts for as long as the magus concentrates, which takes the same effort as concentration on maintaining a spell, and leaves him with no Magic Resistance against anything.

An unconscious magus may not suppress his Parma, and thus has his full resistance against all magic, even helpful magic. His Parma will go down naturally at sunrise or sunset, at which point he has only the resistance based on his Forms. There is no way for an unconscious magus to lower his Form resistance.

A magus may also protect one other person for each point in Parma Magica, with their consent. He must touch each person to start the protection, and it lasts as long as at least one character can see the other. The magus may cancel the protection at will, at any distance.

While a magus is protecting others, his effective Parma Magica score is reduced by 3 points, both for himself and for the other people he is protecting. If the magus has a Parma Magica score of 3 or lower, his Parma Magica provides each character, including himself, with a Magic Resistance of 0. In the magus's case, this is added to his Form resistance, and a magus protected by another magus's Parma Magica may also add his Form resistance.

### Awareness of Attack

If a spell is stopped by Magic Resistance, the target knows that some effect has been stopped, but knows nothing about it. If a spell penetrates her Magic Resistance, she gets no warning other than any obvious effects the spell has. A very subtle spell might well go completely unnoticed if cast successfully.

### The Functioning of Magic Resistance

Magic Resistance keeps magic away from the maga, her clothing, and other items that are very close to her. It does not dispel magic.

Spells cast with Personal Range do not have to overcome the caster's own Magic Resistance. Spells cast with any other Range, even if cast by the maga on herself, do have to overcome the caster's own Magic Resistance.

If the maga is the Individual target of the spell, a resisted spell simply fails to work. If she is part of a Group or large Target, the spell fails to work on her, but may affect other people within the target.

If the target of the spell is a magical thing, which then attempts to damage the maga, the spell works, but the created thing is unable to affect the maga unless it Penetrates her Magic Resistance.

Things that are created and sustained by magic (anything not created as a mundane thing by a Ritual spell) are magical for these purposes. Things moved by magic can cross the resistance, but their motion cannot, unless the spell Penetrates the Magic Resistance.

In all the following examples, the Penetration of the magical effect is assumed to be equal to or lower than the maga's Magic Resistance.

A mind control spell targeted at the maga alone fails.

A mind control spell targeted at a group including the maga fails to affect the maga, but may affect other members of the group.

A jet of magical water parts around the maga, and she does not even get wet.

<!-- p. 222 --><a id="page-222"></a>

<!-- p. 223 --><a id="page-223"></a>

A jet of normal water driven by magic reaches the maga and makes her wet, but has no force of impact, as the magical power cannot pass her resistance.

A quantity of normal water magically raised over the maga's head and dropped makes her wet and strikes with impact, because it is not being moved by magic when it reaches the maga.

A magical rock thrown at the maga bounces off her resistance, and the maga feels nothing beyond the warning that something has been successfully resisted.

A normal rock turned into a large boulder by a Muto spell bounces off her resistance, as above.

A large boulder turned into a pebble by a Muto spell bounces off her resistance, as above.

A normal rock continuously propelled by magic stops at her skin or clothes. The maga feels the warning that something has been resisted, and also feels the rock touching her (before it falls), but she is not struck by the rock. It is as if the rock had been moved up against her as slowly and carefully as possible.

A mundane rock launched upwards by magic so that when it falls, it will fall on the maga is not resisted. By the time it strikes the maga, its motion is natural, due to gravity, rather than magical. However, such a rock must be aimed (see below).

If the maga steps onto a magical bridge, it remains and will bear her weight.

If the maga falls onto a magical bridge, she is stopped by the bridge, and takes falling damage.

If the magical bridge falls onto the maga, it is stopped, but does her no damage.

If a maga falls into a pit full of magical spikes, she either slides around the spikes if there is room, or finishes lying on top of them if there is not. She takes normal falling damage, but no damage from the spikes.

The maga cannot see an invisible character, as the species (see Imaginem, [page 209](../07-hermetic-magic.md#page-209)) are destroyed before reaching her.

An invisible character cannot touch or exert physical force on the maga, even if the invisibility spell had Personal Range. The maga feels the warning that something has been resisted, but feels nothing else. See the magical bridge examples, earlier, for further discussion.

The maga can see an illusion, as the species emitted are natural rather than magical. She gets no indication that it is an illusion.

The maga can see a magically-created object, as the object generates normal species.

The maga sees something affected by a Rego Imaginem spell in the location intended by the spell, as the species are no longer under magical influence when they reach her.

An illusion cast on the maga fails.

### Aiming

A maga may want to cast a spell that affects something else, and only indirectly affects the target. In this case, the target's Magic Resistance is irrelevant, as the spell does not target her. However, while spells always hit their targets, indirect effects may not reach the true target; they must be aimed. If a spell is resisted, as above, it need not be aimed. If it is not resisted, it must be aimed.

**AIMING ROLL: Perception + Finesse + Die**

The die is a stress die if the maga is under stress, a simple die otherwise. Treat the total as an attack total (see Combat on [page 393](../11-obstacles.md#combat)). If the 'attack' hits, the spell effect is in the right place; what effect this has depends on the spell. The magus does not generate an Attack Advantage even if the spell inflicts damage; the damage is determined by rolling a stress die and adding the spell's damage bonus, and comparing it to the target's Soak Total + stress die.

If the direct target of the spell is a basic Individual for the Form in question (see [page 310](../09-spells.md#page-310)), there is no bonus to the aiming roll. For every step larger, and thus for every magnitude added to the spell, the aiming roll gets a +6 bonus. It is hard to miss a single person when you create a pit the size of a church.

For extreme cases, the troupe should use its judgment and may change the bonus. For example, a basic Individual in Auram could be a cloud 100 paces across, which should grant a large bonus to aiming, while a gemstone created two steps larger than a basic Individual is still only 10 inches or so across, and so should probably grant no bonus at all.

> #### Bypassing Magic Resistance
>
> The following are examples of spells that bypass the ultimate victim's Magic Resistance, and thus need to be aimed.
>
> - Moving a boulder over the victim's head with Rego Terram, and then dropping it.
> - Destroying the earth underneath her feet so that she falls into a pit.
> - Creating a wooden box around her so that she cannot see or move.
> - Changing the earth under her feet into mud, so that she sinks. Note that she will not get muddy unless the spell penetrates her Magic Resistance, as the mud is a magical substance which is kept away from her.
> - Destroying all the air around her so that she cannot breathe (briefly, but enough to force a Concentration roll), and suffers some damage from the surrounding air rushing in to fill the vacuum.

<!-- p. 224 --><a id="page-224"></a>

> #### Projectiles and Rego Magic
>
> The laws of physics in Mythic Europe conform to medieval ideas, not modern ones. The differences are often unimportant, but they become significant when a magus uses Rego spells to throw projectiles or to drop heavy objects from a height. The physics (or "natural philosophy" as characters would call it) of Mythic Europe is described in more detail in *Art & Academe*. This insert clarifies a narrow topic: how to use Rego spells as a form of attack.
>
> In fact, there are three different ways Rego magic may be used offensively.
>
> The first way is to use magic to propel the projectile all the way to the target. In this case, the motive force of the projectile is entirely due to magic. Magic Resistance would protect against this form of attack. The projectile would stop harmlessly at the edge of the target's Magic Resistance. This sort of spell does not need to be aimed.
>
> The second form of attack is to exploit what philosophers call "natural motion:" the natural tendency of heavy objects to fall downward. A magus could use Rego magic to levitate a rock over someone's head and then cancel the spell. The rock would naturally fall and would bypass Magic Resistance. Such a spell would need to be aimed.
> 
> The third way is to use a brief jolt of magical force to hurl a projectile as an arrow is thrown from a bow. Medieval natural philosophy did offer an explanation for how an arrow could continue moving after it leaves the bow. To over-simplify (in the interest of brevity), it involves the motion of air around the arrow. Magi can devise spells that hurl projectiles in this manner. Only specially-designed Rego spells can throw projectiles this way — the spell's description must explicitly state that it can throw projectiles (these spells are higher magnitude than generic Rego spells). Spells that throw a projectile release control of it immediately after launching it. The projectile then continues on a natural trajectory. In game terms, this means the spell must be aimed, but the projectile bypasses Magic Resistance. The Range of the spell need only be Touch (the magic only needs to act at the moment the projectile is thrown), but once launched, the projectile is subject to the natural laws of motion. The aiming roll suffers a range penalty just like a missile weapon does ([page 395](../11-obstacles.md#page-395)) and the projectile can go no farther than it could be thrown by a very powerful mundane bow (or sling, catapult, or other device). Most projectiles thrown by spells have a range increment of 20 paces.

## The Fifteen Arts

(Summary list, from "The Hermetic Arts" in rules/07-hermetic-magic.md.)

- Creo (Cr) — "I create"
- Intellego (In) — "I perceive"
- Muto (Mu) — "I transform"
- Perdo (Pe) — "I destroy"
- Rego (Re) — "I control"
- Animal (An) — "animal"
- Aquam (Aq) — "water"
- Auram (Au) — "air"
- Corpus (Co) — "body"
- Herbam (He) — "plant"
- Ignem (Ig) — "fire"
- Imaginem (Im) — "image"
- Mentem (Me) — "mind"
- Terram (Te) — "earth"
- Vim (Vi) — "power"
