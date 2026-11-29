# Thu'um — Midair Shouts and Undelayed Shout Voice

Shout while jumping or falling, using the real vanilla shouts. No replaced spells, no fake effects.
The shout voice also no longer lags behind when you are out of breath or getting hit.

## Features

### Shout in midair
Skyrim refuses to start a shout while you are in the air. Other mods work around this by casting
the shout's spells from a script, which loses the animation and often the voice.

Thu'um does it differently. When you press Shout in the air, it slides an invisible vanilla collision
plate under your feet, so the game sees solid ground, and presses the Shout key for you. The game then
performs a completely normal shout:

- vanilla shout spells, animation, voice and visual effects;
- the number of words follows how long you hold the key, exactly like on the ground;
- the normal shout cooldown applies;
- Whirlwind Sprint works in the air too, since it starts from the plate.

On the ground nothing changes: the game handles shouts as usual. The plate is removed 1.6 seconds
after the shout starts.

### Shout voice without delay
In Skyrim the shout words are spoken as dialogue lines (topics `Shout01a`, `Shout01b`, `Shout02` and
`Shout03` of the `VoicePowers` quest). Out-of-breath panting and hit grunts are dialogue lines of the
same priority, so when you sprint with Shift until you are exhausted, or take a hit, the second and third
words wait until the panting is over.

Thu'um raises the priority of the shout topics from 50 to 100, so the shout voice interrupts panting
and grunts instead of waiting behind them.

## Requirements
- Skyrim Special Edition / Anniversary Edition
- SKSE64

## Installation
Install with a mod manager. `Thuum.esp` is flagged as ESL and does not use a load order slot.

Load `Thuum.esp` **after** any mod that edits the shout dialogue topics (for example Thunderchild,
Wyrmstooth, USSEP and conflict-resolution patches), otherwise its topic priority change is overridden.

## Compatibility
- Works with any shout: vanilla, DLC and modded shouts, since the game performs the shout itself.
- Not needed together with other midair-shout mods (Mid Air Shouts, Air Dash Whirlwind Sprint);
  use one or the other.
- Whirlwind Sprint delayed-voice fixes are not needed: this mod fixes the same problem at its cause.

## Files
- `Thuum.esp` — invisible plate activator `ThuumAirPlate`, quest `ThuumQuest` (player alias with the
  script), overrides of the four shout dialogue topics.
- `Scripts/ThuumAirShoutAlias.pex` — the script; source in `Source/Scripts/ThuumAirShoutAlias.psc`.

## Building from source
- Script: compiled with [Caprica](https://github.com/Orvid/Caprica) (`-g skyrim`), importing the SKSE
  script sources and the vanilla script sources.
- Plugin: `python build_plugin.py`. The shout topics are copied from the plugin that currently wins
  them in your load order (`WINNER` in the script) before the priority is changed.

## Credits
- Author: fess932
- Invisible collision mesh: vanilla Skyrim (`markers\misc\invisiblecollision01.nif`).
