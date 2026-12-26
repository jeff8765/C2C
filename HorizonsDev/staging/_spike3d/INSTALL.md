# 3D spike: three test landmarks (round 6 "Atlas")

Three temporary natural-wonder features with NEW 3D models made by `HorizonsDev\art3d`:

| feature | model (art folder) | allowed on | what to look for |
|---|---|---|---|
| `FEATURE_PLATY_HZ_TEST_CANYON` "Test Canyon (3D spike)" | `hz_grand_canyon` - striped plateau with a canyon, 5,610 triangles, 512 DXT1 | flat desert, plains, scrub | opaque model; does it fill the plot, does its foot meet the terrain without a visible seam or floating edge |
| `FEATURE_PLATY_HZ_TEST_PILLARS` "Test Pillars (3D spike)" | `hz_zhangjiajie` - 24 sandstone pillars + mist, 5,810 triangles, 512 DXT1 + 256 DXT5 | flat grassland, lush, plains | tall model (94 units, Everest's model is 114); the mist is ALPHA-BLENDED (no depth write): does it sort against units, rivers, forests |
| `FEATURE_PLATY_HZ_TEST_REDSPOT` "Test Storm Spot (3D spike)" | `hz_great_red_spot` - flat storm oval decal, 1,216 triangles, 512 DXT5 | Jupiter (Sol map), desert (to see it in an Earth game) | alpha-blended decal floating 2.5-4 units above the ground: is it visible, does terrain poke through it, does it blend or show a box |

Game files (13): `Modules\Horizons\Horizons_ZZ_CIV4FeatureInfos.xml`, `Modules\Horizons\Horizons_ZZ_CIV4ArtDefines_Feature.xml`,
`XML\GameText\Modules\Horizons\Horizons_ZZ_CIV4GameText.xml` and, under `Assets\art\Terrain\Horizons\<name>\`, each
model's `.nif`, its texture(s) and a 64x64 `<name>_button.dds`. The `.png` previews of what the models should look like
are in `HorizonsDev\art3d\out\<name>\<name>_preview.png`.

## Install (game closed)

Preferred - the staging tool (copies the 3 XML files and the 10 art files, refuses to overwrite anything, writes a
manifest so that `remove` restores the game folder exactly):

    cd "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
    python tools\test_stage.py install _spike3d

(It refuses if another test install is still in place - run `python tools\test_stage.py remove` first - or if the
game is running.) Expected output: `10 art files copied from the batches' Assets/art folders` and
`test install: 13 files (0 stand-in pictures; ...)`.

Equivalent by hand (PowerShell):

    $M = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
    $S = "$M\HorizonsDev\staging\_spike3d"
    Copy-Item "$S\Modules\Horizons\Horizons_ZZ_*.xml" "$M\Assets\Modules\Horizons\"
    Copy-Item "$S\XML\GameText\Modules\Horizons\Horizons_ZZ_CIV4GameText.xml" "$M\Assets\XML\GameText\Modules\Horizons\"
    Copy-Item -Recurse "$S\Assets\art\Terrain" "$M\Assets\art\"

## Test

1. Start the game, check the load log for errors about `Horizons_ZZ_*` files.
2. Fresh game (the mod's natural-wonder script places every `FEATURE_PLATY_*` feature, so the three may appear on
   their own), or WorldBuilder: place each feature on a flat plot of an allowed terrain (no resource on the plot).
   For the storm spot also try a Jupiter plot on the Sol map.
3. Screenshots, please: each landmark at the default zoom, zoomed in, and from straight above if possible; one with
   Everest or Uluru on screen for scale; one with a unit standing on / next to the pillars and the storm spot; the
   pillars next to a river or coast; the WorldBuilder / Civilopedia entry (button). Note anything purple, white,
   black-boxed, invisible, floating or sunk.
4. Use a throw-away game: saves made with the spike installed contain the test features.

## Remove (game closed)

    cd "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
    python tools\test_stage.py remove

This deletes exactly the 13 files the install wrote and then the folders they leave empty (`Assets\art\Terrain\Horizons\<name>`,
`Assets\art\Terrain\Horizons`, `Assets\art\Terrain` - that folder did not exist before the spike, checked 2026-11-13).

Equivalent by hand (PowerShell; `Assets\art\Terrain` did not exist before the spike, so the whole folder goes):

    $M = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
    Remove-Item "$M\Assets\Modules\Horizons\Horizons_ZZ_CIV4FeatureInfos.xml", "$M\Assets\Modules\Horizons\Horizons_ZZ_CIV4ArtDefines_Feature.xml"
    Remove-Item "$M\Assets\XML\GameText\Modules\Horizons\Horizons_ZZ_CIV4GameText.xml"
    Remove-Item -Recurse "$M\Assets\art\Terrain"

Check that nothing is left:

    Get-ChildItem -Recurse "$M\Assets" -Filter "Horizons_ZZ_*"; Test-Path "$M\Assets\art\Terrain"     # nothing, False

`python tools\integrate.py remove ZZ` also deletes the three XML files (not the art) if the spike ever reached a full
install; `integrate.py uninstall` now also removes `Assets\art\Terrain\Horizons`.

## Notes

* The features copy the shape of the live `FEATURE_PLATY_ULURU` entry (same tags, same order). The art defines
  validate against `Assets\XML\Schema\Caveman2Cosmos.xsd` (checked with lxml, as the game does); the loader picks up
  `modules\*_CIV4FeatureInfos.xml` and `modules\*_CIV4ArtDefines_Feature.xml` (`CvXMLLoadUtilitySet.cpp` line 1817),
  as it does for `Pepper2000\P2K_CIV4FeatureInfos.xml`. `tools\hz_validate.py` does not know these two file kinds and
  warns about them; that warning is wrong here.
* Models are in world units (one plot = 180), so `fScale` is 1.0. Every model was re-read from disk and verified
  (`python art3d\nifkit.py verify <file.nif>`), as were the copies in this folder.
