# HIVEBREAK 2: ASHFALL

The sequel to [HIVEBREAK](https://github.com/macmus82/hivebreak): a top-down shooter for the ModRetro Chromatic and other Game Boy Color
hardware, for one player or two with a link cable.

**Play it:** download [`dist/Hivebreak2.gbc`](dist/Hivebreak2.gbc) (4 MB, MBC5, battery save, Color only) and open it in a Game Boy
Color emulator, or put it on a cartridge that holds 4 MB.

![Screenshots](docs/img/screens.png)

[Gameplay video with sound](docs/gameplay.mp4)

Tested in SameBoy and on the Chromatic's own published core running as a simulation, but **not yet on a real console or over a real
link cable**.

## The story

Deepwell 9 burned. Cole Brandt and Mara Quill carried the drill logs out, and by morning every world knew that the company, Halden Deep,
had woken the hive on purpose. So Halden shot their ship down over its own city. There was a piece of the hive in the hold.

## Controls: two sticks on one D-pad

| Input | What happens |
|---|---|
| D-pad | Run. It never turns the gun while you fire. |
| Hold B | Fire at a target and keep tracking it in any direction. Let go and press again: next target. |
| Hold A, then turn the D-pad | Your legs keep running the way they went; the D-pad now steers the gun. These shots hit harder and go through. |
| Gun jammed? Tap B on the blue mark | The reload is done at once. Hit its white middle and your shots are half as strong again for three seconds. Miss, and it takes longer. |
| Holding A, tap B | Reload now, before the gun jams. |
| Tap A while running | Dodge. Cole charges and knocks aliens over; Mara slips through anything. |
| Tap A standing still | Cole plants a shield, Mara a sentry gun. |
| Tap B right next to an alien | The cutter: a blade under the barrel holds it for a third of a second, plates and all. A kill cools the gun. |
| Stand still behind something low | Cover: your marine ducks and shots from that side are stopped. Firing brings you up again. |
| SELECT | The other marine jumps in, hits everything near, and the first one rests and heals a little. |
| SELECT when the bar bottom right blinks SEL! | **Skyfire**: a beam from orbit hunts from alien to alien, and every shot in the air turns to gold. |
| START | Pause |

## The air fills up

![A storm of each giant; the Skyfire, a captain, the cutter, cover](docs/img/storms.png)

- **Only the light on your chest can be hit**, about 6 by 8 pixels. A shot that passes close and misses pays: it charges the Skyfire. So
  the dangerous place is also the good one.
- **Storms.** Every giant fills the air twice in its own way, with up to 40 shots at once: wheels, curtains with a hole that wanders, rings that
  overtake each other. Last through it, or hurt the giant enough, and it breaks down: every shot turns to gold and flies to you.
- **Captains.** The strong rooms end with a leader under a skull that has a small storm of its own. It leaves medicine and cores.
- **Dodge through shots**: Cole knocks them back at the aliens, Mara charges twice as fast on them, and time slows down for a moment.
- A blast shuts a nest at once. Every tenth kill in a row is worth a core.

A test bot that looks ahead gets through all twenty storms on both difficulties without firing and without being shot once, so there is always a way.

## Why holding B is not enough

- Guns run hot. Held down too long, a gun jams. The first shots after a pause are the best ones.
- **A jam is a chance.** A bar appears over your marine and something runs along it: tap B when it crosses the blue mark. Light, middle and
  heavy guns have the mark in different places. Hammering B makes it worse.

  ![The gun jams, the marker reaches the blue mark, a perfect reload](docs/img/reload.png)

- Many aliens can't be hurt from the front, some only when their mouth or flower is open.
- Every weapon wants to be used in its own way: put aliens between you and the arc rod, catch the ripsaw, sweep the swarm over
  its targets, burst your own singularity.
- Frozen aliens shatter, burning ones spread the fire, shocked ones pass it on. Freeze with Mara, swap, charge with Cole.
- Measured with a bot over 35 rooms on Easy: playing well clears 30 to 35 of them, running about with fire held 12 (19 to 24 with well
  timed reloads, 9 to 11 when hammering B), standing with fire held 1.

## The game

- Nine areas from the crash site to the thing in orbit, 54 rooms and 10 arenas, each a lit picture of its own.
- 21 kinds of aliens and machines, and ten giants up to the full width of the screen.
- Twelve weapons that you keep, each with three marks, paid for with hive cores in the armoury between areas.
- Nine pieces of evidence. Find them all for the other ending.
- About 50 minutes for a bot on Easy, an hour on Hard. Hard has more aliens, less mercy, and starts the area again (but never the way to a giant twice).
- **Last Stand** (rooms without end) and **Boss Rush** (ten giants on the clock), with records.
- The game saves after every room (on Hard at every area and at the giant's door), and survives being switched off in the middle of a save.

## Two players

Two consoles, a link cable, and the game on both. Choose LINK CABLE on both. Each player has their own screen, for the campaign and both other
modes. Three things only two players can do:

- **Live wire**: near each other, an electric line runs between you and burns what crosses it.
- **Crossfire**: both guns on one target do double damage.
- **Lift**: a fallen partner can be picked up.

If the cable comes out, both consoles say so and each player goes on alone.

![Two consoles, one fight: the live wire between Cole and Mara](docs/img/coop.png)

## Next to the first game

![HIVEBREAK above, HIVEBREAK 2 below](docs/img/compare.png)

The numbers, and where they fell short of the plan, are in [docs/DESIGN.md](docs/DESIGN.md).

## Building

    ./build.sh            quick build -> build/hivebreak2.gbc
    ./build.sh release    thorough optimiser -> dist/Hivebreak2.gbc

It needs GBDK-2020 4.5 (`GBDK_HOME`; by default the copy installed by the ModRetro Chromatic plugin) and Python 3 with numpy, scipy, numba and
pillow (`PYTHON`, by default `build/venv/bin/python`). The first build draws all pictures and plays all music, which takes some minutes;
after that only what changed is made again.

| Folder | Contents |
|---|---|
| `src/` | The game, in C with some assembly |
| `tools/` | Scripts that draw every picture, and make every sound, voice and song |
| `test/` | A bot that plays the game, and the tests |

`test/all.sh` runs the test set (some minutes): every room, screen and giant on both difficulties, all pairs of walking and shooting directions,
saves with the power cut at every byte, every weapon, every storm, captain and low wall, every place of the floor in every picture (nothing may stay there that doesn't belong), two linked consoles with noise on the line, the cable pulled out on every kind of
screen, and how many steps of the game really reach the screen. It needs the SameBoy core as a library: `test/sameboy_core/build.sh <SameBoy checkout>`. `test/chroma.sh` repeats every area, every giant and a storm of each
on the Chromatic's own core, built with `test/chromatic_core/build.sh`. `test/full.py` plays the whole campaign without any help.

## Credits

Everything here was made for this game; all graphics, music, sounds and voices are generated by the scripts in `tools/`. Built with
[GBDK-2020](https://github.com/gbdk-2020/gbdk-2020).
