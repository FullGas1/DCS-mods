[← All mods](https://fullgas1.github.io/DCS-mods/) <!-- catalogue-link -->

# BrancardV2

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

1. Download the latest `BrancardV2` archive from the [releases](../../../releases).
2. Quit DCS.
3. Extract it into `Saved Games\DCS...\`, the folder that holds `Config` and `Logs`. The folders that already
   exist are completed, the missing ones are created.
   - With 7-Zip or WinRAR: copy the archive into that folder, then "Extract Here".
   - With Windows alone: "Extract All", and remove the last part of the proposed destination, the folder
     named after the archive.
4. Start DCS.

That is all: no mission needs a script of its own. The archive adds:

```
Mods\tech\BrancardV2\             the mod
Scripts\Hooks\FG_mods_hook.lua    loads its script in every mission, shared by all FG mods
```

If `FG_mods_hook.lua` is already there, replace it.

To uninstall, delete `Mods\tech\BrancardV2`. Delete the hook too if you have no other FG mod.

## Usage

In the mission editor, place a ground unit `Y_FG_Brancard_v2` and give it a route. Its waypoint speed is the
walking speed: about 3 km/h gives a calm carrying pace.

To hide the red cross patches, run `brancardShowPatch = false` from a `DO SCRIPT` action.

## Limits

- **Multiplayer: the driver runs on the host only.** It runs on the machine that runs the mission: in single
  player, everything is animated. On a server, the players who join are not reached by the driver; what they see
  has not been checked yet. The civilian characters, built the same way, show their players the basic walk only.
- Made for walking speeds, up to about 6 km/h.
- Tried off road, with a `Go To Waypoint` loop. Not tried: on road, several of these units in one group.
- The mod contains a small DLL, `bin\chanim.dll`, which plays the animation through one function of the DCS
  engine. A DCS update can break it: the unit then still shows and moves, but slides and freezes mid-step.
- Windows keeps a loaded DLL locked: quit DCS before updating the mod.

The source of this mod's DLL is published in [source](source/), with its MIT licence ([LICENSE](source/LICENSE)) and the command that compiles it ([BUILD.md](source/BUILD.md)).
