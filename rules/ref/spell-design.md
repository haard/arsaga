Ars Magica text, (c) Trident, Inc. d/b/a Atlas Games, used under CC BY-SA 4.0.
Excerpted for quick reference from rules/09-spells.md ("Levels", "Magnitudes", "Spell Design", "Targets and Sizes"; the extended guidelines on Magical Senses, Wards, Craft, and Summoning Spirits are omitted here), by tools/build_ref_cards.py. The chapter files are the source of truth; read them for full context and nuance.

# Spell Design

## Levels

The level of a spell is a measure of the amount of magical power needed to create the spell effect. The higher the level of the spell, the less of a magus's power is left over for breaking through Magic Resistance. It is made up of the base level of the spell, as determined by the guideline for the effect of the spell, plus adjustments for changes in Range, Duration, Target, and size.

## Magnitudes

The magnitude of a spell is equal to one fifth of its level, rounded up. This is also the number of pawns of vis needed to cast a ritual spell, and changing the Range, Duration, or Target of a spell generally changes its level by one magnitude (five levels) at a time.

Spells of level one to five are all first magnitude, although the rules for changing Ranges, Durations, and Targets work differently for such spells (see table on [page 303](../09-spells.md#changing-ranges-durations-and-targets)).

**SPELL MAGNITUDE: Level/5 (rounded up)**

## Spell Design

### The Central Rule

The troupe may always intervene and declare that a certain combination of Range, Duration, Target, and effect warrants a higher or lower level than that described by the guidelines and the system below. The range of effects possible in Ars Magica is so large that any system is bound to allow some effects that strike a given troupe as too hard or too easy (different effects for different troupes). The system gives sensible levels in the vast majority of cases, but storyguides should not let players use the system to force things past common sense.

### Level Guidelines

This chapter contains a selection of example spells, and guidelines for what can be achieved with a Formulaic or Spontaneous spell of a given level. For the guidelines, the range of the spell is Personal, the duration is Momentary, and the target is Individual. These are the lowest members of their classes, so that the given level is the lowest level at which a Ritual, Formulaic or Spontaneous spell can have that effect.

<!-- p. 302 --><a id="page-302"></a>

**SPELL GUIDELINES:<br>Range: Personal;<br>Duration: Momentary;<br>Target: Individual**

### Ranges, Durations, Targets

The Range, Duration, and Target of a spell determine what it can affect. The Range governs how far the target can be from the magus, the Duration determines how long the target will be affected, and the Target describes what the spell can affect. Each parameter has a number of possible ratings, which can be arranged in order from least difficult to produce to most difficult to produce. This is done in the chart below. Parameters which are listed together below but are separated by a slash (like Touch/Eye) represent different actual ranges that share the same level of difficulty. They are not interchangeable, simply equally difficult.

Each category of Range, Duration, and Target is described below. The categories described here were built into the structure of Hermetic magic by Bonisagus. All Spontaneous spells must conform to these requirements (the magus is making the spell up on the fly—he cannot also push the limits of magic theory). Formulaic or Ritual spells, on the other hand, can be invented with Ranges, Durations or Targets that are not listed here. This is usually slightly more difficult than if the closest category were used, but is largely left to troupe interpretation.

#### Changing Ranges, Durations, and Targets

To calculate the level for a spell that does not use the base Range, Duration, and Target, add one magnitude (five levels) to the level of the spell for every step by which the parameter is raised. It is also possible to calculate levels based on an existing spell, with different Range, Duration, and Target. In that case, increasing them works in the same way, and for every step by which one is lowered, subtract one magnitude (five levels).

Below level 5, adding a magnitude only adds one level, and subtracting a magnitude only subtracts one level. Thus, one magnitude lower than level 5 is level 4, and one magnitude higher than level 2 is level 3.

For example, consider a level 15 spell with Range Voice, Duration Sun, and Target Group. A variant with the same effect but with Range Sight, Duration Moon, and Target Room would be level 25 (+1 magnitude to increase Range Voice to Sight, +1 magnitude to increase Duration Sun to Moon, and no change for changing the Target Group to Room, because they are at the same level). A different variant with Range Personal, Duration Concentration, and Target Individual would be level 2 (–2 magnitudes to decrease Range Voice to Personal, –1 magnitude to decrease Duration Sun to Concentration, and –2 magnitudes to decrease Target Group to Individual). Note that since –2 magnitudes takes the level from 15 to 5, the additional magnitudes of reduction only lower the level by –1 per magnitude.

<!-- p. 303 --><a id="page-303"></a>

> #### Ranges, Durations, and Targets
>
> | Additional<br>Magnitudes | Range                | Duration                   | Object       | Container | Sense   |
> | ------------------------ | -------------------- | -------------------------- | ------------ | --------- | ------- |
> | 0                        | Personal             | Momentary                  | Individual   | Circle    | Taste   |
> | 1                        | Touch/Eye            | Concentration/Diameter     | Part         | –         | Touch   |
> | 2                        | Voice                | Sun/Ring                   | Group        | Room      | Smell   |
> | 3                        | Sight                | Moon                       | –            | Structure | Hearing |
> | 4                        | Arcane Connection    | Year                       | –            | Boundary  | Vision  |

#### Ranges

The range of a spell is the distance to the nearest part of the target of the spell. Thus, if the caster is touching the external wall of a room, he can cast a Target Room Corpus spell on the people within at Touch Range, even though he is not touching any of those people, and indeed cannot see them. The target of the spell is the room, and thus the spell does not violate the Limit of Arcane Connections.

A spell that has a continuing effect remains in effect even if the caster moves out of range. A spell that allows the caster to control the effect only permits that control as long as the caster is within range. However, it does not expire if the caster moves out of range, and he may control it again if he moves back into range.

**Personal:** The spell only affects the caster, defined in the same way as an Individual Target. Personal Range spells can never have a container Target (such as Circle, Room, or Structure). This adds no magnitudes to the guideline.

**Touch:** The magus or anything he touches, whether a person or thing. This adds 1 magnitude to the guideline.

**Eye:** The magus may target any person or creature that he has established eye contact with. A human being who knows of no reason to avoid eye contact makes it automatically if dealing with the magus in a social setting. The Gift does not make people avoid eye contact. It is impossible to make eye contact with an unwilling human without getting at least two people to hold the victim down. It is effectively impossible to make eye contact with an enemy in combat; they aren't looking at your eyes. It typically takes a combat round to establish eye contact with a calm animal, before the magus can start casting the spell. This adds 1 magnitude to the guideline. (Touch and Eye are the same "level" of range.)

**Voice:** Anything to which the magus's voice carries. Typically, firm words carry about 15 paces, while quiet words are audible within 5 paces and a shout carries about 50. Magical enhancement of the voice does not increase this range, and a spell cast silently at this range can affect only the caster. The range of Ritual and ceremonial spells with Voice Range is about 50 paces, because the process of casting involves a loud voice at some point. Non-human casters, including Bjornaer in Heartbeast form, may have different ranges for their voice. Magical shapeshifting falls under magical enhancement of the voice, however. The range is based on the distance that the caster's voice carries, not on whether the target can hear it. Deaf targets, stones, targets in a noisy environment, and targets under the influence of PeIm spells that stop sounds from reaching them can all be affected at the normal range. However, if the caster is silenced or quietened by magic, the range is reduced. Such a spell must penetrate the caster's Magic Resistance. Magic items use the wielder's voice; independent items need to be given a voice (CrIm) to use this range. The range is established when the spell is cast, and remains the same even if the magus changes the loudness of his voice. Thus, a Voice range spell can allow silent control, but only as long as the target is within the distance that the magus's voice carried when he cast the spell. This adds 2 magnitudes to the guideline.

**Sight:** Anything that the magus can see. If the magus is standing on the highest point for miles, this range can be immense. A blind magus can only affect himself. A magic item uses the wielder's sight; independent items need to be able to see (InIm) to use this range. This adds 3 magnitudes to the guideline.

<!-- p. 304 --><a id="page-304"></a>

**Arcane Connection:** Anything that the magus has an Arcane Connection to. Distance is immaterial unless the storyguide chooses to impose some limit. Such limits are usually provided in the example spells. Note that while Arcane Connection is a range, it is different from a physical item that is an Arcane Connection. This distinction is important, because some spells require that the caster have an Arcane Connection, but the spell must be cast as some range other than Arcane Connection. This adds 4 magnitudes to the guideline.

#### Durations

If a spell with a momentary effect, such as healing a wound, creating a fire, or opening a pit, is cast with a longer duration, it generally sustains that effect for the duration, rather than having its effect multiple times within the duration. Thus, a wound healed with duration Sun stays healed for that length of time, and reappears at the end. The target can still take other wounds. A fire created with duration Diameter burns for two minutes, and may inflict damage every round over that period. A pit opened for duration Moon with a Perdo Terram spell cannot be filled in with earth for that period; any more earth dumped in it is destroyed as well. Wood, animal products, or water could fill it, though, as they are not of the same Form as the spell. The destroyed earth still does not reappear at the expiration of the spell.

A magus can recast a spell with Diameter, Sun, Moon, or Year Duration at the end of its period, so that the effect is continuous, and does not briefly disappear between the two castings. The magus recasting the spell does not have to be the same person who cast the original spell, and it does not even have to be the same spell, although for a lot of spells an overlap will not make much difference. (This is important, for example, if a covenant casts a higher-level version of *Aegis of the Hearth* one year.) No roll is required to achieve this, but distracting events may prevent it. The critical period is about a Diameter for Sun, Moon, or Year spells, and any distraction that interrupts the recasting of the spell is enough to guarantee at least a short break for Diameter spells. For Ritual spells, it is easy for magi to determine when they must start casting to avoid a break, as such calculations are covered by Artes Liberales and Philosophiae, but if the Ritual is interrupted and must be restarted, there will not be enough time to restart that Ritual and cast it before the older spell ends.

**Momentary:** The spell lasts but a moment and then dissipates. In many cases the effects of the spell will endure long after the spell itself finishes. For example, a Rego spell that moves a rock from the bottom of the hill to the top might have Momentary duration, but the rock stays at the top of the hill. Similar considerations apply to most Perdo spells; the magic lasts but a moment, but the target stays destroyed. This adds no magnitudes to the guideline.

While a moment is a very short period of time, it may be rather more than an instant. It could be as long as a combat round (six seconds) for some spells, and maybe even very slightly longer, although that would be unusual. A single spell effect happens, over a short period of time, and then the spell stops.

Ritual Creo spells with Momentary Duration create things that last as any other thing of that type. The magic is gone in a moment and so cannot be dispelled. This also applies to Ritual healing spells. Note that unnatural things do not naturally last for any time at all, and so only last as long as the spell does, even when created with a Ritual. (A Creo spell to create such a thing would need a Muto requisite.)

**Concentration:** The spell lasts as long as the magus concentrates. In the absence of distractions, assume that a magus can concentrate for fifteen minutes per point of Concentration ability. If there are distractions, see the rules in the Hermetic Magic chapter, [page 215](../07-hermetic-magic.md#page-215). This adds 1 magnitude to the guideline.

**Diameter:** The spell lasts for the time that the sun takes to move its diameter in the sky — almost exactly two minutes (twenty combat rounds). (Diameter and Concentration are the same "level" of duration.) This adds 1 magnitude to the guideline.

**Sun:** The spell lasts until the sun next rises or sets. This adds 2 magnitudes to the guideline.

**Ring:** The spell lasts until the target of the spell, or part of the target, moves outside a ring drawn at the time of casting, or until the ring is physically broken. This adds 2 magnitudes to the guideline.

A ring must actually be drawn while the spell is being cast. The magus may use magic to do so, but that magic must not have a range greater than Touch, and the magus must physically trace out the ring. The magus may not move more quickly than ten paces per round (five feet per second) while doing this. The casting of a non-Ritual spell may be extended out to allow the drawing of a large ring. However, the caster must make Int + Concentration rolls of 6+ every round to maintain concentration on the spell, and if someone breaks the ring at any point before it is completed, the spell automatically botches. Really large rings are unlikely to be worth the risk.

The ring may already exist, for example as a band laid into the ground. In this case, the magus must trace the full circumference of the ring, moving no more quickly than ten paces per round.

**Moon:** The spell lasts until both the new and full moon have set. This adds 3 magnitudes to the guideline.

**Year:** The spell lasts until sunrise on the fourth equinox or solstice after its casting. A spell with this duration must be ritual. This adds 4 magnitudes to the guideline.

<!-- p. 305 --><a id="page-305"></a>

#### Target

There are three types of target: objects, containers, and senses. A spell cast on an object Target affects the things in that Target for the duration of the spell, even if they change so that they would no longer qualify as a valid target for the original spell. If the caster is within range, she retains control of the spell, if the spell allows such control. Container targets are more complex, as described on [page 309](../09-spells.md#container-targets).

**Individual:** The spell can affect a single discrete thing, such as one person or one object. A huge boulder is a discrete object, a mountain is not (because it is joined to the ground). Clothes on a person or moss on a boulder are part of the person or boulder for these purposes. Individual is an object Target. This adds no magnitudes to the guideline.

**Circle:** The spell affects everything within a circle drawn by the magus at the time of casting, and ends if the circle is broken, even if that is before the duration of the spell expires. The spell also ends when its duration ends. See Ring, above, for restrictions on drawing the circle. One circle may serve to underwrite both Ring Duration and Circle Target. Circle is a container Target. This adds no magnitudes to the guideline.

Individual and Circle are the same level of effect.

**Part:** The spell can affect a part of a discrete thing, such as a person's arm or a section of the ground. This target refers to spatial parts, parts that you could, at least in theory, cut off and put in a bag. A person's mind is not a part of him in this sense, nor is his sense of humor. His heart, however, is. Something is only a Part target while it is actually a part of something else; things, like severed arms, that used to be part of something, or, like bricks, which could become part of something, are Individual targets as long as they are not currently part of something else. Part is harder than Individual because whole things are metaphysically important. It is easier to affect a thing as a whole than to affect a part of it. Part is an object Target. This adds 1 magnitude to the guideline.

**Group:** The spell can affect a group of people or things. The components of the group must be close together in space, and the group itself must be separated from any other things of the same type. Three grogs huddled together or a ring of standing stones are a group: six people out of a crowd are usually not. The things in the Group when the spell is cast are affected for the entire duration, even if they split up. Things that join the Group during the spell duration are not affected. It is possible to target a 'Group' with a single member, although an Individual target will always be lower level. Group is an object Target. This adds 2 magnitudes to the guideline.

**Room:** The spell affects everything within a chamber. The interior surfaces of the walls of the room are within the Target, but their exterior surfaces are not. This room can be very large (the nave of a cathedral, for instance, or a natural cave), but it must be enclosed and have definite boundaries. A courtyard would often count, a valley would not. A spell with Target Room is useless if there is no Room containing the targets; it cannot affect a 'roughly room-sized volume' in open space. Room is a container Target. This adds 2 magnitudes to the guideline.

Group and Room are the same level of effect.

**Structure:** The spell affects everything within a single structure. The structure itself counts as within the structure for these purposes, as the limit is the outer edge of any walls. The structure can range in size from a hut to a castle keep, but it must be a single, linked complex. As a rule of thumb, if it is all covered by one roof, it is one structure, but troupe discretion applies. As with Room, target Structure is no use if there is no pre-existing structure bounding the target. Structure is a container Target. This adds 3 magnitudes to the guideline.

**Boundary:** The spell affects everything within a well-defined natural or man-made boundary. This could be the wall of a city, the edge of a village, the shores of a lake, the edge of a forest, or the bottom of a mountain. Since the ocean is not obviously bounded, it cannot be affected in this way. As with Room and Structure, there must actually be a boundary for this target to be useful. It cannot be used to simply affect a really big area. A spell with this target must be a Ritual. Boundary is a container Target. This adds 4 magnitudes to the guideline.

## Targets and Sizes

The Ars Magica spell Targets depend on the kind of thing that the target is, not how big it is. A pebble and one of the stones at Stonehenge are both Individuals, and the inside of a tiny hut and the nave of a cathedral are both Rooms.

However, the size of the target does make a difference to the level of the spell, with the exceptions of Intellego magic and Circle Targets. Every Form has a base size for Individual targets, and targets of that size or less can be affected by a spell of the basic level. Adding one magnitude (five levels) to the spell multiplies the maximum size of its target by ten. This depends on the mass or volume of the target, so a five level boost to a Corpus spell would allow the magus to affect a giant up to fifteen feet tall, not sixty feet tall. A spell designed to affect a certain size of target can affect any target up to that size. However, it is not possible to invent lower level spells that affect smaller targets; the level of the spell to affect the base target is an absolute lower limit.

This rule should not be applied with absolute mathematical precision. A rough guess by the storyguide is fine, as long as the troupe agrees. In the event of disagreement, however, a precise calculation can be made to resolve the issue, although as this takes time it is probably best reserved for working out exactly what a Formulaic spell can do.

A Part targeted by a spell can be up to the size of the base Individual. Again, every magnitude added increases the size that can be affected by a factor of ten. Note that a spell to affect an Individual is five levels lower than a spell to affect a Part of the same size.

A base Group contains about as much mass or volume as ten standard Individuals of the Form. This can be split up in any way desired, so it could be two Individuals, each of five times standard size, or ten Individuals of standard size, or ten thousand individuals, each one thousandth of standard size. Every five levels added multiplies the size affected by a factor of ten. Note that a spell to affect a large Individual is five levels lower than a spell to affect a Group of the same total mass.

A base Room is large enough to fit a hundred standard Individuals with some squashing. For Corpus, this means that a base room is about four hundred square feet in area. Because the Room already exists to create a boundary, this is easier than affecting a Group, and a spell to affect a number of Individuals within a Room can be lower level than a spell to affect an Individual of similar size. Note also that, because a Room cannot be internally divided without becoming two Rooms, the height of the ceiling does not normally matter. For every five levels added to the spell level, the area of the Room is multiplied by ten.

A base Structure contains ten base Rooms, spread over one or more floors. For every five levels added the size of the Structure is increased by a factor of ten.

A base Boundary is the same for all Forms, and is one hundred paces (three hundred feet) in diameter. As for Rooms, every five levels added multiplies the area by ten, or the diameter by a little over three.

Each Target level includes all of the possible sizes of that target, even though the spell level changes. The size of the target can be manipulated in the same way as the Target parameter, whether through Virtues, MuVi, or other techniques, but these are all changes within the same type of Target. For example, a Target Individual spell with +2 magnitudes for size, to affect an Individual 100 times the normal size, has the same Target parameter as a Target Individual spell with no magnitudes added for size.

If a spell makes changes to a target that mean that the size of the applicable base Individual changes, the spell level must be able to affect both the initial and final form. This is most likely to be an issue when the final form has a smaller base Individual.

When changing the size of a non-living target, the base guideline is for a spell that enlarges a target of the base size by a factor of up to ten, or shrinks it by a factor of up to 100. Adding a magnitude to the guideline allows the spell to enlarge the target by a further factor of ten (for a total of 100 times larger), or shrink it by a further factor of 100 (for a total of 10,000 times smaller). Modifications for the size of the original target are in addition to these modifiers, so that a spell to shrink an individual ten times larger than a base Individual by a factor of 10,000 would be two magnitudes higher than the guideline given for changing the size of the target. Forms dealing with living targets have their own guidelines; for living targets, a change of 3 Size points is roughly equivalent to a change by a factor of ten.

**Intellego spells are not affected by Target size.**

**BASE INDIVIDUAL:** Determined by Form

**BASE PART:** Same as Individual

**BASE GROUP:** Mass of ten standard Individuals

**BASE ROOM:** Large enough for 100 standard Individuals

**BASE STRUCTURE:** Ten base Rooms

**BASE BOUNDARY:** An area 100 paces in diameter

**INCREASING SIZE:** Multiply size by ten for each magnitude added to the spell

> ### Targets and Creo
>
> The target of a Creo spell that actually creates something is the thing created. The Target is thus always Individual or Group. A spell to create a part of something is either a healing spell or a Muto spell, depending on the part created. A Creo spell with Target Room cannot be used to fill a room with something. Instead, use Target Group with an appropriate size modifier.
>
> The Creo guidelines for each Form give the level required to create different kinds of thing. The size is determined using the standard rules for target sizes.

<!-- p. 311 --><a id="page-311"></a>

> ### Volumes and Targets
>
> *Each increase in size on this list indicates a ten-fold increase in volume, and thus a 1 magnitude increase in spell level.*
>
> 50 CUBIC IN = 2 PINTS = 4-INCH SPHERE<br>
> 1000 CUBIC CM = 1 L = 12-CM SPHERE<br>
> Five base Individuals of Aquam (poison), a Small object on the Material and Size table (p255). 
>
> 500 CUBIC IN = 2 GAL = 1-FT SPHERE<br>
> 10,000 CUBIC CM = 10 L = 30-CM SPHERE<br>
> Three base Individuals of Terram (precious metal), a Medium object on the Material and Size table. 
> 
> 3 CUBIC FT = 20 GAL = 2-FT SPHERE<br>
> 0.1 CUBIC M = 100 L = 60-CM SPHERE<br>
> Three base Individuals of Terram (base metal), five base Individuals of Aquam (corrosive), a Large object on the Material and Size table.
> 
> 1 CUBIC PACE = 200 GAL = 4-FT SPHERE<br>
> 1 CUBIC M = 1000 L = 1.2-M SPHERE<br>
> Base Individual of Ignem, base Individual of Terram (stone), five base Individuals of Aquam (processed liquid), a Huge object on the Material and Size table.
> 
> 10 CUBIC PACES = 2000 GAL = 8-FT SPHERE<br>
> 10 CUBIC M = 10,000 L = 3-M SPHERE<br>
> Base Individual of Terram (dirt), five base Individuals of Aquam (natural liquid). 
> 
> 100 CUBIC PACES = 6-PACE SPHERE<br>
> Five base Individuals of Aquam (water). 
> 
> 1000 CUBIC PACES = 12-PACE SPHERE<br>
> Cylinder 20 paces high and half as wide, cylinder 8 paces high and twice as wide, pool 16 paces in diameter and half as deep.

### Ritual Spells

Ritual spells take longer to cast than Formulaic spells and require vis. However, they do have some advantages.

- Formulaic and Spontaneous spells may not have Year duration
- Formulaic and Spontaneous spells may not have Boundary target. They may have Vision target, if they are magical sense spells.
- Formulaic and Spontaneous spells may not have a level greater than 50. (Note that they may have a level of 50, but not 51 or higher.)

In addition, other features of a spell may require a Ritual.

- If the guideline requires a Ritual, the spell must be a Ritual.
- If the spell is a Momentary Creo spell creating a lasting thing, it must be a Ritual.
- If the effect of the spell is, in the troupe's judgement, so spectacular that it must not be easily accessible to magi, then the spell must be a Ritual. The guidelines are designed so that such spells will normally be over level 50, and thus Rituals anyway, but not all troupes will agree with all cases.

Ritual spells are always at least level 20, even if the level calculation would make them lower.

It is never possible to replicate the effects of a Ritual spell with Spontaneous magic, even when casting Ceremonially.

### Requisites

Most spells involve a simple combination of two Arts, one Form and one Technique. Some spells, however, involve more than two. For instance, a spell that turns a human into a bird uses Muto because you are transforming something, Corpus because you are affecting a human body, and Animal because you are turning the human body into an animal body. In addition to involving the two primary Arts — Corpus and Muto in this case — casting the spell concerns your Animal score as well. This third Art is a requisite.

There are two kinds of requisite. The first simply allows the spell to have its affect. This includes the Animal requisite on a spell to turn a person into a bird. These requisites do not add to the spell level, as the difficulty of doing such a thing is already accounted for in the guidelines.

The second adds an effect to a spell. In this case, the base Arts and level for the spell are those for the highest-level effect it has. For example, a magic item that changes a picture to show what is happening at a distant location is an Intellego Imaginem spell with a Muto requisite, not a Muto Imaginem spell with an Intellego requisite, as the Intellego effect is of much higher level.

As a general rule of thumb, if the spell would still do something without the requisite, but it would do significantly less, then each requisite adds at least one magnitude to the level of the spell. Thus, the Herbam and Terram requisites that allow a spell to change a clothed man into a bird do not add any levels, because they do not significantly increase the power of the spell. However, a Rego requisite added to a Creo Ignem spell to prevent the fire from burning the caster would require additional levels. In addition, a single spell that could turn a human into a wolf, or a wolf into a human, would require an additional magnitude for the Animal requisite, as without it the spell could only effect the transformation in one direction. Most such requisites add only a single magnitude to the spell level, but if the additional effect is sixth magnitude or above, it is often appropriate to add two magnitudes.

<!-- p. 312 --><a id="page-312"></a>

Additional effects may not require a requisite if they are purely cosmetic. Thus, a spell that creates fire that looks like flaming skulls does not require an Imaginem requisite. A spell that allowed the caster to choose how the fire looked would, because that flexibility is more than a cosmetic effect.

Requisites, if any, are listed for each formulaic spell. (See the spell *Curse of Circe* on [page 335](../09-spells.md#page-335) as an example.) Requisites make it more difficult to cast spells, as they demand the caster have wider knowledge. You must use the lesser of your score in the requisite and your score in the spell's main Technique or Form — Technique if the requisite is a Technique, Form if the requisite is a Form. For example, if you have the scores Animal 6 and Corpus 13, and you cast the Muto Corpus spell Curse of Circe, which has a requisite of Animal, you treat your Corpus score as if it were only 6. Note that if your requisite happened to be higher (for example, if your Animal were 15), you would use the lower basic form (your Corpus of 13 in this case).

Sometimes a spell has a requisite for both its Technique and Form. You must use the lowest in each case. And, if several requisites apply to the same primary Art (for example, if there are two Form requisites), your effective score is the lowest of the group. Furthermore, any Deficiencies you have with an Art apply when you use that Art as a requisite.

Requisites listed with a spell's statistics apply when you are learning, inventing, or casting that spell, but do not apply for other purposes, such as determining the defender's Magic Resistance. The defender's Magic Resistance is determined by the spell's primary Form, not that listed as a requisite, even if the caster's requisite Form score is lower than that of his primary Form score, and thus determines the Casting Total. Similarly, a spell can only be boosted by vis that matches the primary Technique or Form, and effects that affect spells based on their Arts rely on the primary Arts.

**REQUISITE NECESSARY FOR SPELL'S EFFECT: +0 magnitudes**

**REQUISITE ENHANCES SPELL'S EFFECT: +1 magnitude or more**

**ADDED EFFECT IS PURELY COSMETIC: No requisite**

#### Casting Requisites

Some requisites are not listed along with a spell's statistics because they only apply when the spell is being used in a certain way, not when learning or inventing it. These are called casting requisites. You choose which Arts you use as casting requisites when casting the spell, so what you can affect is limited by your choice. The lowest Technique score and Form score among the primary Arts and all the chosen casting requisites are the ones you use when you cast the spell.

#### Spontaneous Requisites

Requisites work the same way for spontaneous spells. When the Arts to be used are determined, determine whether requisites are involved. If so, they limit your Arts just as they do for Formulaic spells.

<!-- p. 313 --><a id="page-313"></a>
