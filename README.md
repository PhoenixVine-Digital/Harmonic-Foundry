# Harmonic Foundry

An open world of floating block islands where you mine materials, craft machines and build factories that make music. Written in Hot Chocolate on the
engine stdlib (`voxel`, `audio`, `ui`, `graphics`).

Run: `./gradlew run` (needs `HotChocolate` built next to it).

- WASD walk, Space jump, right-drag orbit, wheel zoom.
- Hotbar 1-0 (blocks, belt, source, pluck, bell), `-` synth, `=` sequencer, `[` MIDI player, `]` the area marker. Click places, F digs or picks a machine back up, R rotates, P pauses, U removes the area you stand in.
- Craft machines from stone and ore in the left panel. Source note / period / tempo sliders apply to sources placed next.
- Two music layers: a global bed everywhere, and areas (two corner clicks) that confine the machines inside them to be heard near them only. The player is the listener.
- Saves to `saves/foundry_<seed>.json` (blocks, pockets, machines, areas, tempo, position) every 20 s when changed and on exit.
- Under water (camera in the water) everything is muffled; swimming with the camera above gets half of it.
- Water: a sea under the islands (fall in and you swim: Space rises); its floor has sandbars and ore. Water is drawn stippled so you see through it.
- You are a rigged character (`assets/models/puppet.glb`, made by `tools/make_puppet.py`): it turns to face where you go, walks when you move (its steps matched to your speed, on land and wading, so the feet stay planted), and its feet land on the block under each of them (inverse kinematics: on a step edge one foot reaches down, and the hips lower toward it), idles when you stop, strikes a jumping pose in the air, swings a pick arm while you dig, reaches forward each time you place a block, machine or area corner, and waves when you press V (the last three are masked layers on the right arm, over whatever the body is doing). It casts a shadow like everything else.
- Light: the sun casts shadows (36 blocks round you), and an instrument that has just played lights up its surroundings in the colour of its note.
- Loading: the window opens at once with a loading screen (a progress bar) while background workers make the world round you; the character and the sounds are read in the background too, and arrive a moment later (until the character arrives you are two boxes; a sound that has not arrived is not played). `HF_ASYNC=1` uses all of this even in a snapshot run (normally those make everything at once, so pictures come out the same every time).
- Runs on the engine shell (`use engine;`): a distance haze and darker corners come from its post effects.
- Test hooks: `HF_SEED`, `HF_DEMO`, `HF_MUTE`, `HF_LOG`, `HF_DROP` (start under the islands), `HF_WALK` (walk forward by itself and wave at frame 60), `HF_POSE=jump|dig|place` (do that on its own, for pictures), and the engine's `ENGINE_SNAPSHOT` (`ENGINE_SNAPSHOT_FRAME`), `ENGINE_AUTOCLOSE`, `ENGINE_VSYNC=0`, `ENGINE_STATS=1`, `ENGINE_POST=off`, `ENGINE_MUTE=1`.

Next: missions asking for specific music, synth and MIDI instruments.

## Sequencer and MIDI player

- **Sequencer** (`=`): a source that plays an 8-step pattern instead of one note. Set steps in the Foundry panel (1:3 means step 1 plays note 3, `-` is a rest); new sequencers copy the pattern. Press E on a placed sequencer to edit it live.
- **MIDI player** (`[`): plays a whole song, one step (an eighth note) per beat, all notes of a step at once, with the voice you picked (pluck, bell, saw, square, triangle). The area marker is now `]`.
- Songs: `python tools/make_songs.py` writes two examples to `assets/midi` and converts every `.mid` there into `assets/songs.json`. Drop your own files in and run it again.

## The instruments' sounds

