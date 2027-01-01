[← All mods](https://fullgas1.github.io/DCS-mods/) <!-- catalogue-link -->

# FG_civilian_Men

**[Download version 1.0.0 (ZIP)](https://github.com/FullGas1/DCS-mods/releases/download/FG_civilian_Men-v1.0.0/FG_civilian_Men-1.0.0.zip)**

## Description

Ten civilian men for DCS World, as ground units. Each follows his route like any other unit: give him waypoints
and he walks them, at the speed set on each.

- He walks, or runs when his unit goes fast, by the distance he covers.
- Standing, he waits by himself: he breathes, shifts his weight and looks around.
- Killed, he falls.
- Draw argument 99 set to 1 hides the model.

## The ten men

`Y_civil_thomas`, waiting and walking. All ten walk, run, wait and fall in the same way; each has a gesture of his own.

![The civilian man Y_civil_thomas, waiting on the left and walking on the right](media/FG_civilian_Men_waiting_walking.gif)

The nine others: the unit name of each is `Y_civil_` followed by the name under the picture.

![Nine civilian men standing side by side: bastien, benoit, cedric, eric, jerome, nathan, pierrot, romain, xavier](media/FG_civilian_Men_others.png)

## Installation

1. Download the latest `FG_civilian_Men` archive from the [releases](../../../releases).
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
A waypoint at **4 km/h** (2.2 kt) makes him walk, at **11 km/h** (6 kt) run. Avoid speeds around 5 km/h (2.7 kt).

In a group of several men, DCS gives each its own speed to hold the formation, so that some may walk while others
run.

The animations need the hook the pack installs. A server, dedicated or not, needs the pack installed on it too.

## Multiplayer

A player who joins a server installs the pack too, in the same version as the server. A player without it can still
join, but sees a Leopard-2 tank in the place of each man.

## Source and licence

The bodies and their textures are avatars of the [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox)
library (MIT licence, carried in the archive), reduced and posed by FullGas. The mods themselves are FullGas's.

## What the pack holds

| Mod | Units | Version |
|-----|-------|---------|
| FG_civil_bastien | `Y_civil_bastien` | 0.5.1 |
| FG_civil_benoit | `Y_civil_benoit` | 0.5.1 |
| FG_civil_cedric | `Y_civil_cedric` | 0.5.1 |
| FG_civil_eric | `Y_civil_eric` | 0.5.1 |
| FG_civil_jerome | `Y_civil_jerome` | 0.5.1 |
| FG_civil_nathan | `Y_civil_nathan` | 0.5.1 |
| FG_civil_pierrot | `Y_civil_pierrot` | 0.5.1 |
| FG_civil_romain | `Y_civil_romain` | 0.5.1 |
| FG_civil_thomas | `Y_civil_thomas` | 0.5.1 |
| FG_civil_xavier | `Y_civil_xavier` | 0.5.1 |

- It installs these folders in `Mods\tech`: `FG_civil_bastien`, `FG_civil_benoit`, `FG_civil_cedric`, `FG_civil_eric`, `FG_civil_jerome`, `FG_civil_nathan`, `FG_civil_pierrot`, `FG_civil_romain`, `FG_civil_thomas`, `FG_civil_xavier`.
- If you use a mod manager and installed some of these mods on their own, disable them first.
- Players who join a server need the pack too.
- The old pack `ESCA-8ECV` replaces eric, jerome, nathan and pierrot. Disable it to get the new men.
