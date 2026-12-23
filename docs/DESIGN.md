# HIVEBREAK 2: ASHFALL

The sequel to HIVEBREAK for the ModRetro Chromatic. This file holds the decisions: what the game is, how it works
inside, and the numbers it has to reach.

## Story

Deepwell 9 burned. Cole Brandt and Mara Quill carried the drill logs out, and by morning every world knew that the
company, Halden Deep, had woken the hive on purpose.

Halden's answer is to finish the job. The survivors' transport, the *Morrow*, is shot down over Port Meridian, the city
Halden owns. One pod of the hive was in its hold. The two marines crawl out of the wreck into an ash storm, in a city
that is already going quiet. They fight from the crash site to the harbour, ride the last train in, cross the hospital,
the greenhouses and the foundry, climb Halden's tower, take the orbital cable up, and end it in the Cradle: the thing in
orbit that has been calling the hive all along.

Two endings: destroy the Cradle, or (all the evidence found, no continues) turn its own signal against every hive.

## The player understands it at a glance

- **D-pad runs. Hold B fires.** The gun tracks a target in any direction while the legs go where you send them. Let go
  and press again: next target.
- **Hold A and the D-pad steers the gun by hand** while the legs keep running. Hand-aimed shots hit harder and pierce.
- **Tap A while running: dodge.** Tap A standing still: the marine's own special.
- **SELECT tags your partner in.** Solo, you command both marines. The one who jumps in strikes the ground and cannot be
  hurt while landing; the one who leaves catches their breath and heals a little. Two marines are two weapons and two
  lives, so there is no weapon menu in a fight.

### The marines play differently

| | Cole Brandt | Mara Quill |
|---|---|---|
| Health | 6 | 4 |
| Speed | steady | a fifth faster |
| Dodge | shoulder charge: short, knocks aliens over and hurts them | phase dash: long, passes through anything |
| Special (standing A) | riot shield: planted, stops shots, both can shoot over it | sentry gun: a small turret that fires at what you fire at |
| Tag-in | ground slam: throws everything back | shock ring: stuns everything near |

### Only two players can do this (link cable)

- **Live wire**: within reach of each other, an electric line runs between the two marines and burns what crosses it.
- **Crossfire**: both guns on one target do double damage.
- **Pick-up**: a downed partner can be lifted, not just mourned.
- Special together: shield plus sentry makes the sentry fire through the shield with double rate.

## Holding fire is a bad plan

- Guns run hot. A gun held down overheats and locks for a second and a half. Let go in time and the next shots are fresh.
- Plated aliens turn the front to you. Their backs, sides and open mouths are where they die.
- Tracked shots do normal damage. Hand-steered shots do half as much again and pierce.
- Things in the room matter: fuel tanks, power lines, ice, water, presses, trains.

## Weapons

Twelve, each kept for the whole campaign once found, each with three marks. Marks are bought with hive cores.

| Weapon | How it makes you move |
|---|---|
| Rifle | the honest one: short bursts, cool gun |
| Breacher | shotgun. The kick throws you backwards: shoot to dodge |
| Dragon | flamer. Leaves burning ground: draw walls while you run |
| Arc rod | plants a rod; lightning runs between it and you: put aliens in between |
| Longbolt | charge while you walk, release: goes through everything in line |
| Ripsaw | one disc that bounces and comes back: catch it and it flies faster |
| Swarm | sweep the gun over targets while held, let go: a rocket for each |
| Frostjet | freezes; dodge through frozen aliens to shatter them, and shards kill others |
| Singularity | a slow ball that pulls aliens and shots together; shoot it and it bursts |
| Thresher | rotary gun: faster the longer you hold, and you slow down |
| Stickies | charges stick to aliens and floor; let go and they blow |
| Edge | a blade: hold and run through them, no bullets at all |

States mix across weapons and marines: frozen shatters, burning spreads, shocked chains, pulled things take it all.
Freeze with Mara, tag, charge with Cole. That is a combo nobody has to read about.

## Areas

| | Area | What is special | Boss |
|---|---|---|---|
| 1 | Crash site | ash storm, lightning, burning wreck | The Harrower, a crab the size of the screen |
| 2 | Drowned docks | deep water, live cables | The Undertow |
| 3 | Night line | on the roof of a moving train | The Chaser |
| 4 | Quarantine | power cuts | The Matron |
| 5 | Glasshouse | hive plants, spores | The Bloom |
| 6 | Foundry | molten channels, presses | The Smelter |
| 7 | Halden tower | machines and guards | Director Hale's walker |
| 8 | The cable | riding the lift to orbit | The Climber |
| 9 | The Cradle | the hive's own ship | The Caller, two forms |

## Targets against the first game

| | HIVEBREAK | Target | Result |
|---|---|---|---|
| ROM | 512 KB, 125 KB used | up to 4 MB | |
| Marine pictures | about 20 each | 700 or more each: legs and gun point separately, 16 gun directions, 6 running steps | |
| Marine size and colours | 16x16, 3 colours | 24x32, 6 colours | |
| Alien pictures | 2 to 4 a kind | 40 or more a kind, 8 directions | |
| Room art | 16x16 blocks repeated | every room a lit picture of its own, 60 or more | |
| Light | one fixed set | fire flicker, lightning, explosions that light the room | |
| Marks of the fight | none | blood and scorch stay on the floor; scenery breaks | |
| Largest boss | 48x48 of sprites | 128x80 or more, on the background layer, 40 or more steps | |
| Weapons | 11, all bullets | 12 that move you differently, kept and improved | |
| Sound | four plain channels | sampled drums, roars, explosions and a suit voice | |
| Songs | 12 | 18 | |
| Areas and bosses | 7 and 6 | 9 and 9 | |
| Campaign, bot on Easy | 20 min | 45 min | |
| Dropped video writes | about 400 in 70 s | 0 | |

## How it works inside

**ROM.** 4 MB, MBC5, bank numbers fit in one byte. Code in the first 32 banks is compiled. Everything else (pictures,
sound) is written straight into banks by the Python tools and joined to the ROM after linking.

**Pictures come from the cartridge every frame.** Every figure owns a few tiles in video memory; when its picture
changes, the new one is copied by the DMA unit during the vertical blank, in the same blank as the sprite table. So a
figure can have hundreds of pictures. Sprites own the first half of tile memory (256 tiles), the background the rest (512).

**The blank does no thinking.** The game writes a list of copies; the interrupt performs it, checking the screen line
before every piece. What doesn't fit waits for the next frame. A late frame changes nothing on the screen.

**Rooms are pictures.** Tools build each room as a height field, light it with coloured lamps and shadows, and reduce
it to seven palettes and at most 440 tiles. One room, one bank: tiles, map, colours, light states, walls, broken scenery.

**Bosses are film.** A giant walks along a track; each step is a picture of the boss standing in the lit room.

**Sound.** The wave channel plays bass, and samples at 8192 Hz for drums, roars and the suit's voice. The timer runs at
256 Hz and also paces the link cable.

**Link play** is lockstep: both consoles run the same steps from the same pads and the same random numbers.
