[← All mods](https://fullgas1.github.io/DCS-mods/) <!-- catalogue-link -->

# FG_civilian_Women

**[Download version 1.0.0 (ZIP)](https://github.com/FullGas1/DCS-mods/releases/download/FG_civilian_Women-v1.0.0/FG_civilian_Women-1.0.0.zip)**

## Description

Ten civilian women for DCS World, as ground units. Each follows her route like any other unit: give her waypoints
and she walks them, at the speed set on each.

- She walks, or runs when her unit goes fast, by the distance she covers.
- Standing, she waits by herself: she breathes, shifts her weight and looks around.
- Killed, she falls.
- Draw argument 99 set to 1 hides the model.

## The ten women

`Y_civil_lea`, waiting and walking. All ten walk, run, wait and fall in the same way; each has a gesture of her own.

![The civilian woman Y_civil_lea, waiting on the left and walking on the right](media/FG_civilian_Women_waiting_walking.gif)

The nine others: the unit name of each is `Y_civil_` followed by the name under the picture.

![Nine civilian women standing side by side: alison, carla, chloe, clara, claudia, elodie, emma, marion, sarah](media/FG_civilian_Women_others.png)

## Installation

1. Download the latest `FG_civilian_Women` archive from the [releases](../../../releases).
2. Quit DCS.
3. Extract it into `Saved Games\DCS...\`, the folder that holds `Config` and `Logs`. The folders that already
   exist are completed, the missing ones are created.
   - With 7-Zip or WinRAR: copy the archive into that folder, then "Extract Here".
   - With Windows alone: "Extract All", and remove the last part of the proposed destination, the folder
     named after the archive.
4. Start DCS.

If `Scripts\Hooks\FG_mods_hook.lua` is already there, replace it: it is shared by all FG mods.

To uninstall, delete the ten folders `Mods\tech\FG_civil_...`. Delete the hook too if you have no other FG mod.

## Usage

In the mission editor, add a ground group of one of these units (category Infantry) and give it waypoints.
A waypoint at **4 km/h** (2.2 kt) makes her walk, at **11 km/h** (6 kt) run. Avoid speeds around 5 km/h (2.7 kt).

In a group of several women, DCS gives each its own speed to hold the formation, so that some may walk while others
run.

The animations need the hook the pack installs. A server, dedicated or not, needs the pack installed on it too.

## Multiplayer

A player who joins a server installs the pack too, in the same version as the server. A player without it can still
join, but sees a Leopard-2 tank in the place of each woman.

## Source and licence

The bodies and their textures are avatars of the [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox)
library (MIT licence, carried in the archive), reduced and posed by FullGas. The mods themselves are FullGas's.

## What the pack holds

| Mod | Units | Version |
|-----|-------|---------|
| FG_civil_alison | `Y_civil_alison` | 0.5.1 |
| FG_civil_carla | `Y_civil_carla` | 0.5.1 |
| FG_civil_chloe | `Y_civil_chloe` | 0.5.1 |
| FG_civil_clara | `Y_civil_clara` | 0.5.1 |
| FG_civil_claudia | `Y_civil_claudia` | 0.5.1 |
| FG_civil_elodie | `Y_civil_elodie` | 0.5.1 |
| FG_civil_emma | `Y_civil_emma` | 0.5.1 |
| FG_civil_lea | `Y_civil_lea` | 0.5.1 |
| FG_civil_marion | `Y_civil_marion` | 0.5.1 |
| FG_civil_sarah | `Y_civil_sarah` | 0.5.1 |

- It installs these folders in `Mods\tech`: `FG_civil_alison`, `FG_civil_carla`, `FG_civil_chloe`, `FG_civil_clara`, `FG_civil_claudia`, `FG_civil_elodie`, `FG_civil_emma`, `FG_civil_lea`, `FG_civil_marion`, `FG_civil_sarah`.
- If you use a mod manager and installed some of these mods on their own, disable them first.
- Players who join a server need the pack too.
