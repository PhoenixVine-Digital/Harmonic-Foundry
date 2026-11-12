# Harmonic Foundry

An open world of floating block islands where you mine materials, craft machines and build factories that make music. Written in Hot Chocolate on the
engine stdlib (`voxel`, `audio`, `ui`, `graphics`).

Run: `./gradlew run` (needs `HotChocolate` built next to it).

- WASD walk, Space jump, right-drag orbit, wheel zoom.
- Hotbar 1-0 (blocks, belt, source, pluck, bell), `-` synth, `=` the area marker. Click places, F digs or picks a machine back up, R rotates, P pauses, U removes the area you stand in.
- Craft machines from stone and ore in the left panel. Source note / period / tempo sliders apply to sources placed next.
- Two music layers: a global bed everywhere, and areas (two corner clicks) that confine the machines inside them to be heard near them only. The player is the listener.
- Saves to `saves/foundry_<seed>.json` (blocks, pockets, machines, areas, tempo, position) every 20 s when changed and on exit.
- Test hooks: `HF_SEED`, `HF_DEMO`, `HF_MUTE`, `HF_LOG`, `HF_SNAPSHOT(_FRAME)`, `HF_AUTOCLOSE`.

Next: missions asking for specific music, synth and MIDI instruments.
