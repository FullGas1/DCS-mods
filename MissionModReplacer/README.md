[← All tools](https://fullgas1.github.io/DCS-mods/#tools) <!-- catalogue-link -->

# Mission Mod Replacer

**[Download version 1.0.0 (ZIP)](https://github.com/FullGas1/DCS-mods/releases/download/MissionModReplacer-v1.0.0/MissionModReplacer-1.0.0.zip)**

A Windows program for DCS World mission makers: it brings back to life a mission that relies on a mod which is
outdated, lost or broken. It is not a mod: nothing goes into Saved Games.

![The window of Mission Mod Replacer: a mission's units, each with a list of mods and a list of DCS units](media/window.png)

## What it does

- Opens a mission (`.miz`) and lists every unit type it places, known to the tool or not.
- For each one, offers two lists: a mod, or a DCS unit. Only units that may take its place are offered. A unit of a
  former name of a FullGas mod comes with its replacement already chosen.
- Where a mod was renamed and its units were not, replaces the required mod only.
- Writes a **new** mission, `_V2`, `_V3`... next to yours. Your mission is never modified.
- Keeps the names, places, headings, routes and skills. Triggers and scripts take the new type name, and a static's new shape name; what cannot be
  rewritten is listed for you to check.
- Warns you, naming the object, when a script quotes a former name of a unit the mission does not place: it is
  left as it is.
- Remembers your own correspondences, for other authors' mods too, and lets you export and import them.

It speaks English, French and Spanish, and connects to nothing.

## How to use it

1. Download the ZIP of the latest release and extract it where you like.
2. Double-click `MissionModReplacer.exe`.
3. Choose a mission, pick the replacements, review, and write the new mission.
4. Open the new mission in the mission editor and check it before flying it.

## Windows may warn you

The program is not signed. Windows may say it protected your PC: choose *More info*, then *Run anyway*. An antivirus
may hold a new program for a while to check it.

## Limits

- DCS statics are not among the units offered.
- Replacing an aircraft is on trial, tried with helicopters and not yet with planes: the pylons are emptied, rearm it
  in the editor, and check fuel, livery, radios and options.
- A mission records no mod version: the version shown beside a mod is the one to install.
- A lost unit whose category nothing tells is offered every unit of the same kind: check your choice.
- A script loaded from your disk, outside the mission, is not seen.
- It repairs no other problem of a mission.