The five instruments (pluck, bell, and the synth's saw, square and triangle) are made by the engine's synthesizer when the game starts: forty notes (eight notes of C major from middle C on each), rendered on worker threads while the world is made, so starting costs next to nothing. `instrument_patches()` in `src/main/hc/Main.hotc` describes them. Tune them while playing with the console (the backtick key): `patch <voice 0-4> <setting> <number>` with a setting of attack, decay, sustain, release, cutoff, resonance, detune, pluck, fm, gain or vibrato makes the notes again at once (`patch 1 decay 3` for a longer bell). `HF_WAV_NOTES=1` plays the recorded note files in `assets` (`tools/make_notes.py`, `tools/make_synth.py`) instead, as the game did before. The console's `record <file.wav> [seconds]` writes what you hear to a file.

## The pockets bar and the item grid

The bar at the bottom is a grid of fifteen places, one for each kind of thing (blocks, ores, machines, the decor block), each showing how many you have (red at none). Click a place or press 1 to 9, 0, - = [ ] to choose it; drag one place onto another to swap them. Press **I** for a panel with every kind of thing: drag one from there down to a place on the bar to put it there (it changes places with what was there). The arrangement is kept in the settings file (`hotbar`). `HF_ITEMS=1` starts with that panel open; `HF_SELFTEST=1` checks the rearranging functions and exits.

## How the machines are kept

Every machine is an entity on an engine `Stage` (kind "machine", its cell as its place, and `kind`, `dir`, `note`, `period`, `count`, `item`, `fx`, `fz`, `step`, `p0` to `p7` as settings), and the save file (layout 2) holds that stage as it is, so anything added to a machine later is saved without more code. Belts keep the notes on them across a save. The areas (the music zones) are entities on the same stage, kind "area": the centre is the place and `hx` `hy` `hz` (half sizes) and `fade` are settings; the save is layout 3. Saves from before (layout 1: a list of machines and a flat list of numbers for the areas; layout 2: machines on the stage and the flat areas) still load. Freed places on the stage are reused lowest first, so after a save and load things come back in a steady order (the number of an area, as in "area 2", can change if earlier ones were removed and others made). A machine's number in the code is its place in the order they were made; it goes down by one when an earlier machine is removed. Each beat works on a plain-list copy of the machines and writes the changes back at the end.

## Time

The walk (gravity, jumping, collisions) runs in fixed steps of a sixtieth of a second through the engine's simulation clock, so it plays the same at any frame rate; the character is drawn at the blend of the last two steps. The factory ticks on exact frames of the audio clock (`BeatTicker`), also independent of the frame rate. The world streams in on worker threads, with a small time budget per frame for putting finished pieces in.

## With a controller

Everything can be done with a controller (the keys and buttons are all in the Controls panel and can be changed): left stick walks, A jumps, right stick turns the camera, D-pad left and right zoom, left trigger or X digs or picks up a machine, right trigger places the hotbar item, B turns what is placed, LB and RB pick the hotbar item, D-pad up opens every item, D-pad down edits the sequencer aimed at, Y shows the crafting list, Back pauses, pressing the right stick removes the area stood in, pressing the left stick waves. While the controller is the last thing used there is no pointer: the aim follows the camera's line of sight from the character's head, and the help panel lists the buttons. Start works the panels (a purple ring: D-pad moves it, A presses, X lifts an item in the hotbar or the all-items list and puts it down on another slot, B or Start goes back to the world); editing a sequencer turns that on by itself. The keyboard way of working the panels moved from Tab to F1, because Tab shows the crafting list.

## Making things inside the game

F2 opens the instrument editor: pick an instrument (pluck, bell, saw, square, triangle), change any setting of its sound in four tabs, start from a preset, and press 'hear a note'. When a slider is let go the instrument's eight notes are made again at once, and the changes are kept in `instruments.json` beside the saves and loaded the next time (an instrument not in the file, or a setting missing from it, keeps the game's own). A sequencer's pattern is 4, 8 or 16 steps (the tabs above the grid; 16 is two lines of 8, and the machine in the world shows as many bars) in a grid of steps by notes: click a cell to put a step on that note, click it again for a rest; the step just played is marked. The same editor panel, the step grid and a model viewer (`MARSHMALLOW_VIEWER=assets/models/bumpy.glb ./gradlew run` in Marshmallow: it turns a model with its facts beside it and changes when the file is saved) are in the engine's `editors`, `ui` and `engine`.

## Packaging

`./gradlew dist` makes `build/package/HarmonicFoundry-<version>.zip` (about 36 MB with its own Java runtime, so the player needs nothing installed; `-PgameVersion=1.0.0` sets the version, `-PbundleJre=false` leaves the runtime out and needs Java 17 on the player's machine); `./gradlew packageGame` makes the folder it is zipped from. The folder has `HarmonicFoundry.bat` (Windows) and `HarmonicFoundry.sh` (Linux, macOS), `lib`, `assets`, `version.txt` (version, git commit and time of the build, shown in the window title and the F3 overlay) and README.txt. If the game stops with an error it adds a report to `crash.log` in its folder (version, machine, the error with its stack) and the launcher says so. Saves and settings go in a `saves` folder beside it. The libraries are those of the machine that builds it, so build a Windows package on Windows; the `.sh` launcher has not been run on Linux or macOS. `HF_CRASH_TEST=1` stops the game with an error at once, to see a report.

## A Windows program to give to someone

`./gradlew distExe` makes `build/package/HarmonicFoundry-<version>-windows.zip`: a folder with `Harmonic Foundry.exe` (it has the game's icon and carries its own Java, so nothing needs installing; about 36 MB zipped). Unzip it first and run the .exe. Windows will probably say it does not know the program (it is not signed): More info, then Run anyway. Saves and `crash.log` are in the `app` folder inside it. If the game stops with an error a window says so. The .exe starts the game a second time as a Java program of its own, in the right folder (`relaunch_in_app_dir` in the engine's `crash` module), because a program started by an .exe does not run in its own folder and the game reads its assets relative to where it runs. The icon is made by `python tools/make_icon.py` (`packaging/icon.ico`). It needs a graphics card with OpenGL 3.3 or newer.

## The thing editor

F4 opens the thing editor: a Hierarchy panel with every machine and area as a tree (arrow opens what hangs from a thing, right-click for a menu: add a child, duplicate, set the parent, detach, delete with a question first) and a Properties panel for the one selected: name, tags, place (whole numbers: it is a block world), turn and every setting of the machine (kind, direction, note, period, the steps of a pattern...) as a number, text or tick box, with a way to add or remove settings. Q on a machine in the world selects it (a purple frame shows which); changes take effect at once, are saved, and every one can be undone with the undo button. Machines are named by what they are (source, belt, pluck, bell, synth, sequencer, midi player); machines from older saves keep the name they had.

## The rules are data

`assets/content.json` holds what used to be in code: the pockets the player starts with, what the machine items are called, how many seconds each block takes to dig, the recipes (what they make, how many, what they cost) and the missions (title, what they count, how many, what they give). Run from the source (`./gradlew run`) the game watches the file: save it and the new rules are used at once; if the file has mistakes the old rules stay and the first three problems are shown in the Foundry panel (all of them in the console), each with where it is (`missions[3].stat: 'hitz' is not known (did you mean 'hits'?)`). A packaged game reads the file when it starts and stops with the list if it is wrong. A mission counts one of: hits, pluck_notes, bell_notes, synth_notes, notes_all, chords, instruments_in_area, things, or `built` with a `kind` (source, belt, pluck, bell, synth, sequencer, midi player). The starting pockets are used for a new game only. `HF_CONTENT=other.json` reads another file.
