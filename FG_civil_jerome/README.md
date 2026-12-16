[← All mods](https://fullgas1.github.io/DCS-mods/) <!-- catalogue-link -->

# FG_civil_jerome

![A civilian man standing still, facing the camera](media/FG_civil_jerome_idle.gif)

![A civilian man walking across the view](media/FG_civil_jerome_walk.gif)

## Description

A civilian man for DCS World, as a ground unit, `Y_civil_jerome`. He follows his route like any other unit: give him waypoints
and he walks them, at the speed set on each.

- He walks by the distance he covers, so he follows any waypoint speed, and turns corners by walking round them.
- Standing, he waits by himself: he breathes, shifts his weight, looks around, and now and then clasps his hands in front of him.
- Killed, he falls.
- Draw argument 99 set to 1 hides the model.

## Installation

1. Download the latest `FG_civil_jerome` archive from the [releases](../../../releases).
2. Quit DCS.
3. Extract it into `Saved Games\DCS...\`, the folder that holds `Config` and `Logs`. The folders that already
   exist are completed, the missing ones are created.
   - With 7-Zip or WinRAR: copy the archive into that folder, then "Extract Here".
   - With Windows alone: "Extract All", and remove the last part of the proposed destination, the folder
     named after the archive.
4. Start DCS.

That is all. The archive adds:

```
Mods\tech\FG_civil_jerome\     the mod
Scripts\Hooks\FG_mods_hook.lua    loads its scripts in every mission, shared by all FG mods
```

If `FG_mods_hook.lua` is already there, replace it.

To uninstall, delete `Mods\tech\FG_civil_jerome`. Delete the hook too if you have no other FG mod.

## Usage

In the mission editor, add a ground group of the unit `Y_civil_jerome` (category Infantry) and give it waypoints.

On a machine without the hook (a dedicated server, for instance), add the scripts to the mission so that the
host shows the animations: trigger `ONCE`, condition `TIME MORE 1`, actions `DO SCRIPT FILE`
`Scripts\FG_character.lua`, then `Scripts\FG_characters_driver.lua`. See "Multiplayer" for what the players
see.

## Multiplayer

The animations are drawn by a script that runs on the machine that runs the mission. Only that machine shows
them: in single player, everything; on a server, the host only.

A player who joins a server sees the unit and its route, with the basic walk of DCS: no waiting, no gesture, no
fall of the mod, and a character may stop with a foot in the air. Installing the mod or the hook on the player's
machine does not change this.

A version that animates the characters on every machine is in preparation.

## Source and licence

The body and its textures are the avatar `Business_Male_01` of the [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox)
library (MIT licence, carried in the archive as `LICENSE_Rocketbox.txt`), reduced and posed by FullGas. The mod
itself is FullGas's.

The source of this mod's DLL is published in [source](source/), with its MIT licence ([LICENSE](source/LICENSE)) and the command that compiles it ([BUILD.md](source/BUILD.md)).
