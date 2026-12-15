# Building the DLL of FG_civil_bastien

## chanim.dll

`chanim.dll` is compiled from `chanim.cpp`, in this folder.

Install the Visual Studio Build Tools (C++, x64), open a command prompt in this folder and run:

    call "<Visual Studio>\VC\Auxiliary\Build\vcvars64.bat"
    cl /nologo /O2 /MD /EHa /W3 /LD "chanim.cpp" /Fo".\\" /Fe:"chanim.dll" /link /NOLOGO

`<Visual Studio>` is the installation folder of the Build Tools. Put the compiled `chanim.dll` at `bin/chanim.dll` in the mod's folder, where the mod loads it.

## What this does and does not show

This is the source and the command the workshop compiles the published DLL with. A binary cannot be proved equal to a source: the build is not reproducible, so a DLL you compile will not be byte for byte the published one. What is offered is the source, the command and, in `release.json`, the fingerprint of the source the release was made from.

The version text a DLL reports is raised only when the DLL itself changes, so it can be older than the version of the mod: a release that changed only the Lua scripts carries the same DLL as the one before.
