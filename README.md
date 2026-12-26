# Caveman2Cosmos with the Horizons content pack

A personal build of [Caveman2Cosmos](https://github.com/caveman2cosmos/Caveman2Cosmos) (C2C), the large mod for
Civilization IV: Beyond the Sword, extended with the **Horizons** content pack, the **FutureBuildings** module and a
rebuilt game engine DLL.

The base mod is the work of the Caveman2Cosmos team and its many contributors; see `CHANGELOG.md`. Horizons,
FutureBuildings and the engine changes were made with Claude.

## Install

You need Civilization IV: Beyond the Sword and [Git LFS](https://git-lfs.com) (the four large `Assets/C2C*.FPK` files are
stored with it; GitHub's "Download ZIP" may contain only small placeholders for them).

```
git lfs install
git clone -c core.longpaths=true https://github.com/jeff8765/C2C.git Caveman2Cosmos
```

Put the folder into `Beyond the Sword\Mods` and keep the name `Caveman2Cosmos`. Only `Assets`, `PrivateMaps`, `PublicMaps`,
`Resource`, `UserSettings` and the files beside them are needed to play. `HorizonsDev` can be deleted, or should at least be set
to *hidden* in Windows: the game looks through every visible file in the mod folder when it starts.

## What is where

| Folder | Content |
|---|---|
| `Assets` | the mod as the game loads it: XML, Python, art, sounds, engine DLL |
| `Assets/Modules/Horizons` | data files of the Horizons pack |
| `HorizonsDev/content` | plans, decisions and research notes of each round |
| `HorizonsDev/tools`, `staging`, `final` | generators, checks and installers of the pack, and what they produce |
| `HorizonsDev/art` | the 2D painter and the full-size masters of the pictures |
| `HorizonsDev/art3d` | the 3D model tools, scenes and finished models |
| `HorizonsDev/engine` | patches and build scripts of the engine DLL |
| `HorizonsDev/bench` | automatic test runs in the real game |

Not included: backups, test-run output, save games, older engine builds, downloaded web pages and renders that the tools can make again.
Paths inside the scripts point to the PC they were written on.
