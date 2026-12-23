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

Two endings: destroy the Cradle, or, with all nine pieces of evidence found, turn its own song against every hive. Every
area hides one piece; only one of the ways through leads to it, and its sign is on the gate.

## The player understands it at a glance

- **D-pad runs. Hold B fires.** The gun tracks a target in any direction while the legs go where you send them. Let go
  and press again: next target.
  With B up the marine turns to look where they run (a sixth of a second after the last shot); the first shot of the
  next burst is on the target at once.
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
- **The timed reload.** A gun that ran hot shows a bar over the marine's head: a marker runs along it for a second, and B on the
  blue mark ends the reload at once. The white middle (8 steps of 60 a second) also makes three seconds of shots half as strong
  again, blue-white so it shows. A miss, or hammering B, adds two thirds of a second. The mark sits early for the breacher,
  thresher and edge, late for the arc rod, longbolt, singularity and stickies, in the middle for the rest. There is no button left
  for a reload by choice, except while the gun is steered by hand: then B is free and starts one. A swap still cools the gun.
  The swarm has no heat, so it has no reload.
- Plated aliens turn the front to you. Their backs, sides and open mouths are where they die.
- Tracked shots do normal damage. Hand-steered shots do half as much again and pierce.
- Things in the room matter: fuel tanks, power lines, ice, water, presses, trains.

## Near misses, storms, cover

What bullet storms and cover shooters do well, in the shape of this game. One rule holds it together: *what is dangerous pays*.

- **The small light.** An enemy shot only hurts in a box of 6 by 8 pixels round the chest (flames are wider). It lights up
  while shots are near. A shot that comes within 13 pixels and misses counts once and gives 4 of the 240 points of the charge.
- **What else charges it:** kills (3), every tenth kill in a row (20), a good reload (8), a perfect one (24), a kill with the cutter (24), gold
  (2 each), a storm lived through (20), shots stopped by cover (2), shots on the way of a dodge (Cole 4, Mara 8).
- **Skyfire.** SELECT with a full charge. A beam goes from alien to alien for two seconds, and all shots in the air turn to gold.
  Alone the partner still jumps in; with two players it only strikes. In an empty room the charge is kept.
- **Gold.** Shots that were called off. They hurt nobody, fly to the nearest marine and charge the next Skyfire.
- **Storms.** Each giant has two, at 69 and 37 per cent of its health: two layers of volleys from a table of numbers (`sl` in `src/storm.c`), each with its own
  turning, speed and way of aiming. It lasts 6 seconds on Easy, 8 on Hard. All parts can be hurt meanwhile. At the end, or when
  it has been hurt enough, the giant breaks down and lies open.
- **Captains.** The last wave of the strong rooms: one alien of the area with four times the health (twice for the largest) and a storm of its own.
- **The cutter.** B with an alien in reach of the blade. It can't be used while the gun is jammed, so it is no way out of a bad reload. Both are safe: the alien
  is held, the marine can't be hurt. About 80 damage in a third of a second, 40 to a giant.
- **Cover.** Standing still behind something low for a twelfth of a second. It stops shots from that side only, not bites, and not while
  firing. Every one of the 54 rooms has something to duck behind; the arenas have nothing. There is no button for it: stop, and it happens.
- Shots in the giants' arenas are pink and blue, colours no arena has.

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

