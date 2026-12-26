# Round 7 "Tapestry" - brief for the author of batch TR (new map resources and the buildings that use them)

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`.

Read, in this order: `HZ\content\r7\AGENT_RULES_R7.md` (hard rules); `HZ\content\ROUND7_GUIDE.md` (the round, tone,
naming, art requests); ALL of `HZ\content\r7\ENGINE_FACTS_R7_BONUS.md` (the recipe for a map resource, placement, the
class-crowding trap, glyphs, models, improvement merge entries, how buildings use a resource, old games, every
trap) and its probe folder `HZ\content\r7\bonus_probe\` (`sim_bonus.py` = an offline port of the DLL's placement:
use it); `HZ\content\AUTHOR_GUIDE.md` and `HZ\content\ROUND3_GUIDE.md` (building rules, tag table, the generator
pattern, text file skeleton); `HZ\content\BONUS_NOTES.md` and round 1's batch RS (`HZ\staging\RS`: how this pack
wrote bonuses, their texts and art requests).

## What to make

**17 new map resources** (17 = the free glyph cells 233-249 of the game font; each resource gets its own cell) that
the map generator places on Earth on every new map, each with a 3D model on the map, an icon, a glyph, and one or
two buildings that use it. Decisions already taken by the coordinator - follow them:

1. Class and order exactly as the engine report recommends: land resources `BONUSCLASS_MISC` + `iPlacementOrder`
   9, sea resources `BONUSCLASS_SEAFOOD` + 9, `bNormalize` 0, Earth map category only, terrain and feature rules
   instead of latitude on land. Tune `iTilesPer` / ranges with `sim_bonus.py` so that a Standard Sol map gets about
   3-4 copies of each and NO live resource loses a copy; report the simulated counts for Duel, Standard and Huge.
2. NO subject that the mod already has in any form. The report's trap T10 lists what exists as buildings or goods
   (saffron, pepper, cinnamon, cochineal, emerald, cinnabar, sorghum, millet, taro, cassava, soybean, quinoa,
   orange, chili, cod, tuna, salmon, goat, reindeer, yak, sponges, lazulite ...). Starting list - check every one
   against `HZ\content\r7\names_existing_r7.tsv` (all names of the game today) AND by grep in `<mod>\Assets\XML` and
   `<mod>\Assets\Modules`, and replace any that collides with something equally real and distinct:
   plants: Ginseng, Sandalwood, Cinchona (the fever-bark tree), Gum Arabic (acacia), Kola Nuts, Maple (sugar
   maple), Camphor (camphor laurel), Cork Oak;
   minerals: Lapis Lazuli, Opals, Saltpeter, Guano, Malachite, Alabaster;
   sea: Oysters, Red Coral, Sturgeon.
   No animals (the report explains why). Spares if needed: Mastic, Yerba Mate, Betel (areca), Jet, Mica, Abalone,
   Sea Cucumbers (trepang), Herring.
3. Each resource is revealed and traded by technologies that fit its history; use the round's NEW technologies
   where they are the true ones (final list: `HZ\content\r7\TECH_PLAN_R7.tsv`, with `cost_col` for costs): e.g.
   lapis lazuli traded with Caravan Trade (`TECH_HZ_CARAVAN_TRADE`), cinchona revealed with Physic Gardens, guano
   with Mineral Fertilizers, maple traded with Sugar Refining, camphor with Distillation, malachite with Glazing,
   saltpeter revealed by Alchemy (live). Remember: a resource does nothing before its `TechCityTrade`.
4. Improvement hookup by module merge entries into the live improvement chains, exactly as the report's section
   4.2 / 4.3 says: EVERY stage of each chain you use, and where a live improvement has `PropertyManipulators`
   restate that block VERBATIM (trap T5 - a merge entry without it silently removes the improvement's pollution).
   This mechanism is proven only in the source; a bench owner will test it in the real game with your files.
   Therefore design the buildings so that they work even without it: `RawVicinityBonus` /
   `PrereqRawVicinityBonuses` (the resource merely inside the city's radius).
5. Buildings: one or two per resource, about 24 in all, ordinary buildings (cost by the mod's table,
   `HZ\survey\house_cost_rule.txt`, at the technology's cost column - for a `TECH_HZ_*` technology its `cost_col`
   in the plan, for a live technology its row in `HZ\content\r7\cost_columns.tsv`), each the real working place of
   that resource (the ultramarine grinder, the nitrary, the quinine works that lowers disease, the guano depot
   that feeds farms, the cork workshop, the sugar bush, the camphor still, the coral carver, the oyster beds, the
   caviar house ...), with one clear effect; at most two World Wonders if a resource has a truly famous site that
   the mod lacks (the lapis mines of Sar-i Sang; the Chincha Islands guano works) - check the names. A provider
   building (`ExtraFreeBonuses`) is allowed only where the report shows the live pattern and you say why.
6. Health / happiness on the bonus itself is empire-wide (+1 in every city with access): give it to at most half
   of the resources; the others earn their keep through buildings and plot yield.

## Files (write only under `HZ\staging\TR\`)

```
Modules\Horizons\Horizons_TR_CIV4BonusInfos.xml
Modules\Horizons\Horizons_TR_CIV4ArtDefines_Bonus.xml      (schema-validated by the game: exactly the tags and order of the recipe;
                                                            NIF path Art/Terrain/Horizons/hz_bn_<name>/hz_bn_<name>.nif, Button
                                                            Art/Interface/Buttons/Horizons/hz_bonus_<name>.dds, FontButtonIndex 233..249)
