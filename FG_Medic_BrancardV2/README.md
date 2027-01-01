[← All mods](https://fullgas1.github.io/DCS-mods/) <!-- catalogue-link -->

# FG_Medic_BrancardV2

![Two stretcher bearers walking with a wounded soldier](media/brancard_walk.gif)

## Description

An animated stretcher team for DCS World: two bearers carrying a wounded soldier, as a ground unit that
follows its route like any other.

- The bearers walk in step with the unit, at the speed set on its waypoints.
- On a sharp turn the front bearer pivots on the spot while the rear one walks round them.
- The wounded soldier moves now and then: head, arms, legs.
- Red cross patches on the bearers' arms, which a mission can hide.

Tried with DCS 2.9.32.

## Installation

1. Download the latest `FG_Medic_BrancardV2` archive from the [releases](../../../releases).
2. Quit DCS.
3. Extract it into `Saved Games\DCS...\`, the folder that holds `Config` and `Logs`. The folders that already
   exist are completed, the missing ones are created.
   - With 7-Zip or WinRAR: copy the archive into that folder, then "Extract Here".
   - With Windows alone: "Extract All", and remove the last part of the proposed destination, the folder
     named after the archive.
4. Start DCS.

That is all: no mission needs a script of its own. The archive adds:

```
Mods\tech\FG_Medic_BrancardV2\    the mod
Scripts\Hooks\FG_mods_hook.lua    loads its script in every mission, shared by all FG mods
```

If `FG_mods_hook.lua` is already there, replace it.

To uninstall, delete `Mods\tech\FG_Medic_BrancardV2`. Delete the hook too if you have no other FG mod.

## Usage

In the mission editor, place a ground unit `FG_Medic_BrancardV2` and give it a route. Its waypoint speed is the
walking speed: about 3 km/h gives a calm carrying pace.

To hide the red cross patches, run `brancardShowPatch = false` from a `DO SCRIPT` action.

## Limits

- **Multiplayer: the driver runs on the host only.** It runs on the machine that runs the mission: in single
  player, everything is animated. On a server, the players who join are not reached by the driver; what they see
  has not been checked yet. The civilian characters are animated for them.
- Made for walking speeds, up to about 6 km/h.
- Tried off road, with a `Go To Waypoint` loop. Not tried: on road, several of these units in one group.
- The mod contains a small DLL, `bin\chanim.dll`, which plays the animation through one function of the DCS
  engine. A DCS update can break it: the unit then still shows and moves, but slides and freezes mid-step.
- Windows keeps a loaded DLL locked: quit DCS before updating the mod.

## Changes in 2.0.0

The mod was `BrancardV2` and its unit `Y_FG_Brancard_v2`. The unit is now `FG_Medic_BrancardV2`, shown
`Y_Medic_BrancardV2 (stretcher)`: **a mission that places the old unit has to place the new one**. If you install
from the archive, delete `Mods\tech\BrancardV2`.

Draw arguments that moved: the towed part 50 to 59, the heading 59 to 50, the wounded's gestures 51-57 to 63-69.
After an about-face the team now catches its unit up faster, and no longer slides or marches on the
spot. It also trembles less while its unit spins before a turn.

New: 51 and 52 place the figure up to 3 m forward and to the left, 99 hides the model.

## Credit

The bearers' body and its textures are made from "Tactical Response" by ZOSK Studios (CC BY 4.0), reduced
and posed by FullGas: https://sketchfab.com/3d-models/free-download-tactical-response-f3c252e60843444ba2d9bfb148e20bf6
