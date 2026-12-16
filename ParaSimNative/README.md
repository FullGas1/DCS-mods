[← All mods](https://fullgas1.github.io/DCS-mods/) <!-- catalogue-link -->

# ParaSimNative

![A C-130 has just dropped paratroopers: their canopies open behind it over Batumi](media/ParaSimNative_paradrop.gif)

## Description

Paratroopers that really jump. ParaSimNative drops **groups of real DCS infantry units by parachute from an
aircraft**, AI or player, using only DCS's own built-in paradrop mechanism.

- The canopy opens at once and the descent takes about 4.3 m/s, with wind drift.
- DCS shows its own stock "pilot under canopy" model, so every player sees the same thing and no client needs
  to install anything.
- On the ground the **original group is rebuilt** under its name, with its unit types and unit names, each unit
  at its own landing point. A signal (callback and DCS event) tells the calling script, which then gives the
  group its orders.
- No MIST, no extra 3D model, no new unit definition; `MissionScripting.lua` can stay sanitized.

It is a tool for mission scripts, not a unit to place in the editor: [CTLD](https://github.com/VEAF/CTLD) uses it
for its animated troop parachute.

## Installation

Install it on the machine that **runs the mission**: the server in multiplayer, or your own PC in single player.

1. Download the latest `ParaSimNative` archive from the [releases](../../../releases).
2. Quit DCS.
3. Extract it into `Saved Games\DCS...\`, the folder that holds `Config` and `Logs`. The folders that already
   exist are completed, the missing ones are created.
   - With 7-Zip or WinRAR: copy the archive into that folder, then "Extract Here".
   - With Windows alone: "Extract All", and remove the last part of the proposed destination, the folder
     named after the archive.
4. If you had ParaSimNative 0.3.0 or older, **delete `Scripts\Hooks\ParaSimNative_hook.lua`**: extracting does
   not remove it, and two hooks would load the module twice.
5. Start DCS.

That is all: no mission needs a script of its own. The archive adds:

```
Mods\tech\ParaSimNative\          the mod
Scripts\Hooks\FG_mods_hook.lua    loads its module and API in every mission, shared by all FG mods
```

If `FG_mods_hook.lua` is already there, replace it.

To uninstall, delete `Mods\tech\ParaSimNative`. Delete the hook too if you have no other FG mod.

### Check that it works

After loading a mission, `Logs\dcs.log` must contain:

```
FGMods (Main): ParaSimNative: loaded (1 native module(s), 1 script(s))
SCRIPTING (Main): [ParaSimNative] mission API loaded, version 0.3.5
```

In a script, `ParaSimNative.ready()` returns `true`, or `false` and the reason. The README of the archive says what
each reason means and what to do.

### Restricted servers

This concerns you only if `Config\autoexec.cfg` sets `net.allow_unsafe_api` or `net.allow_dostring_in`; without that
file there is nothing to do. If it sets either of them, put these entries in both lists, besides yours:

```lua
net.allow_unsafe_api  = { "userhooks", "scripting" }
net.allow_dostring_in = { "mission", "gui" }
```

`"scripting"` lets any mission script run code in the other Lua states of DCS: allow it only if you trust the missions
your server runs. Without it ParaSimNative cannot work.

## Using it from a mission script

```lua
if ParaSimNative and ParaSimNative.ready and ParaSimNative.ready() then
  local drop, err = ParaSimNative.dropGroup('C-130 #1', {
      name  = 'Para_Group_1',
      units = { { type = 'Soldier M4', name = 'Para_Group_1_1' }, { type = 'Soldier M4', name = 'Para_Group_1_2' } },
  }, { onGroupLanded = function(result) end })
end
```

Check availability when you drop, not when the mission starts: the API is injected after the mission has loaded.

- [Integration contract](docs/INTEGRATION.md): what the API guarantees, what it leaves to the calling script,
  the pitfalls found in testing.
- [Example calling script](docs/examples/ParaSimNative_example_group.lua): boarding, drop, route after landing.
- [Guide in French](docs/README_fr.md).

## Limits

- The descent rate is set by DCS and is the same for every paratrooper.
- `Unit:inAir()` returns `false` during the descent: use the signal.
- The rebuilt units are new DCS objects with the same names: look them up by name after the signal.
- The module relies on functions inside DCS and checks them before use. If a DCS update changes one,
  `ParaSimNative.ready()` returns `false` with the reason and nothing is dropped, until a new release.
- 0.3.2 was tried on DCS 2.9.33.31054.

## New in 0.3.2

- A jump DCS refuses no longer loses the soldier: he stays on the ground with his group, and native drops stop for the
  mission so that the calling script falls back to its own drop.
- The engine functions called by position are checked before any call.
- A group is no longer held for ever by a paratrooper never seen landing.
- The `autoexec.cfg` entries a restricted server needs are named and documented.

Thanks to The-Skull (BFR servers), who reviewed 0.3.1, measured the problems and proposed the fix
([issue 21](https://github.com/FullGas1/DCS-mods/issues/21)).

The source of this mod's DLL is published in [source](source/), with its MIT licence ([LICENSE](source/LICENSE)) and the command that compiles it ([BUILD.md](source/BUILD.md)).