Modules\Horizons\Horizons_TR_CIV4ImprovementInfos.xml      (merge entries)
Modules\Horizons\Horizons_TR_CIV4BuildingInfos.xml
XML\GameText\Modules\Horizons\Horizons_TR_CIV4GameText.xml
_work\gen_tr.py   _work\verify_tr.py   _work\sim\ (your simulator inputs and result tables)
art_TR.tsv        notes_TR.md          glyphs_TR.tsv (resource Type, font index, what the 2-colour glyph shows)
```

`art_TR.tsv` (header `id kind subject brief`): per resource an `icon` row `hz_bonus_<name>` (the resource
medallion), a `model` row `hz_bn_<name>` (for the 3D modeller: what stands on the plot - a compact clump 70-120
units across and 15-60 high, never a plot-sized plate; the plants, rocks or buoys that make it recognisable from
above; its colours; what the ground under it is) and a `glyph` row `hz_glyph_<name>` (a 2-3 colour symbol that
reads at 16 pixels); per building an `icon` row `hz_<name>`; wonders also `splash`.

Naming: `BONUS_HZ_<NAME>`, `TXT_KEY_BONUS_HZ_<NAME>` + `_PEDIA`, `ART_DEF_BONUS_HZ_<NAME>`; buildings as in the
guide. Texts: bonus `_PEDIA` 80-140 words of true natural and trade history; buildings as AUTHOR_GUIDE.

The general validator (`python HZ\tools\hz_validate.py HZ\staging\TR`) is learning map resources, bonus art
defines and improvement merge entries today; run it, but do not rely on it yet. Your `verify_tr.py` must check
everything the report says can go wrong: every tag from the recipe's set and in the live shape; class, order,
`bNormalize`, map category; an art define for every bonus (a missing one crashes the game at start) and exact XSD
shape of that file (validate it against `<mod>\Assets\XML\Schema\Caveman2Cosmos.xsd` if you can - see how
`hz_validate.py` validates the feature art defines); glyph indices unique inside 233-249; sea resources list ALL
terrain variants (trap T8); improvement merge entries: every chain stage present, `PropertyManipulators` restated
byte-identically where the live entry has them, no other tag in the entry; every Type and text key resolves;
building rules; ASCII.

A first attempt at this batch was interrupted about ten minutes after it began: if `HZ\staging\TR` already holds
files, look at them, keep what is sound and continue from there.

Do not start the game; change nothing outside `staging\TR`. Final message: files, `verify_tr.py`'s last lines, the
simulated copy counts, a table of resources (name, terrain, reveal / trade technology, plot yield, health or
happiness, improvement chain, buildings with one-line effects), collisions you found and what you replaced, what
you are unsure of. Keep it compact.

Helpers: if you start a helper agent (for fact checks or anything else), tell it to WRITE its full report to a
file under `HZ\staging\<B>\_work\` and to answer with the file's path and a five-line summary only; then read the
file. Reports returned only as a message can get lost on the way back to you.