Nine areas, each six rooms and a giant. After every room the ways out show what waits behind them (weapon, cores, health,
evidence), and the player picks. A room asks for one of five things: clear it, hold out, destroy the nests, stand in the
ring until the link is made, or beat the strong ones. After a defeat the same room starts again on Easy, the area on Hard
(a giant's door is a place to come back to on both),
and before a second try at a giant the armoury opens, so nobody is stuck with the wrong guns.

| | Area | What is special | Aliens that belong there | Giant |
|---|---|---|---|---|
| 1 | Crash site | ash storm, lightning | mites, hounds, spitters | The Harrower: a crab with half the *Morrow* on its back |
| 2 | Drowned docks | rain, deep water that things come out of | snappers, eels | The Undertow: swims, only its head and arms come up |
| 3 | Night line | the roof of a moving train, open hatches | wasps, rams, leapers | The Chaser: runs beside the train |
| 4 | Quarantine | the power goes; only lamps are left | husks, stalkers that are hard to see | The Matron: carries her brood |
| 5 | Glasshouse | hedges, ponds, flowers that shut | puffers, bloomers | The Bloom: opens to spit, and that is when it can be hurt |
| 6 | Foundry | molten channels | slags, borers, sappers | The Smelter: a furnace that walks |
| 7 | Halden tower | guards with shields, drones | guards, shielders, drones | Director Hale's walker |
| 8 | The cable | the lift, with the sky below the holes | everything that flies | The Climber: hangs on the lift |
| 9 | The Cradle | the hive's own ship | priests, brutes | The Caller, and what steps out of it |

Every giant shows what it is about to do before it does it, and is open to attack for a moment after it. Stunned giants
are safe to touch. All twelve weapons can beat all of them. Plates halve every hit, which would leave weapons with many small hits next to
useless, so small shots, cold, fire and lightning do more to a giant than their numbers say.

## Other ways to play

- **Last Stand**: rooms without end, stronger every time. The best score stays in the cartridge, for each difficulty.
- **Boss Rush**: all ten giants against the clock.
- **Link**: the campaign, Last Stand and Boss Rush for two. A game for two has its own place in the cartridge. When the
  cable is pulled, each console tells its player and goes on alone.

## Targets against the first game

| | HIVEBREAK | Target | Result |
|---|---|---|---|
| ROM | 512 KB, 125 KB used | up to 4 MB | 4 MB, 3.5 MB used |
| Marine pictures | about 20 each | 700 or more each: legs and gun point separately, 16 gun directions, 6 running steps | 804 each |
| Enemy shots at once | 20 | | 40 |
| Marine size and colours | 16x16, 3 colours | 24x32, 6 colours | 24x32, 6 colours |
| Alien kinds and pictures | 11 kinds, 2 to 4 each | 40 or more a kind, 8 directions | 21 kinds, 56 to 72 each, 1,496 in all |
| Room art | 16x16 blocks repeated | every room a lit picture of its own, 60 or more | 64 |
| Light | one fixed set | fire flicker, lightning, explosions that light the room | done, 8 lights a room |
| Marks of the fight | none | blood and scorch stay on the floor; scenery breaks | done |
| Largest boss | 48x48 of sprites | 128x80 or more, on the background layer, 40 or more steps | 160x120; 271 steps for ten giants, 20 to 44 each |
| Weapons | 11, all bullets | 12 that move you differently, kept and improved | 12, three marks each |
| Sound | four plain channels | sampled drums, roars, explosions and a suit voice | sampled drums, bass and guitar in every song, 15 samples, 12 spoken lines, 69 effects |
| Songs | 12 | 18 | 19 |
| Story | 2 endings, few pictures | pictures for every step | 25 pictures, 9 pieces of evidence, 2 endings |
| Areas and bosses | 7 and 6 | 9 and 9 | 9 and 10 |
| Campaign, bot on Easy | 20 min | 45 min | 43 to 57 min |
| Dropped video writes | about 400 in 70 s | 0 | 0 on SameBoy in every test, 0 on the Chromatic's own core |

**Short of the target:** giants have 20 to 44 steps, not 40 or more each; memory in the cartridge was the limit. In the fullest
fights a few steps in a hundred are not drawn, for two on a cable more of them (the next table). Nothing has been tried on a real
console or over a real cable yet.

**How smooth it is, measured** (`test/pace.py`, 60 rooms and all 20 storms with a bot that fights; share of the console's 60 pictures a second
that show a new step of the game)

| | Shown | Worst room or storm | Speed of the game |
|---|---|---|---|
| Rooms | 99% | 98% | 100% |
| Storms | 99% | 98% | 100% |
| Storms with the Skyfire on top | 99% | 95% | 98 to 100% |
| Two on a cable, all kinds of play (`test/link.py`) | 90 to 97% | | 98 to 100% |

An earlier version of this page said 98 in 100 for everything. That was wrong: the test left out the steps the game itself had decided not to
draw. Counted properly that version showed 83% in rooms, 84% in storms and 77% under the Skyfire, at 89 to 99% speed. The next
section says what changed.

**The giants, measured** (`test/area.py`, 16 tries each with the gear a player has by then, first try, bot): wins

| | Harrower | Undertow | Chaser | Matron | Bloom | Smelter | Walker | Climber | Caller |
|---|---|---|---|---|---|---|---|---|---|
| Easy | 16 | 16 | 16 | 15 | 16 | 16 | 15 | 16 | 14 |
| Hard | 16 | 16 | 16 | 15 | 15 | 9 | 13 | 12 | 12 |

A fight takes about a minute (30 seconds to 3 minutes), two storms included.

With one and the same weapon in both hands (`test/weapons.sh`) each of the twelve wins against each of the late giants on Hard at least now and
then. The Climber is the one that asks for the right gun: ripsaw, edge, breacher and stickies win six of six, rifle, arc rod, thresher
and singularity two of six.

**Holding fire, measured** (`test/styles.sh`, five areas, rifle and breacher, up to the first defeat, 35 rooms):

| How the bot plays | Easy: rooms cleared (two runs) | Hard |
|---|---|---|
| Bursts, dodges, swaps marines | 32, 35 | 35 |
| The same, but fires until it jams and times the reload | 30, 35 | 27 |
| Runs about with fire held, times the reload | 19, 24 | 18 |
| Runs about with fire held | 12, 12 | 5 |
| Runs about, hammers B in a jam | 9, 11 | 2 |
| Stands still with fire held | 1, 1 | 0 |

**The storms, proved** (`test/storm.py`): a bot that looks 48 steps ahead and never fires goes through all twenty on both difficulties and is not shot
once. What still bites it is the brood of the Undertow and the Matron, which a player would shoot.

## How it works inside

**ROM.** 4 MB, MBC5, bank numbers fit in one byte. Code in the first 32 banks is compiled. Everything else (pictures,
sound) is written straight into banks by the Python tools and joined to the ROM after linking. Code uses banks 0 to 12,
art and sound banks 32 to 249.

**Pictures come from the cartridge every frame.** Every figure owns a few tiles in video memory; when its picture
changes, the new one is copied by the DMA unit during the vertical blank, in the same blank as the sprite table. So a
figure can have hundreds of pictures. Sprites own the first half of tile memory (256 tiles), the background the rest (512).

**The blank does no thinking.** The game writes a list of copies; the interrupt performs it, checking the screen line
before every piece. What doesn't fit waits for the next frame. A late frame changes nothing on the screen.

**A picture is handed over, not waited for.** When a step is worked out and drawn into work memory, `post()` hands it to the
interrupt. In a full fight the game then starts on the next step at once and only waits (`settle()`) where it would touch what
the blank still has to take. So a quick step makes up for a slow one before it, and nobody sees either. In a quiet room it waits for the blank
first, so that the pads are read as late as possible.

**Every copy knows the last line on which it may begin.** It depends on its length: the copier does 14 tiles a line. Looking at the
clock and starting are one moment that no other interrupt can split.

**Rooms are pictures.** Tools build each room as a height field, light it with coloured lamps and shadows, and reduce
it to seven palettes and at most 440 tiles. One room, one bank: tiles, map, colours, light states, walls, broken scenery.
The outermost row and column of every room are solid but for the gates: half out of the picture, neither shots nor bites would find a marine.

**Bosses are film.** A giant walks along a track; each step is a picture of the boss standing in the lit room.
17 rows of the map are sent at once, enough for the old place and the new one after a step. After a far jump they aren't: then the
new place gets them, and what is left of the old picture is cleaned from the room's map one picture earlier. `test/ghosts.py` compares
every place of the map in video memory with what belongs there, in every picture of a whole fight with each giant and in all 54 rooms.

**Sound.** The wave channel plays bass, and samples at 8192 Hz for drums, roars and the suit's voice. The timer runs at
256 Hz and also paces the link cable.

**A step that comes too late is not drawn.** When the game has fallen behind by more than it can make up, a step is worked out but
not drawn, so no time is lost: at most two steps in a row stay unseen. The list of copies waits with it. `test/pace.py` counts how
often that happens.

**Memory.** Variables 0xCA00 to 0xCFFF; bank 1 holds the maps, colours, saved game and records; bank 2 the giant's map.
The build stops when the variables would run into something else.

**Saves.** Every record has two places, a counter and a sum, and the older place is written first; pulling the plug at
any byte leaves the last good one. Three records: the game for one, the game for two, and the scores.

**Link play** is lockstep: both consoles run the same steps from the same pads and the same random numbers. The console
that gives the clock sends one byte at 512 Hz. Only 33 byte values mean anything, chosen by `tools/link_codes.py` so that
no single wrong or lost bit turns one into another that would be believed. After a damaged byte the line stays quiet
until both are at the start of a byte again. Every eight steps the consoles compare a sum of the game. A console that runs almost a frame ahead of
the other would wait for the other's pads at every step; it lets one frame pass, once, and then neither waits. `test/link.py` compares
the memory of both after every single step.
