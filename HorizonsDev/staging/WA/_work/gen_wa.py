# -*- coding: utf-8 -*-
"""Round 8 "Crescendo", batch WA: sixteen wild animals the mod lacks.

ONE table (ANIMALS, with the texts in TEXTS) holds every name, number and text; every XML file of the batch is
written from it.  Each animal is built ON THE MODEL OF A LIVE DONOR: the donor's wild unit, subdued unit (and, for
sea animals, its "Tales of" unit) and unit art define are copied from a frozen snapshot of the live XML
(_work/donors_wa.snapshot, an XML file made once from Assets with --refresh) and only the fields the table names are changed.  So
everything the table does not mention (unit AIs, group spawns, impassable terrain, the animal-combat action block,
mesh groups, sounds) is exactly what the live relative has.

    python gen_wa.py            write the batch from the table (snapshot must exist)
    python gen_wa.py --refresh  re-read the donors from the live game first (read-only), then write

Writes (all under HZ/staging/WA):
  Modules/Horizons/Horizons_WA_CIV4UnitInfos.xml          wild + subdued (+ tales) units
  Modules/Horizons/Horizons_WA_CIV4SpawnInfos.xml         spawn rules
  Modules/Horizons/Horizons_WA_CIV4BuildingInfos.xml      folklore buildings (+ remains of the extinct ones)
  Modules/Horizons/HeritageInfos.xml                      the animals' tales (heritage) AND the merge entries by which
                                                          our tales unlock the live taxon heritages. The name must be
                                                          exactly HeritageInfos.xml: with ModularLoading = 0 (the
                                                          mod's ini) module files come from MLFEnumerateFiles, which
                                                          cuts a file name at its last "_civ4" and compares the rest
                                                          with "heritageinfos.xml" - a name without _civ4 must match
                                                          whole (review r8-rev-world, 2026-11-15; R8-H1)
  Modules/Horizons/Horizons_WA_CIV4ArtDefines_Unit.xml    unit art defines (the donor's model; new button)
  XML/GameText/Modules/Horizons/Horizons_WA_CIV4GameText.xml
  art_WA.tsv
"""
import copy
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BATCH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BATCH))
sys.path.insert(0, os.path.join(HZ, "content", "r7", "bonus_probe"))
SNAP = os.path.join(HERE, "donors_wa.snapshot")
MOD_DIR = os.path.join(BATCH, "Modules", "Horizons")
TXT_DIR = os.path.join(BATCH, "XML", "GameText", "Modules", "Horizons")

# the re-skinned models (r8-gfx-animals, 2026-11-15; scenes art3d/scenes/hz_r8_wa_<key>.py, staged by
# hz_r8_wa_stage.py): art define Type -> the model paths that replace the donor's.  A re-skin is a copy of the donor's
# model (and shader model) whose texture name points at its own repainted texture in the same folder,
# staging/WA/Assets/art/Units/Horizons/Animals/<key lower>/.  The KFM (animation set) is NOT in the table: every re-skin
# keeps animating with its donor's KFM, as the live ART_DEF_UNIT_JAGUAR (Animals/Jaguar/Panther.nif with
# Units/Panther/Panther.kfm) and 3,517 of the 5,041 live unit art defines (a NIF of another name in another folder
# than their KFM) do.  An art define not in the table shows its donor's model and coat (with its own button).
RESKIN_DIR = "Art/Units/Horizons/Animals"
RESKIN = {
    "ART_DEF_UNIT_HZ_PUMA": {"NIF": RESKIN_DIR + "/puma/hz_puma.nif", "SHADERNIF": RESKIN_DIR + "/puma/hz_puma_fx.nif"},
    "ART_DEF_UNIT_HZ_LEOPARD": {"NIF": RESKIN_DIR + "/leopard/hz_leopard.nif",
                                "SHADERNIF": RESKIN_DIR + "/leopard/hz_leopard_fx.nif"},
    "ART_DEF_UNIT_HZ_COYOTE": {"NIF": RESKIN_DIR + "/coyote/hz_coyote.nif",
                               "SHADERNIF": RESKIN_DIR + "/coyote/hz_coyote_fx.nif"},
    # donors without a shader model of their own name the same model twice
    "ART_DEF_UNIT_HZ_ANDEAN_CONDOR": {"NIF": RESKIN_DIR + "/andean_condor/hz_andean_condor.nif",
                                      "SHADERNIF": RESKIN_DIR + "/andean_condor/hz_andean_condor.nif"},
    "ART_DEF_UNIT_HZ_DODO": {"NIF": RESKIN_DIR + "/dodo/hz_dodo.nif", "SHADERNIF": RESKIN_DIR + "/dodo/hz_dodo.nif"},
    "ART_DEF_UNIT_HZ_WHITE_STORK": {"NIF": RESKIN_DIR + "/white_stork/hz_white_stork.nif",
                                    "SHADERNIF": RESKIN_DIR + "/white_stork/hz_white_stork.nif"},
    "ART_DEF_UNIT_HZ_RESPLENDENT_QUETZAL": {"NIF": RESKIN_DIR + "/resplendent_quetzal/hz_resplendent_quetzal.nif",
                                            "SHADERNIF": RESKIN_DIR + "/resplendent_quetzal/hz_resplendent_quetzal.nif"},
    "ART_DEF_UNIT_HZ_WILD_YAK": {"NIF": RESKIN_DIR + "/wild_yak/hz_wild_yak.nif",
                                 "SHADERNIF": RESKIN_DIR + "/wild_yak/hz_wild_yak.nif"},
    "ART_DEF_UNIT_HZ_IRISH_ELK": {"NIF": RESKIN_DIR + "/irish_elk/hz_irish_elk.nif",
                                  "SHADERNIF": RESKIN_DIR + "/irish_elk/hz_irish_elk.nif"},
    "ART_DEF_UNIT_HZ_WOOLLY_RHINOCEROS": {"NIF": RESKIN_DIR + "/woolly_rhinoceros/hz_woolly_rhinoceros.nif",
                                          "SHADERNIF": RESKIN_DIR + "/woolly_rhinoceros/hz_woolly_rhinoceros.nif"},
    "ART_DEF_UNIT_HZ_DIPROTODON": {"NIF": RESKIN_DIR + "/diprotodon/hz_diprotodon.nif",
                                   "SHADERNIF": RESKIN_DIR + "/diprotodon/hz_diprotodon.nif"},
    "ART_DEF_UNIT_HZ_ELEPHANT_SEAL": {"NIF": RESKIN_DIR + "/elephant_seal/hz_elephant_seal.nif",
                                      "SHADERNIF": RESKIN_DIR + "/elephant_seal/hz_elephant_seal.nif"},
    "ART_DEF_UNIT_HZ_SPERM_WHALE": {"NIF": RESKIN_DIR + "/sperm_whale/hz_sperm_whale.nif",
                                    "SHADERNIF": RESKIN_DIR + "/sperm_whale/hz_sperm_whale_fx.nif"},
    "ART_DEF_UNIT_HZ_COMMON_OCTOPUS": {"NIF": RESKIN_DIR + "/common_octopus/hz_common_octopus.nif",
                                       "SHADERNIF": RESKIN_DIR + "/common_octopus/hz_common_octopus.nif"},
    "ART_DEF_UNIT_HZ_GREEN_ANACONDA": {"NIF": RESKIN_DIR + "/green_anaconda/hz_green_anaconda.nif",
                                       "SHADERNIF": RESKIN_DIR + "/green_anaconda/hz_green_anaconda.nif"},
    "ART_DEF_UNIT_HZ_PANGOLIN": {"NIF": RESKIN_DIR + "/pangolin/hz_pangolin.nif",
                                 "SHADERNIF": RESKIN_DIR + "/pangolin/hz_pangolin.nif"},
    # the "Tales of" cards: the donor card art defines name a model only (no KFM, no shader model)
    "ART_DEF_UNIT_HZ_TALESOF_SPERM_WHALE": {"NIF": RESKIN_DIR + "/talesof_sperm_whale/hz_talesof_sperm_whale.nif"},
    "ART_DEF_UNIT_HZ_TALESOF_COMMON_OCTOPUS": {
        "NIF": RESKIN_DIR + "/talesof_common_octopus/hz_talesof_common_octopus.nif"},
}
RESKIN_READY = set(t[len("ART_DEF_UNIT_HZ_"):] for t in RESKIN if not t.startswith("ART_DEF_UNIT_HZ_TALESOF_"))

SEDENTARY = "TECH_SEDENTARY_LIFESTYLE"   # live subdue rule: the subdued animal walks to a city once a team has it

# ---------------------------------------------------------------------------------------------------------------------
# THE TABLE
#   key        -> UNIT_HZ_<key>, UNIT_SUBDUED_HZ_<key> (*), (sea) UNIT_HZ_TALESOF_<key>, BUILDING_HZ_FOLKLORE_<key>,
#                 (extinct) BUILDING_HZ_REMAINS_<key>, (heritage) HERITAGE_HZ_FOLKLORE_<key>, SPAWN_HZ_<key>[_n],
#                 ART_DEF_UNIT_HZ_<key> (+ _TALESOF_), art id hz_<key lower>
#              (*) naming exception agreed with the coordinator (2026-11-15): the live Python finds subdued
#              animals by name - CvEventManager.py 331-335 (the Biodome wonder hands out a random Type containing
#              "UNIT_SUBDUED") and 1940 (storyteller figure for Types starting "UNIT_SUBDUED_") - so ours start so too
#   donor      live wild unit whose entries are copied (subdued = UNIT_SUBDUED_<donor without ANIMAL_>)
#   wild       changes to the wild unit: combat / moves / subs_add / subs_drop / scale (art fScale)
#              terrain_imp / feature_imp: full replacement lists (None = keep the donor's)
#   kill       subdue chance, hunting yields (food, production); bonus = the resource a kill may leave behind
#              (OUTCOME_BONUS_SPAWNED, 2 percent like the live seal / walrus / whale), None removes the donor's
#   sub_drop / sub_add      the subdued unit's <Buildings>: donor list minus / plus
#   her_drop / her_add      the subdued unit's <Heritage>: donor list minus / plus (own tale added when heritage=True)
#   heritage   own HERITAGE_HZ_FOLKLORE_<key> (True where the donor carries a tale of its own)
#   taxa       live taxon heritages that our tale also unlocks (zDepend merge, PrereqOrHeritage union)
#   remains    extinct animal: BUILDING_HZ_REMAINS_<key> (model: BUILDING_REMAINS_MOA)
#   combat_act keep the donor's MISSION_ANIMAL_COMBAT block (arena fights)
#   spawns     list of rules; lat / lon in true degrees (CvGame.cpp 6001-6013 compares plot degrees)
# ---------------------------------------------------------------------------------------------------------------------
# Round 13 Act 0 (DECISIONS_R13 13; r13 tools, 2026-12-05): the core spawn and bonus rules the player's game uses are
# the "Rescaled Latitude Limits" (pole = 14, not 90: core CIV4SpawnInfos.xml maxima reach 13, CIV4BonusInfos.xml 10;
# PrivateMaps/C2C_Sol.py RESCALED_POLE = 14 and poleLatitude() put the Sol map's pole there).  The latitude windows of
# the animals in LAT_RESCALED are written on that scale (degree x 14 / 90, rounded half away from zero); the table
# keeps the true degrees.  Longitudes are not rescaled.
SOL_POLE = 14
LAT_RESCALED = ("IRISH_ELK", "WOOLLY_RHINOCEROS", "DIPROTODON",      # decision 13
                "LEOPARD", "PUMA", "COYOTE", "WILD_YAK", "ELEPHANT_SEAL", "SPERM_WHALE", "COMMON_OCTOPUS",
                "ANDEAN_CONDOR", "GREEN_ANACONDA", "RESPLENDENT_QUETZAL", "DODO", "WHITE_STORK", "PANGOLIN")
# (the other 13 added 2026-12-05 on the coordinator's word: every WA rule on the core scale)


def rescale_lat(deg):
    v = abs(deg) * SOL_POLE / 90.0
    return int(v + 0.5) * (-1 if deg < 0 else 1)
STD = ["GOVERNORS_PETS", "GOVERNORS_MENAGERIE", "MILITARY_STANDARD_ANIMAL_MASCOT", "ZOO", "TAXIDERMIST"]

ANIMALS = [
    dict(key="LEOPARD", name="Leopard", donor="ANIMAL_JAGUAR", kind="land",
         wild=dict(combat=3, subs_add=["UNITCOMBAT_ANIMAL_COMBAT_TREECLIMBING", "UNITCOMBAT_ANIMAL_COMBAT_HIDING"],
                   terrain_imp=["TERRAIN_DUNES", "TERRAIN_ICE", "TERRAIN_PERMAFROST", "TERRAIN_SALT_FLATS",
                                "TERRAIN_TAIGA", "TERRAIN_TUNDRA"]),
         kill=dict(subdue=5, yields=(1, 1)),
         sub_drop=[], sub_add=["MILITARY_STANDARD_BIG_CATS"],
         her_drop=["HERITAGE_FOLKLORE_JAGUAR"], her_add=[], heritage=True, taxa=["HERITAGE_TAXON_PANTHERINAE"],
         remains=False, combat_act=True,
         spawns=[dict(player="PREDATOR_PLAYER", turns=600, density=(10, 70, 1), hills=True,
                      features=["FEATURE_FOREST", "FEATURE_JUNGLE", "FEATURE_SAVANNA"],
                      terrains=["TERRAIN_SCRUB", "TERRAIN_ROCKY"], lat=(-35, 45), lon=(-20, 150))]),
    dict(key="PUMA", name="Puma", donor="PANTHER", kind="land",
         wild=dict(combat=3, subs_drop=["UNITCOMBAT_ANIMAL_COMBAT_ROARING"]),
         kill=dict(subdue=5, yields=(1, 1)),
         sub_drop=[], sub_add=["MILITARY_STANDARD_BIG_CATS"],
         her_drop=["HERITAGE_FOLKLORE_JAGUAR_BLACK", "HERITAGE_TAXON_PANTHERINAE"],
         her_add=["HERITAGE_TAXON_FELINAE"], heritage=True, taxa=["HERITAGE_TAXON_FELINAE"],
         remains=False, combat_act=True,
         spawns=[dict(player="PREDATOR_PLAYER", turns=600, density=(10, 70, 1), hills=True,
                      features=["FEATURE_FOREST"], terrains=["TERRAIN_ROCKY", "TERRAIN_SCRUB"],
                      lat=(-55, 60), lon=(None, -60))]),
    dict(key="COYOTE", name="Coyote", donor="WOLF", kind="land",
         wild=dict(combat=1, scale=0.85, subs_drop=["UNITCOMBAT_QUALITY_EXCEPTIONAL"],
                   subs_add=["UNITCOMBAT_QUALITY_STANDARD", "UNITCOMBAT_ANIMAL_COMBAT_FLEEING"],
                   terrain_imp=["TERRAIN_DUNES", "TERRAIN_ICE", "TERRAIN_SALT_FLATS"], feature_imp=[
                       "FEATURE_JUNGLE", "FEATURE_MANGROVE"]),
         kill=dict(subdue=10, yields=(1, 1)),
         sub_drop=["DOG_BREEDER", "GUARD_DOG_TRAINER", "HERDING_DOG_TRAINER", "HUNTING_DOG_TRAINER",
                   "POLICE_DOG_TRAINER", "SLED_DOG_TRAINER", "WAR_DOG_TRAINER"], sub_add=[],
         her_drop=["HERITAGE_FOLKLORE_WOLF"], her_add=[], heritage=True, taxa=["HERITAGE_TAXON_CANIDAE"],
         remains=False, combat_act=True,
         spawns=[dict(player="PREDATOR_PLAYER", turns=400, density=(10, 40, 2), hills=True,
                      features=["FEATURE_SAVANNA"],
                      terrains=["TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_SCRUB", "TERRAIN_DESERT"],
                      lat=(8, 70), lon=(None, -60))]),
    dict(key="WILD_YAK", name="Wild Yak", donor="MUSKOX", kind="land",
         wild=dict(combat=3, scale=1.1, subs_drop=["UNITCOMBAT_MAMMAL_GOAT"], subs_add=["UNITCOMBAT_MAMMAL_BOVINE"]),
         kill=dict(subdue=10, yields=(4, 2)),
         sub_drop=["CAMP_MUSKOX", "HERD_MUSKOX"], sub_add=["FARM_ANIMAL_YAK", "MILITARY_STANDARD_BISON"],
         her_drop=[], her_add=[], heritage=False, taxa=[], remains=False, combat_act=True,
         spawns=[dict(player="PREY_PLAYER", turns=300, density=(10, 20, 3), hills=True,
                      terrains=["TERRAIN_TUNDRA", "TERRAIN_ROCKY", "TERRAIN_PERMAFROST"],
                      lat=(27, 45), lon=(60, None))]),
    dict(key="IRISH_ELK", name="Irish Elk", donor="MOOSE", kind="land",
         wild=dict(combat=4, scale=1.1, subs_drop=["UNITCOMBAT_GROUP_SOLO"], subs_add=["UNITCOMBAT_GROUP_PARTY"],
                   # round 13 patch 13.1 (DECISIONS_R13 38 f): TERRAIN_ICE no longer impassable - an Ice Age
                   # animal of the C2C_Sol Ice Age world (ice = a fifth of the land) may cross the ice
                   terrain_imp=["TERRAIN_DESERT", "TERRAIN_DUNES", "TERRAIN_BADLAND",
                                "TERRAIN_JAGGED", "TERRAIN_SALT_FLATS"],
                   feature_imp=["FEATURE_JUNGLE", "FEATURE_FOREST_ANCIENT", "FEATURE_SWAMP"]),
         kill=dict(subdue=10, yields=(4, 2)),
         sub_drop=["CAMP_MOOSE", "CAMP_DEER", "FARM_ANIMAL_REINDEER", "HERD_DEER"],
         sub_add=["CAMP_MEGALOCEROS", "MILITARY_STANDARD_DEER"],
         her_drop=[], her_add=[], heritage=False, taxa=[], remains=True, combat_act=True,
         spawns=[dict(player="PREY_PLAYER", turns=300, density=(10, 20, 3), obsolete="TECH_AGRICULTURE",
                      features=["FEATURE_FOREST"], terrains=["TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_TUNDRA"],
                      lat=(40, 65), lon=(-15, 140))]),
    dict(key="WOOLLY_RHINOCEROS", name="Woolly Rhinoceros", donor="WHITE_RHINO", kind="land",
         wild=dict(combat=5, subs_add=["UNITCOMBAT_ANIMAL_COMBAT_TOUGH_HIDE"],
                   # round 13 patch 13.1 (DECISIONS_R13 38 f): TERRAIN_ICE no longer impassable (as the Irish Elk)
                   terrain_imp=["TERRAIN_DESERT", "TERRAIN_DUNES", "TERRAIN_MARSH", "TERRAIN_BADLAND",
                                "TERRAIN_JAGGED", "TERRAIN_SALT_FLATS"],
                   feature_imp=["FEATURE_FOREST_ANCIENT", "FEATURE_JUNGLE", "FEATURE_MANGROVE", "FEATURE_SWAMP"]),
         kill=dict(subdue=10, yields=(4, 3)),
         sub_drop=["CAMP_RHINO"], sub_add=["CAMP_WOOLLY_RHINO", "MILITARY_STANDARD_RHINOCEROS"],
         her_drop=[], her_add=[], heritage=False, taxa=[], remains=True, combat_act=False,
         spawns=[dict(player="PREY_PLAYER", turns=300, density=(10, 20, 2), obsolete=SEDENTARY,
                      terrains=["TERRAIN_TUNDRA", "TERRAIN_PERMAFROST", "TERRAIN_GRASSLAND", "TERRAIN_PLAINS"],
                      lat=(40, 75), lon=(-15, 180))]),
    dict(key="DIPROTODON", name="Diprotodon", donor="WOMBAT", kind="land",
         wild=dict(combat=4, scale=2.2, subs_drop=["UNITCOMBAT_SIZE_SMALL", "UNITCOMBAT_ANIMAL_COMBAT_BURROWING",
                                                   "UNITCOMBAT_QUALITY_MEDIOCRE"],
                   subs_add=["UNITCOMBAT_SIZE_LARGE", "UNITCOMBAT_QUALITY_STANDARD",
                             "UNITCOMBAT_ANIMAL_COMBAT_STOMP"]),
         kill=dict(subdue=10, yields=(4, 2)),
         sub_drop=["FOLKLORE_E_EARTH"],
         sub_add=["CAMP_DIPROTODON", "MASTER_HUNTER", "ENCLOSURE_EXOTIC_HERBIVORE"],
         her_drop=["HERITAGE_FOLKLORE_WOMBAT"], her_add=["HERITAGE_FOLKLORE_PALEOLITHIC_MARSUPIAL"], heritage=True,
         taxa=["HERITAGE_TAXON_MARSUPIALIA"], remains=True, combat_act=False,
         spawns=[dict(player="PREY_PLAYER", turns=400, density=(10, 30, 2), obsolete="TECH_CHIEFDOM",
                      features=["FEATURE_SAVANNA", "FEATURE_FOREST"],
                      terrains=["TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_SCRUB"],
                      lat=(-40, -10), lon=(60, None))]),
    dict(key="ELEPHANT_SEAL", name="Elephant Seal", donor="SEALION_LAND", kind="land",
         wild=dict(combat=3, scale=1.4, subs_drop=["UNITCOMBAT_SIZE_MEDIUM"], subs_add=["UNITCOMBAT_SIZE_LARGE"]),
         kill=dict(subdue=8, yields=(3, 1), bonus="BONUS_SEA_LION_AND_SEAL"),
         sub_drop=["CAMP_SEAL", "CARNIVAL_TRAINED_SEAL"], sub_add=["CAMP_ELEPHANT_SEAL"],
         her_drop=[], her_add=[], heritage=False, taxa=[], remains=False, combat_act=False,
         spawns=[dict(player="BEAST_PLAYER", turns=200, density=(10, 20, 3), bonuses=["BONUS_SEA_LION_AND_SEAL"],
                      lat=(25, 70), lat_abs=True)]),
    dict(key="SPERM_WHALE", name="Sperm Whale", donor="HUMPBACK_WHALE", kind="sea",
         wild=dict(combat=6, subs_add=["UNITCOMBAT_ANIMAL_COMBAT_SHARP_TOOTHED"]),
         kill=dict(subdue=10, tales=8, yields=(8, 4), bonus="BONUS_WHALE"),
         sub_drop=[], sub_add=[], tales_drop=[], tales_add=[],
         her_drop=[], her_add=[], heritage=False, taxa=[], remains=False, combat_act=False,
         spawns=[dict(player="BEAST_PLAYER", turns=300, density=(10, 40, 1), bonuses=["BONUS_WHALE"],
                      prereq="TECH_FISHING", lat=(0, 70), lat_abs=True)]),
    dict(key="COMMON_OCTOPUS", name="Common Octopus", donor="GIANT_SQUID", kind="sea",
         wild=dict(combat=1, scale=0.6, subs_drop=["UNITCOMBAT_RECKLESS_ANIMAL", "UNITCOMBAT_SIZE_LARGE",
                                                   "UNITCOMBAT_QUALITY_EXCEPTIONAL"],
                   subs_add=["UNITCOMBAT_SIZE_SMALL", "UNITCOMBAT_QUALITY_STANDARD",
                             "UNITCOMBAT_ANIMAL_COMBAT_CAMOFLAGED", "UNITCOMBAT_ANIMAL_COMBAT_HIDING"],
                   terrain_imp=["TERRAIN_SEA_DEEP", "TERRAIN_SEA_DEEP_POLAR", "TERRAIN_SEA_DEEP_TROPICAL",
                                "TERRAIN_OCEAN", "TERRAIN_OCEAN_POLAR", "TERRAIN_OCEAN_TROPICAL", "TERRAIN_TRENCH",
                                "TERRAIN_TRENCH_POLAR", "TERRAIN_TRENCH_TROPICAL"]),
         kill=dict(subdue=10, tales=10, yields=(2, 0)),
         sub_drop=[], sub_add=[], tales_drop=[], tales_add=[],
         her_drop=[], her_add=[], heritage=False, taxa=[], remains=False, combat_act=False,
         spawns=[dict(player="PREY_PLAYER", turns=300, density=(10, 30, 2),
                      bonuses=["BONUS_CRAB", "BONUS_CLAM", "BONUS_LOBSTER", "BONUS_SHELLFISH"],
                      prereq="TECH_FISHING", lat=(0, 50), lat_abs=True)]),
    dict(key="ANDEAN_CONDOR", name="Andean Condor", donor="VULTURE", kind="land",
         wild=dict(combat=2, scale=1.3, subs_drop=["UNITCOMBAT_SIZE_SMALL"], subs_add=["UNITCOMBAT_SIZE_MEDIUM"]),
         kill=dict(subdue=10, yields=(1, 1)),
         sub_drop=[], sub_add=["FEATHER_WORKER"],
         her_drop=[], her_add=[], heritage=False, taxa=[], remains=False, combat_act=False,
         spawns=[dict(player="PREY_PLAYER", turns=400, density=(10, 30, 2), hills=True,
                      terrains=["TERRAIN_ROCKY", "TERRAIN_SCRUB", "TERRAIN_BARREN", "TERRAIN_TUNDRA"],
                      lat=(-55, 12), lon=(None, -60))]),
    dict(key="GREEN_ANACONDA", name="Green Anaconda", donor="BALLPYTHON", kind="land",
         wild=dict(combat=3, scale=1.8, subs_drop=["UNITCOMBAT_QUALITY_PATHETIC", "UNITCOMBAT_SIZE_SMALL",
                                                   "UNITCOMBAT_ANIMAL_COMBAT_TREECLIMBING"],
                   subs_add=["UNITCOMBAT_QUALITY_SUPERIOR", "UNITCOMBAT_SIZE_LARGE",
                             "UNITCOMBAT_ANIMAL_COMBAT_SUBMERGE"]),
         kill=dict(subdue=10, yields=(2, 1)),
         sub_drop=[], sub_add=["SNAKE_PIT"],
         her_drop=["HERITAGE_FOLKLORE_PYTHON_BALL"], her_add=[], heritage=True, taxa=["HERITAGE_TAXON_SERPENTES"],
         remains=False, combat_act=False,
         spawns=[dict(player="BEAST_PLAYER", turns=300, density=(10, 40, 1), fresh=True,
                      features=["FEATURE_SWAMP", "FEATURE_JUNGLE", "FEATURE_FLOOD_PLAINS"],
                      terrains=["TERRAIN_MARSH"], lat=(-25, 12), lon=(None, -60))]),
    dict(key="RESPLENDENT_QUETZAL", name="Resplendent Quetzal", donor="MACAW", kind="land",
         wild=dict(combat=1, subs_drop=["UNITCOMBAT_BIRD_PARROT"]),
         kill=dict(subdue=10, yields=(1, 0)),
         sub_drop=["PARROT_AVIARY"], sub_add=["CATCHER_QUETZAL"],
         her_drop=["HERITAGE_FOLKLORE_MACAW"], her_add=[], heritage=True, taxa=[], remains=False, combat_act=False,
         spawns=[dict(player="PREY_PLAYER", turns=300, density=(10, 30, 2), hills=True,
                      features=["FEATURE_JUNGLE", "FEATURE_FOREST"], lat=(5, 22), lon=(None, -60))]),
    dict(key="DODO", name="Dodo", donor="TURKEY", kind="land",
         wild=dict(combat=1, scale=1.1, subs_drop=["UNITCOMBAT_BIRD_GAMEBIRD", "UNITCOMBAT_MOTILITY_AERIAL",
                                                   "UNITCOMBAT_ANIMAL_COMBAT_FLEEING"],
                   subs_add=["UNITCOMBAT_BIRD_PIGEON", "UNITCOMBAT_MOTILITY_FOOT", "UNITCOMBAT_RECKLESS_ANIMAL"]),
         kill=dict(subdue=15, yields=(2, 0)),
         sub_drop=["FEATHER_WORKER", "HERD_POULTRY", "FARM_ANIMAL_TURKEY", "FLOCKS_OF_TURKEY"],
         sub_add=["FOLKLORE_T_FLIGHTLESS_BIRDS"],
         her_drop=[], her_add=[], heritage=False, taxa=[], remains=True, combat_act=False,
         spawns=[dict(player="PREY_PLAYER", turns=300, density=(10, 20, 3), obsolete="TECH_COLONIALISM",
                      features=["FEATURE_FOREST", "FEATURE_JUNGLE"], lat=(-30, -5), lon=(30, 90))]),
    dict(key="WHITE_STORK", name="White Stork", donor="FLAMINGO", kind="land",
         wild=dict(combat=1, subs_drop=["UNITCOMBAT_GROUP_COMPANY"], subs_add=["UNITCOMBAT_GROUP_PARTY"]),
         kill=dict(subdue=10, yields=(1, 0)),
         sub_drop=["ENCLOSURE_EXOTIC_HERBIVORE"], sub_add=[],
         her_drop=[], her_add=[], heritage=False, taxa=[], remains=False, combat_act=False,
         spawns=[dict(player="PREY_PLAYER", turns=300, density=(10, 30, 3),
                      features=["FEATURE_FLOOD_PLAINS", "FEATURE_SWAMP"],
                      terrains=["TERRAIN_MARSH", "TERRAIN_GRASSLAND"], lat=(-35, 60), lon=(-20, 90))]),
    dict(key="PANGOLIN", name="Pangolin", donor="ARMADILLO", kind="land",
         wild=dict(combat=1, scale=1.2, subs_drop=["UNITCOMBAT_ANIMAL_COMBAT_SUBMERGE"],
                   subs_add=["UNITCOMBAT_ANIMAL_COMBAT_TREECLIMBING", "UNITCOMBAT_ANIMAL_COMBAT_SHARP_CLAWED"]),
         kill=dict(subdue=10, yields=(1, 0)),
         sub_drop=[], sub_add=[],
         her_drop=[], her_add=[], heritage=False, taxa=[], remains=False, combat_act=False,
         spawns=[dict(player="PREY_PLAYER", turns=350, density=(10, 30, 2),
                      features=["FEATURE_FOREST", "FEATURE_JUNGLE", "FEATURE_SAVANNA"],
                      lat=(-30, 30), lon=(-20, 125))]),
]

# TEXTS (filled below the machinery: see TEXTS = {...})

# ---------------------------------------------------------------------------------------------------------------------
# machinery
# ---------------------------------------------------------------------------------------------------------------------
TEMPLATES = ["BUILDING_FOLKLORE_OKAPI", "BUILDING_REMAINS_MOA", "HERITAGE_FOLKLORE_JAGUAR"]
SHARED_FOLKLORE = re.compile(r"^BUILDING_FOLKLORE_(T_|E_|PALEOLITHIC_)")
BTN = "Art/Interface/Buttons/Horizons/%s.dds"


def lo(key):
    return key.lower()


def T(kind, key):
    return {"wild": "UNIT_HZ_%s", "sub": "UNIT_SUBDUED_HZ_%s", "tales": "UNIT_HZ_TALESOF_%s",
            "folk": "BUILDING_HZ_FOLKLORE_%s", "remains": "BUILDING_HZ_REMAINS_%s", "her": "HERITAGE_HZ_FOLKLORE_%s",
            "art": "ART_DEF_UNIT_HZ_%s", "tart": "ART_DEF_UNIT_HZ_TALESOF_%s"}[kind] % key


# ---- snapshot of the donors -----------------------------------------------------------------------------------------
def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root


def refresh():
    """read the donors from the live game (first definition = core file; module merge entries are not entries)"""
    from bonus_tables import files_for, parse
    want = {"UnitInfo": r"CIV4UnitInfos\.xml$", "BuildingInfo": r"CIV4BuildingInfos\.xml$",
            "HeritageInfo": r"HeritageInfos\.xml$", "UnitArtInfo": r"ArtDefines_Unit\.xml$"}
    live = {}
    for tag, rx in want.items():
        for p in files_for(rx):
            if os.path.basename(p).lower().startswith("zdepend"):
                continue
            r = parse(p)
            if r is None:
                continue
            for e in r.iter(tag):
                live.setdefault(e.findtext("Type", "").strip(), (p, e))
    need = set(TEMPLATES)
    for a in ANIMALS:
        need.add("UNIT_" + a["donor"])
        need |= set(a["taxa"])
    # follow the donor wild unit to its subdued / tales units and the art defines
    for t in list(need):
        if t.startswith("UNIT_") and t in live:
            for o in live[t][1].iter("Outcome"):
                u = o.findtext("UnitType")
                if u:
                    need.add(u.strip())
    for t in list(need):
        if t.startswith("UNIT_") and t in live:
            for m in live[t][1].iter("EarlyArtDefineTag"):
                need.add(m.text.strip())
    missing = sorted(t for t in need if t not in live)
    if missing:
        raise SystemExit("donor Types not in the live game: %s" % missing)
    root = ET.Element("WADonors")
    for t in sorted(need):
        d = ET.SubElement(root, "Donor", src=os.path.relpath(live[t][0], os.path.dirname(HZ)))
        d.append(copy.deepcopy(live[t][1]))
    with open(SNAP, "w", encoding="utf-8") as f:
        f.write("<?xml version='1.0' encoding='UTF-8'?>\n<!-- batch WA: frozen copies of the live donor entries "
                "(gen_wa.py with the refresh option rewrites this file from Assets) -->\n")
        f.write(ser(root, ""))
        f.write("\n")
    print("snapshot: %d donor entries -> %s" % (len(need), SNAP))


def load_snapshot():
    if not os.path.exists(SNAP):
        raise SystemExit("no snapshot %s: run gen_wa.py --refresh once" % SNAP)
    root = strip_ns(ET.parse(SNAP).getroot())
    return {d[0].findtext("Type").strip(): d[0] for d in root}


# ---- XML helpers ----------------------------------------------------------------------------------------------------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def ser(e, ind):
    kids = list(e)
    attrs = "".join(' %s="%s"' % kv for kv in e.attrib.items())
    if not kids:
        t = (e.text or "").strip()
        return "%s<%s%s>%s</%s>" % (ind, e.tag, attrs, esc(t), e.tag) if t else "%s<%s%s/>" % (ind, e.tag, attrs)
    out = ["%s<%s%s>" % (ind, e.tag, attrs)]
    out += [ser(c, ind + "\t") for c in kids]
    out.append("%s</%s>" % (ind, e.tag))
    return "\n".join(out)


def sub(parent, tag, text=None):
    c = ET.SubElement(parent, tag)
    if text is not None:
        c.text = str(text)
    return c


def set_text(e, tag, val):
    c = e.find(tag)
    if c is None:
        raise SystemExit("%s has no <%s>" % (e.findtext("Type"), tag))
    c.text = str(val)


def insert_after(e, new, after_tags):
    """insert element `new` after the first existing tag of after_tags (else at the end)"""
    kids = list(e)
    for at in after_tags:
        for i, c in enumerate(kids):
            if c.tag == at:
                e.insert(i + 1, new)
                return
    e.append(new)


def replace_list(e, tag, child, values, after_tags):
    old = e.find(tag)
    new = ET.Element(tag)
    for v in values:
        sub(new, child, v)
    if old is not None:
        i = list(e).index(old)
        e.remove(old)
        if values:
            e.insert(i, new)
    elif values:
        insert_after(e, new, after_tags)


def texts_of(e, tag, child):
    c = e.find(tag)
    return [(x.text or "").strip() for x in c.findall(child)] if c is not None else []


def art_of(e):
    m = e.find(".//EarlyArtDefineTag")
    return m.text.strip()


def outcome_unit(e, prefix):
    for o in e.iter("Outcome"):
        if o.findtext("OutcomeType", "").startswith(prefix) and o.findtext("UnitType"):
            return o.findtext("UnitType").strip()
    return None


# ---- builders -------------------------------------------------------------------------------------------------------
def build_wild(a, S):
    d = S["UNIT_" + a["donor"]]
    e = copy.deepcopy(d)
    k, w, kill = a["key"], a["wild"], a["kill"]
    set_text(e, "Type", T("wild", k))
    set_text(e, "Description", "TXT_KEY_UNIT_HZ_%s" % k)
    set_text(e, "Civilopedia", "TXT_KEY_UNIT_HZ_%s_PEDIA" % k)
    subs = texts_of(e, "SubCombatTypes", "SubCombatType")
    for x in w.get("subs_drop", []):
        if x not in subs:
            raise SystemExit("%s: donor %s has no sub-combat %s" % (k, a["donor"], x))
        subs.remove(x)
    for x in w.get("subs_add", []):
        if x in subs:
            raise SystemExit("%s: sub-combat %s already there" % (k, x))
        subs.append(x)
    replace_list(e, "SubCombatTypes", "SubCombatType", subs, ["Combat"])
    if "combat" in w:
        set_text(e, "iCombat", w["combat"])
    if "moves" in w:
        set_text(e, "iMoves", w["moves"])
    if w.get("terrain_imp") is not None:
        replace_list(e, "TerrainImpassableTypes", "TerrainType", w["terrain_imp"], ["iMoves", "iCost"])
    if w.get("feature_imp") is not None:
        replace_list(e, "FeatureImpassableTypes", "FeatureType", w["feature_imp"], ["TerrainImpassableTypes"])
    dart = art_of(d)
    for m in e.iter("EarlyArtDefineTag"):
        if m.text.strip() == dart:
            m.text = T("art", k)
    ko = e.find("KillOutcomes")
    for o in list(ko):
        ot = o.findtext("OutcomeType").strip()
        if ot.startswith("OUTCOME_SUBDUE"):
            set_text(o, "UnitType", T("sub", k))
            set_text(o, "iChance", kill["subdue"])
        elif ot == "OUTCOME_TALES_SEA":
            set_text(o, "UnitType", T("tales", k))
            set_text(o, "iChance", kill["tales"])
        elif ot == "OUTCOME_BONUS_SPAWNED":
            if kill.get("bonus"):
                set_text(o, "BonusType", kill["bonus"])
            else:
                ko.remove(o)
                continue
        elif ot == "OUTCOME_HUNTING_KILL":
            if a["kind"] == "land":
                set_text(o, "iChance", 100 - kill["subdue"])
        else:
            raise SystemExit("%s: unexpected donor outcome %s" % (k, ot))
        y = o.find("Yields")
        if y is not None:
            for i, c in enumerate(y.findall("iYield")):
                c.text = str(kill["yields"][i] if i < len(kill["yields"]) else 0)
    if kill.get("bonus") and not any(o.findtext("OutcomeType") == "OUTCOME_BONUS_SPAWNED" for o in ko):
        raise SystemExit("%s: a bonus outcome needs a donor that has one" % k)
    return e


def build_subdued(a, S):
    dw = S["UNIT_" + a["donor"]]
    dsub = outcome_unit(dw, "OUTCOME_SUBDUE")
    e = copy.deepcopy(S[dsub])
    k = a["key"]
    set_text(e, "Type", T("sub", k))
    set_text(e, "Capture", T("sub", k))
    set_text(e, "Description", "TXT_KEY_UNIT_SUBDUED_HZ_%s" % k)
    set_text(e, "Civilopedia", "TXT_KEY_UNIT_HZ_%s_PEDIA" % k)
    bl = [b for b in texts_of(e, "Buildings", "BuildingType")
          if not (b.startswith("BUILDING_FOLKLORE_") and not SHARED_FOLKLORE.match(b))
          and not b.startswith("BUILDING_REMAINS_")]
    for x in a["sub_drop"]:
        x = "BUILDING_" + x
        if x not in bl:
            raise SystemExit("%s: donor subdued %s has no %s" % (k, dsub, x))
        bl.remove(x)
    bl.append(T("folk", k))
    if a["remains"]:
        bl.append(T("remains", k))
    for x in a["sub_add"]:
        x = "BUILDING_" + x
        if x in bl:
            raise SystemExit("%s: %s listed twice" % (k, x))
        bl.append(x)
    replace_list(e, "Buildings", "BuildingType", bl, ["bOnlyDefensive", "bMilitaryTrade"])
    hl = texts_of(e, "Heritage", "Type")
    for x in a["her_drop"]:
        if x not in hl:
            raise SystemExit("%s: donor subdued %s has no heritage %s" % (k, dsub, x))
        hl.remove(x)
    hl = ([T("her", k)] if a["heritage"] else []) + hl + [x for x in a["her_add"] if x not in hl]
    replace_list(e, "Heritage", "Type", hl, ["Buildings"])
    dart = art_of(dw)
    for m in e.iter("EarlyArtDefineTag"):
        if m.text.strip() == dart:
            m.text = T("art", k)
    acts = e.find("Actions")
    if acts is not None and not a["combat_act"]:
        e.remove(acts)
    if acts is None and a["combat_act"]:
        raise SystemExit("%s: combat_act but the donor subdued unit has no Actions" % k)
    return e


def build_tales(a, S):
    dw = S["UNIT_" + a["donor"]]
    dt = outcome_unit(dw, "OUTCOME_TALES_SEA")
    e = copy.deepcopy(S[dt])
    k = a["key"]
    set_text(e, "Type", T("tales", k))
    set_text(e, "Capture", T("tales", k))
    set_text(e, "Description", "TXT_KEY_UNIT_HZ_TALESOF_%s" % k)
    bl = [b for b in texts_of(e, "Buildings", "BuildingType")
          if not (b.startswith("BUILDING_FOLKLORE_") and not SHARED_FOLKLORE.match(b))]
    bl.append(T("folk", k))
    for x in a.get("tales_add", []):
        bl.append("BUILDING_" + x)
    replace_list(e, "Buildings", "BuildingType", bl, ["bMilitaryTrade"])
    dart = art_of(S[dt])
    for m in e.iter("EarlyArtDefineTag"):
        if m.text.strip() == dart:
            m.text = T("tart", k)
    return e


def build_art(a, S, tales=False):
    k = a["key"]
    if tales:
        src = S[art_of(S[outcome_unit(S["UNIT_" + a["donor"]], "OUTCOME_TALES_SEA")])]
    else:
        src = S[art_of(S["UNIT_" + a["donor"]])]
    e = copy.deepcopy(src)
    set_text(e, "Type", T("tart" if tales else "art", k))
    set_text(e, "Button", BTN % ("hz_" + lo(k)))
    sc = a["wild"].get("scale")
    if sc and not tales:
        f = e.find("fScale")
        f.text = ("%.3f" % (float(f.text) * sc)).rstrip("0").rstrip(".")
    for tag, path in RESKIN.get(T("tart" if tales else "art", k), {}).items():
        c = e.find(tag)
        assert c is not None and c.text, "%s: the donor has no <%s> to replace" % (T("tart" if tales else "art", k), tag)
        c.text = path
    return e


def build_spawns(a):
    out = []
    for i, s in enumerate(a["spawns"]):
        e = ET.Element("SpawnInfo")
        sub(e, "Type", "SPAWN_HZ_%s%s" % (a["key"], "" if i == 0 else "_%d" % (i + 1)))
        sub(e, "UnitType", T("wild", a["key"]))
        sub(e, "PlayerType", s["player"])
        sub(e, "iTurns", s["turns"])
        sub(e, "iMinAreaPlotsPerPlayerUnit", s["density"][0])
        sub(e, "iMinAreaPlotsPerUnitType", s["density"][1])
        sub(e, "iMaxLocalDensity", s["density"][2])
        if s.get("prereq"):
            sub(e, "PrereqTech", s["prereq"])
        if s.get("obsolete"):
            sub(e, "ObsoleteTech", s["obsolete"])
        if not s.get("prereq") and not s.get("obsolete"):
            sub(e, "iStartDate", -200000)
        sub(e, "rateOverrideDefineName", "ANIMAL_SPAWN_MODIFIER")
        if s.get("hills"):
            sub(e, "bHills", 1)
        if s.get("fresh"):
            sub(e, "bFreshWaterOnly", 1)
        if "lat" in s:
            sub(e, "bLatitudeAbs", 1 if s.get("lat_abs") else 0)
            lat = s["lat"] if a["key"] not in LAT_RESCALED else tuple(rescale_lat(v) for v in s["lat"])
            sub(e, "iMinLatitude", lat[0])
            sub(e, "iMaxLatitude", lat[1])
        if "lon" in s:      # None = no bound on that side (the live rules cut the New World at -60, Asia at 60)
            if s["lon"][0] is not None:
                sub(e, "iMinLongitude", s["lon"][0])
            if s["lon"][1] is not None:
                sub(e, "iMaxLongitude", s["lon"][1])
        for tag, child, key in (("BonusTypes", "BonusType", "bonuses"), ("TerrainTypes", "TerrainType", "terrains"),
                                ("FeatureTypes", "FeatureType", "features")):
            if s.get(key):
                c = sub(e, tag)
                for v in s[key]:
                    sub(c, child, v)
        out.append(e)
    return out


def build_folklore(a, S):
    e = copy.deepcopy(S["BUILDING_FOLKLORE_OKAPI"])
    k = a["key"]
    set_text(e, "Type", T("folk", k))
    set_text(e, "Description", "TXT_KEY_BUILDING_HZ_FOLKLORE_%s" % k)
    set_text(e, "Civilopedia", "TXT_KEY_BUILDING_HZ_FOLKLORE_%s_PEDIA" % k)
    set_text(e, "FreeBuilding", T("folk", k))
    set_text(e, "ArtDefineTag", "ART_DEF_" + T("folk", k))
    c = ET.Element("iCost")
    c.text = "-1"      # = the engine default the live folklore buildings rely on (CvBuildingInfo.cpp 2119)
    insert_after(e, c, ["bNeverCapture"])
    return e


def build_remains(a, S):
    e = copy.deepcopy(S["BUILDING_REMAINS_MOA"])
    k = a["key"]
    set_text(e, "Type", T("remains", k))
    set_text(e, "Description", "TXT_KEY_BUILDING_HZ_REMAINS_%s" % k)
    set_text(e, "Civilopedia", "TXT_KEY_BUILDING_HZ_REMAINS_%s_PEDIA" % k)
    pb = e.find("PrereqAmountBuildings/PrereqBuilding/BuildingType")
    pb.text = T("folk", k)
    set_text(e, "ArtDefineTag", "ART_DEF_" + T("remains", k))
    c = ET.Element("iCost")
    c.text = "-1"
    insert_after(e, c, ["PrereqInCityBuildings"])
    return e


def build_heritage(a, S):
    e = copy.deepcopy(S["HERITAGE_FOLKLORE_JAGUAR"])
    k = a["key"]
    set_text(e, "Type", T("her", k))
    set_text(e, "Description", "TXT_KEY_HERITAGE_HZ_FOLKLORE_%s" % k)
    set_text(e, "Civilopedia", "TXT_KEY_BUILDING_HZ_FOLKLORE_%s_PEDIA" % k)
    set_text(e, "Button", BTN % ("hz_" + lo(k)))
    return e


def build_taxa():
    taxa = {}
    for a in ANIMALS:
        for t in a["taxa"]:
            taxa.setdefault(t, []).append(T("her", a["key"]))
    out = []
    for t in sorted(taxa):
        e = ET.Element("HeritageInfo")
        sub(e, "Type", t)
        c = sub(e, "PrereqOrHeritage")
        for h in taxa[t]:
            sub(c, "Type", h)
        out.append(e)
    return out


# ---- files ----------------------------------------------------------------------------------------------------------
HEAD = "<?xml version='1.0' encoding='UTF-8'?>\n<!-- %s -->\n"


def write_infos(name, root_tag, list_tag, schema, comment, elems):
    os.makedirs(MOD_DIR, exist_ok=True)
    root = ET.Element(root_tag)
    if schema:
        root.set("xmlns", "x-schema:../../XML/Schema/%s" % schema)
    lst = sub(root, list_tag)
    for e in elems:
        lst.append(e)
    with open(os.path.join(MOD_DIR, name), "w", encoding="utf-8", newline="\r\n") as f:
        f.write(HEAD % comment)
        f.write(ser(root, ""))
        f.write("\n")


def write_art(elems):
    root = ET.Element("Civ4ArtDefines")
    root.set("xmlns:xsi", "http://www.w3.org/2001/XMLSchema-instance")
    root.set("xsi:noNamespaceSchemaLocation", "..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd")
    lst = sub(root, "UnitArtInfos")
    for e in elems:
        lst.append(e)
    with open(os.path.join(MOD_DIR, "Horizons_WA_CIV4ArtDefines_Unit.xml"), "w", encoding="utf-8",
              newline="\r\n") as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n<!-- Horizons module, batch WA: unit art defines. Every '
                'animation, shadow and sound is the donor animal\'s and the button is new; the model is a re-skin '
                'of the donor (Art/Units/Horizons/Animals, gen_wa.py RESKIN) where one is ready, else the donor\'s '
                'own -->\n')
        f.write(ser(root, ""))
        f.write("\n")


def write_text(rows):
    os.makedirs(TXT_DIR, exist_ok=True)
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for tag, eng in rows:
        out.append("\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>" % (tag, esc(eng)))
    out.append("</Civ4GameText>")
    with open(os.path.join(TXT_DIR, "Horizons_WA_CIV4GameText.xml"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\n".join(out) + "\n")


def text_rows():
    rows = []
    for a in ANIMALS:
        k, n = a["key"], a["name"]
        t = TEXTS[k]
        rows += [("TXT_KEY_UNIT_HZ_%s" % k, n), ("TXT_KEY_UNIT_HZ_%s_PEDIA" % k, t["pedia"]),
                 ("TXT_KEY_UNIT_SUBDUED_HZ_%s" % k, "Subdued " + n)]
        if a["kind"] == "sea":
            rows.append(("TXT_KEY_UNIT_HZ_TALESOF_%s" % k, "Tales of " + n))
        rows += [("TXT_KEY_BUILDING_HZ_FOLKLORE_%s" % k, "Folklore - " + n),
                 ("TXT_KEY_BUILDING_HZ_FOLKLORE_%s_PEDIA" % k, t["folk"])]
        if a["remains"]:
            rows += [("TXT_KEY_BUILDING_HZ_REMAINS_%s" % k, "Remains - " + n),
                     ("TXT_KEY_BUILDING_HZ_REMAINS_%s_PEDIA" % k, t["remains"])]
        if a["heritage"]:
            rows.append(("TXT_KEY_HERITAGE_HZ_FOLKLORE_%s" % k, "Tale, " + n))
    return rows


def art_rows(S):
    rows = [("id", "kind", "subject", "brief")]
    for a in ANIMALS:
        k, n, x = a["key"], a["name"], "hz_" + lo(a["key"])
        t = TEXTS[k]
        rows.append((x, "icon", n + " (animal)", t["icon"]))
        rows.append((x, "reskin", art_of(S["UNIT_" + a["donor"]]), t["coat"]))
        if a["kind"] == "sea":
            tart = art_of(S[outcome_unit(S["UNIT_" + a["donor"]], "OUTCOME_TALES_SEA")])
            rows.append(("hz_talesof_" + lo(k), "reskin", tart,
                         "The donor's 'Tales of' card, repainted: " + t["tale_card"]))
        rows.append(("hz_folklore_" + lo(k), "icon", "= " + x,
                     "Alias: the folklore building shows the animal's own button (%s); nothing to paint." % x))
        if a["remains"]:
            rows.append(("hz_remains_" + lo(k), "icon", "= " + x,
                         "Alias: the remains building shows the animal's own button (%s); nothing to paint." % x))
    with open(os.path.join(BATCH, "art_WA.tsv"), "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write("\t".join(r) + "\n")
    return len(rows) - 1


def main():
    if "--refresh" in sys.argv:
        refresh()
    S = load_snapshot()
    units, spawns, blds, hers, arts = [], [], [], [], []
    for a in ANIMALS:
        units.append(build_wild(a, S))
        units.append(build_subdued(a, S))
        arts.append(build_art(a, S))
        if a["kind"] == "sea":
            units.append(build_tales(a, S))
            arts.append(build_art(a, S, tales=True))
        spawns += build_spawns(a)
        blds.append(build_folklore(a, S))
        if a["remains"]:
            blds.append(build_remains(a, S))
        if a["heritage"]:
            hers.append(build_heritage(a, S))
    write_infos("Horizons_WA_CIV4UnitInfos.xml", "Civ4UnitInfos", "UnitInfos", "C2C_CIV4UnitSchema.xml",
                "Horizons module, batch WA: sixteen wild animals the mod lacked, each with its subdued form (sea "
                "animals also their Tales); every entry is a copy of the closest live animal's with the changes of "
                "_work/gen_wa.py", units)
    write_infos("Horizons_WA_CIV4SpawnInfos.xml", "Civ4SpawnInfos", "SpawnInfos", "C2C_CIV4UnitSchema.xml",
                "Horizons module, batch WA: where and when the sixteen animals appear (latitudes on the pole-at-14 "
                "scale of the core rules - rescaled from true degrees, round 13; longitudes in degrees; "
                "bNeutralOnly left at its default: unowned land only)", spawns)
    write_infos("Horizons_WA_CIV4BuildingInfos.xml", "Civ4BuildingInfos", "BuildingInfos",
                "C2C_CIV4BuildingsSchema.xml",
                "Horizons module, batch WA: the animals' folklore buildings (built by a subdued animal, like the "
                "live BUILDING_FOLKLORE_OKAPI) and the remains of the extinct ones (like BUILDING_REMAINS_MOA)",
                blds)
    # ONE file, named exactly HeritageInfos.xml (see the docstring): first the six new tales, then the five merge
    # entries on live taxon heritages (the core file loads before every module file, so the taxa exist by then)
    for old in ("Horizons_WA_HeritageInfos.xml", "zDepend_Horizons_WA_HeritageInfos.xml"):
        if os.path.exists(os.path.join(MOD_DIR, old)):
            os.remove(os.path.join(MOD_DIR, old))      # earlier names the game never loaded
    write_infos("HeritageInfos.xml", "C2C_HeritageInfos", "HeritageInfos", "C2C_CIV4HeritageSchema.xml",
                "Horizons module, batch WA: the animals' tales (heritage), like HERITAGE_FOLKLORE_JAGUAR, then merge "
                "entries by which our tales also unlock the live taxon heritages (and so the live enclosures). "
                "CvHeritageInfo::copyNonDefaults appends PrereqOrHeritage and keeps every other tag except "
                "bNeedLanguage, which no taxon heritage sets. The file name must stay exactly HeritageInfos.xml",
                hers + build_taxa())
    write_art(arts)
    rows = text_rows()
    write_text(rows)
    n_art = art_rows(S)
    print("units %d, spawns %d, buildings %d, heritages %d (+%d taxon merges), unit art defines %d, texts %d, "
          "art rows %d" % (len(units), len(spawns), len(blds), len(hers), len(build_taxa()), len(arts), len(rows),
                           n_art))


# ---------------------------------------------------------------------------------------------------------------------
# THE TEXTS (part of the table): pedia = the animal (wild and subdued unit); folk = its folklore building and tale
# (the people's side of the story); remains = the extinct ones' remains building; icon = the button brief;
# coat = the reskin brief for the donor model; tale_card = the sea animals' 'Tales of' card.  Sources: notes_WA.md.
# ---------------------------------------------------------------------------------------------------------------------
TEXTS = {
    "LEOPARD": dict(
        pedia="The leopard has the widest range of any wild cat: most of Africa south of the Sahara and, in scattered "
              "populations, Arabia, the Caucasus, India, Southeast Asia, China and the Russian Far East. It is a "
              "solitary ambush hunter of forest, savanna and mountain, strong enough to drag a carcass heavier than "
              "itself up into a tree, out of reach of lions and hyenas. Unlike the jaguar's, its rosettes have no spot "
              "in the middle. Black leopards, born so because of a recessive gene, are one kind of black panther. "
              "Loss of habitat and hunting have made it a vulnerable species.",
        folk="In ancient Egypt the sem priest, who performed the Opening of the Mouth at a burial, wore a leopard "
             "skin; in the tomb of Tutankhamun his successor Ay is painted in one, performing the rite for the dead "
             "king. The Greeks gave the leopard to the god Dionysus, who was shown wearing its skin. In the Kingdom of "
             "Benin the leopard, king of the bush, stood for the Oba, the king of the city: the palace brass casters "
             "made leopard-shaped water vessels for his ceremonies, and a pair of leopards in brass or ivory flanked "
             "him when he sat in state.",
        icon="A leopard crouched along the branch of an acacia, head turned toward the viewer, golden coat with black "
             "rosettes, tail hanging down. Warm savanna dusk behind. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the jaguar as a leopard: paler golden-yellow ground colour, smaller and more crowded black "
             "rosettes with NO spot inside them, solid black spots on head and legs, white throat and belly, the tail "
             "ringed with black toward a white-tipped end."),
    "PUMA": dict(
        pedia="The puma, also called cougar or mountain lion, has the largest range of any wild land animal in the "
              "Americas, across 110 degrees of latitude from the Yukon in Canada to the southern Andes of Chile. It is "
              "not one of the roaring big cats: it growls, hisses, spits and whistles, and in the mating season it "
              "yowls. A solitary stalker of deer, it lives in forest, mountains and desert scrub alike. Hunted out of "
              "eastern North America by the early twentieth century, it survives there only in Florida, as the small "
              "population called the Florida panther.",
        folk="The word puma came into Spanish, and from there into English, from Quechua, the language of the Inca. "
             "The Moche of the Peruvian coast often shaped it in their pottery, and the Inca capital Cusco is "
             "reported to have been laid out in the shape of a puma. In North America its meaning changed from people "
             "to people: to the Cherokee it was a sacred animal, the Ojibwe placed it in the underworld as a wicked "
             "being, and for the Apache and the Walapai its wail foretold a death.",
        icon="A puma standing on a rocky ledge in profile, plain tawny coat, pale muzzle and dark tail tip, mountains "
             "and a pale sky behind. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the black panther as a puma: plain unspotted tawny to greyish-brown coat, cream-white chin, "
             "throat and belly, black-brown tail tip, dark patches at the base of the whiskers and on the backs of the "
             "ears."),
    "COYOTE": dict(
        pedia="The coyote is a wild dog of North and Central America, smaller and lighter than the grey wolf; its "
              "Latin name, Canis latrans, means barking dog. It eats almost anything: deer, rabbits, hares, rodents "
              "and birds, and fruit when it finds it. Few animals have gained so much from people. After 1900, as land "
              "was cleared for farms and the wolves were killed off, it spread from the West over the whole continent, "
              "and today it lives from Panama to northern Alaska, in the parks and suburbs of cities too, where it "
              "hunts mostly at night.",
        folk="Its name comes from coyotl in Nahuatl, the language of the Aztecs, whose god of music and dance, "
             "Huehuecoyotl, was painted in the codices as a man with a coyote's head. Across western North America "
             "Coyote is the trickster of the old stories, clever, greedy and foolish by turns, who mocks the rules "
             "that others keep. The Navajo tell how Coyote brought death into the world, the Maidu that he brought "
             "work, suffering and death, and the Zuni that he brought winter by stealing the light of the kachinas.",
        icon="A coyote with its head thrown back, howling, on a low rise of prairie grass under a pale moon, grey-buff "
             "coat with rusty legs and a black-tipped tail. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the wolf as a coyote: grizzled buff-grey back with a darker saddle, rusty-tawny legs, ears and "
             "muzzle, pale throat and belly, bushy tail with a black tip (the model is scaled down to 0.85)."),
    "WILD_YAK": dict(
        pedia="The wild yak lives on the treeless uplands of the Tibetan Plateau, between 3,000 and 5,500 metres, in "
              "northern Tibet, western Qinghai, southern Xinjiang and Ladakh. Bulls stand up to two metres at the "
              "shoulder and weigh up to 1.2 tonnes, about three times as much as the cows. Long hair hangs from the "
              "flanks in a skirt that can reach the ground, over a dense woolly undercoat that keeps out the cold. "
              "Poaching has made it rare: in 2008 there were thought to be no more than 10,000 mature animals, and it "
              "is listed as vulnerable.",
        folk="Tibetans call the wild yak drong. It is the ancestor of the domestic yak, and nomads have tried to raise "
             "its calves, but by an account of 1950 they never entirely succeeded. On the domestic yak, life on the "
             "plateau rests: its milk gives the butter for Tibetan tea, for temple lamps and for the butter sculptures "
             "of religious festivals, its dried dung is the fuel where no wood grows, and it carries loads over the "
             "high passes. Yak races are still run at festivals in Tibet and the Karakoram.",
        icon="A wild yak bull head-on in a snowy upland meadow, near-black shaggy coat hanging to the ground, pale "
             "upswept horns, breath steaming. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the musk ox as a wild yak: near-black to dark brown coat, the long shaggy skirt of hair "
             "reaching the ground, a greyish muzzle, horns pale grey; keep the musk ox's shape (scaled up to 1.1)."),
    "IRISH_ELK": dict(
        pedia="The Irish elk, Megaloceros giganteus, was neither only Irish nor an elk but a giant deer of Ice Age "
              "Eurasia, which ranged from Ireland to Lake Baikal. Stags stood about two metres at the shoulder and "
              "carried the largest antlers of any known deer, more than four metres from tip to tip and up to 40 "
              "kilograms in weight. It lived in open woodland and on the cold steppe at its edge rather than in dense "
              "forest. The last known animals lived in western Russia until about 7,700 years ago.",
        folk="Ice Age hunters painted it. An Irish elk on the walls of the Chauvet Cave in France is about 36,000 "
             "years old, and in the Grotte de Cougnac, painted some 25,000 to 19,000 years ago, giant deer are shown "
             "with a coloured hump on the shoulders and lines along the flanks, details that no skeleton could have "
             "shown. Its English name is a mistake of later centuries: the antlers were dug up in Ireland and taken "
             "for those of the moose, which the English then called the elk.",
        remains="So many skulls and antlers came out of Irish bogs that the animal was named after the island: more "
                "than a hundred individuals were found in Ballybetagh Bog near Dublin alone. In the 1690s the Dublin "
                "physician Thomas Molyneux described great antlers dug up at Dardistown, took them for those of the "
                "moose, and concluded that the animal had once been common in Ireland.",
        icon="An Irish elk stag in profile on a misty grassy plain, enormous pale palmate antlers spread wider than "
             "the animal is long, a dark hump on the shoulders. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the moose as an Irish elk: reddish-brown to fawn coat, a dark hump on the shoulders with a dark "
             "stripe running down from it across the flank, a dark collar on the neck, a pale rump patch, antlers "
             "pale bone colour (scaled up to 1.1)."),
    "WOOLLY_RHINOCEROS": dict(
        pedia="The woolly rhinoceros grazed the cold steppes of Ice Age Europe and northern Asia, from western Europe "
              "across the Russian Plain and Siberia to the Chukotka Peninsula. A thick brown coat kept it warm, and its "
              "front horn, flattened from side to side, grew a metre long or more. Carcasses frozen in the permafrost "
              "have kept its hair and skin. It vanished from Europe some 15,000 years ago and from its last refuge, "
              "in northeastern Siberia, about 14,000 years ago.",
        folk="The painters of the Chauvet Cave in France, more than 30,000 years ago, drew several rhinoceroses, among "
             "them a pair of woolly rhinoceroses butting horns. Its remains later fed other stories. A skull found at "
             "Klagenfurt in 1335 was taken for a dragon's and in 1590 served as the model for the head of the city's "
             "lindworm statue. The native peoples of Siberia took its horns for the claws of giant birds, and the "
             "naturalist Gotthilf Heinrich von Schubert named it Gryphus antiquitatis, the ancient griffin.",
        remains="Whole woolly rhinoceroses have come out of the ground. In 1929 an expedition of the Polish Academy of "
                "Arts and Sciences recovered the mummified remains of three of them at Starunia, in present-day "
                "Ukraine. In 2014 two hunters in the Abyisky district of Yakutia found a young one, named Sasha after "
                "one of them, with skull, legs and hair largely intact; it had lived some 34,000 years ago.",
        icon="A woolly rhinoceros striding through snow-dusted steppe grass, head low, long brown coat, a great "
             "flattened front horn and a smaller second horn. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the white rhinoceros as a woolly rhinoceros: long shaggy reddish-brown to dark brown hair over "
             "the whole body, longest on neck, shoulders and belly; dark horns; the texture must read as fur, not "
             "bare hide."),
    "DIPROTODON": dict(
        pedia="Diprotodon was the largest marsupial that ever lived: a plant-eater 1.8 metres high at the shoulder, "
              "more than four metres long and perhaps up to three and a half tonnes in weight. Its closest living "
              "relatives are the wombats and the koala. Its fossils have been found in every Australian state, more "
              "widely than those of any other giant animal of ancient Australia. It died out about 40,000 years ago, "
              "thousands of years after people reached Australia; whether hunting, fire or a drying climate was to "
              "blame is still debated.",
        folk="Aboriginal people lived beside Diprotodon for thousands of years, and when its bones came to light they "
             "were fitted into older stories. Near Lake Eyre in 1892 the geologist Henry Yorke Lyell Brown recorded "
             "that Aboriginal people linked its fossils with the Rainbow Serpent, and others connected such bones with "
             "the bunyip, the monster of the waterholes. Some writers think the bunyip or certain rock paintings keep "
             "a memory of the living animal; this has not been proven.",
        remains="Diprotodon was the first fossil mammal from Australia to be described. In 1830 the farmer George "
                "Ranken found bones in the Wellington Caves in New South Wales; they were dug out by an expedition "
                "led by Major Thomas Mitchell, and in 1838 Richard Owen named the animal. The largest find came from "
                "the dry salt lake of Lake Callabonna in South Australia, first noticed by an Aboriginal stockman: in "
                "1893 Henry Hurst dug there for the South Australian Museum and found the remains of up to 360 "
                "animals.",
        icon="A Diprotodon, a giant wombat-like marsupial as big as a rhinoceros, walking through dry eucalyptus "
             "woodland, brown fur, heavy head held low. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the wombat as a Diprotodon: coarse brown-grey fur, darker legs and feet, paler face and belly; "
             "the model is scaled up to 2.2 so that it stands as large as a rhinoceros."),
    "ELEPHANT_SEAL": dict(
        pedia="Elephant seals are the largest of all seals: a bull can weigh up to 4,000 kilograms, several times as "
              "much as a cow, and carries a fleshy, trunk-like nose. The southern species breeds on subantarctic "
              "islands such as South Georgia and Macquarie Island, the northern one along the Pacific coast of North "
              "America. On the breeding beaches a single bull holds a harem of up to fifty cows. At sea they "
              "regularly dive to 1,500 metres and can hold their breath for more than 100 minutes, hunting squid, "
              "octopuses, rays, small sharks and fish.",
        folk="Sealers wanted it only for its blubber. In the nineteenth century both species were hunted for lamp oil "
             "almost to extinction, and the northern elephant seal was believed extinct until a few survivors were "
             "found on Guadalupe Island off Mexico. Protected since, it has come back to its old beaches: a 2005 "
             "study estimated about 124,000 animals in the California breeding stock alone.",
        icon="An elephant seal bull rearing up on a beach, head thrown back, the great trunk-like nose hanging over "
             "an open roaring mouth, grey surf behind. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the sea lion as an elephant seal bull: grey-brown skin, the neck and chest mottled pink and "
             "scarred, a large drooping nose shaded onto the snout (the model is scaled up to 1.4)."),
    "SPERM_WHALE": dict(
        pedia="The sperm whale is the largest toothed predator on Earth. Males average 16 metres and 45 tonnes, "
              "females 11 metres and 15 tonnes. Its huge square head holds the spermaceti organ, filled with a liquid "
              "of fats and waxes, and the largest brain of any animal. It dives to more than 2,000 metres and for up "
              "to two hours to hunt squid, the giant squid among them. Females and their young live in warm seas in "
              "lasting family units of about ten, while grown males range alone toward the poles. It is listed as "
              "vulnerable.",
        folk="Its ambergris, a waxy substance formed in its gut and found drifting at sea, has long been prized as a "
             "fixative for perfume. American whalers began to hunt it around 1720 off New England, the British and "
             "the French followed, and soon ships chased it over every ocean for spermaceti, which made the best "
             "candles and lubricated machines, and for its oil. On 20 November 1820 a sperm whale rammed and sank the "
             "whaleship Essex of Nantucket in the Pacific; only eight of her crew of twenty survived. The "
             "International Whaling Commission gave it full protection in 1985.",
        icon="A sperm whale breaching from a dark sea, the huge square head and narrow lower jaw clear of the water, "
             "wrinkled grey skin, spray flying. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the humpback as a sperm whale: uniform dark grey to brownish-grey wrinkled skin, white lips "
             "and mouth lining; paint out the humpback's white flippers, throat grooves and knobs.",
        tale_card="a whaleboat with harpooners in a heavy sea beside the square grey head of a sperm whale, in the "
                  "browns and blues of an old whaling print."),
    "COMMON_OCTOPUS": dict(
        pedia="The common octopus lives on rocky sea floors along warm and temperate coasts, mostly shallower than "
              "200 metres. It has eight arms whose suckers can taste what they touch, three hearts, and blood made "
              "blue by copper, and it can change the colour of its skin to vanish against the rocks. From a shelter "
              "among the stones it hunts crabs, lobsters and shellfish. In the laboratory octopuses learn mazes and "
              "tell people apart. They live only a year or two: a female guards her eggs until they hatch and then "
              "dies.",
        folk="Potters of Minoan Crete decorated their vases with octopuses around 1500 BC. Aristotle, in his History "
             "of Animals, described how it hunts by changing its colour to match the stones around it. The kraken of "
             "sailors' tales was imagined as a giant octopus, and on the coasts of the Mediterranean and of Asia the "
             "octopus has been a favourite food.",
        icon="A reddish-brown octopus spread over a pale rock on the sea floor, arms curling outward with their pale "
             "suckers showing, one eye watching the viewer. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the giant squid as a common octopus: mottled reddish-brown to orange skin with pale flecks and "
             "pale suckers; no fins painted (the model is scaled down to 0.6).",
        tale_card="an octopus coiled around a clay amphora on a sandy sea floor, painted like the octopus on a "
                  "Minoan jar, brown on cream."),
    "ANDEAN_CONDOR": dict(
        pedia="The Andean condor is one of the largest flying birds, with wings that can span 3.3 metres and a weight "
              "of up to 15 kilograms. It lives along the Andes from Venezuela and Colombia to Tierra del Fuego and "
              "searches the mountains and the Pacific coast for carcasses. It hardly ever beats its wings: flight "
              "recorders show it flapping for about one hundredth of its time in the air, riding rising air instead, "
              "and Charles Darwin watched condors for half an hour without seeing a single wingbeat. A pair raises one "
              "chick about every second year, and a condor may live fifty years or more.",
        folk="In Andean belief the condor was linked with the sun and ruled the upper world. It is the national bird "
             "of Bolivia, Chile, Colombia and Ecuador and a national symbol of Argentina and Peru. In the yawar "
             "fiesta, the blood festival of some Andean villages in Peru, a condor is tied to the back of a bull, "
             "where it pecks at the animal while men fight it; the condor usually survives and is set free.",
        icon="An Andean condor soaring with wings spread wide against snowy peaks, black body, white wing panels and "
             "white ruff, bare head. One bold bird that reads at 32 pixels; no text.",
        coat="Repaint the vulture as an Andean condor: glossy black body and wings with broad white panels on the "
             "upper wings, a white fluffy ruff at the base of the bare neck, bare dull-red to grey head (the model is "
             "scaled up to 1.3)."),
    "GREEN_ANACONDA": dict(
        pedia="The green anaconda, a boa of South America east of the Andes, is the heaviest snake in the world. "
              "Females are much larger than males; the longest and heaviest reliably measured was 5.21 metres long "
              "and weighed 97.5 kilograms, and claims of anacondas eleven or twelve metres long have never been backed "
              "by a specimen. It lives in swamps, flooded grasslands and slow rivers from Trinidad to Paraguay, waiting "
              "in the water for fish, birds, caimans and mammals, which it kills by constriction; it has no venom. The "
              "young are born alive.",
        folk="Stories of monster snakes are told all over the Amazon, and many tell of anacondas taking people, though "
             "there is little evidence that they do. For the Tukanoan peoples of the Vaupes river, on the border of "
             "Colombia and Brazil, the anaconda is an ancestor: in their origin stories the first people travelled up "
             "the Negro and Vaupes rivers inside a great anaconda, which set each group ashore in its own place, in an "
             "order that still ranks them.",
        icon="A green anaconda coiled half out of dark river water among reeds, olive body with round black "
             "blotches, head raised. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the ball python as a green anaconda: olive-green body with large round black blotches along the "
             "back and smaller black spots with yellowish centres along the sides, yellowish belly (the model is "
             "scaled up to 1.8)."),
    "RESPLENDENT_QUETZAL": dict(
        pedia="The resplendent quetzal lives in the mountain cloud forests of Central America, from southern Mexico "
              "to western Panama. The male is shining green above and crimson below, and in the breeding season his "
              "tail coverts grow longer than the rest of his body and trail behind him like ribbons. It feeds largely "
              "on small fruit, above all wild avocados, which it swallows whole before bringing up the stones, and so "
              "it spreads the trees. It nests in holes in rotting trees, often old woodpecker holes.",
        folk="The Maya and the Aztecs held its green tail feathers sacred, a sign of the growing plants of spring; "
             "only rulers and some high nobles wore them in their diadems. Killing the bird was forbidden by law, so "
             "hunters caught it, plucked the long feathers and let it go. It was linked with Quetzalcoatl, the "
             "feathered serpent. Guatemala made it the national bird: it stands on the flag and the coat of arms, and "
             "since 1925 the country's money has been called the quetzal.",
        icon="A male resplendent quetzal perched on a mossy branch, emerald back, crimson breast, its long green tail "
             "plumes hanging below the branch, misty cloud forest behind. One bold bird that reads at 32 pixels; no "
             "text.",
        coat="Repaint the macaw as a resplendent quetzal: iridescent emerald-green head, back and wings, crimson "
             "breast and belly, white under the tail, small yellow bill; long green tail plumes where the macaw's "
             "tail is."),
    "DODO": dict(
        pedia="The dodo was a flightless pigeon some 70 centimetres tall that lived only on Mauritius, in the Indian "
              "Ocean; its nearest living relative is the Nicobar pigeon. Dutch sailors first wrote of it in 1598. "
              "Sailors hunted it, but the pigs and macaques that came with the settlers probably did it more harm, and "
              "within a lifetime it was gone: the last widely accepted sighting dates from 1662.",
        folk="Live dodos were carried to Europe and Asia as curiosities. Around 1638 the English writer Sir Hamon "
             "L'Estrange saw one alive in London, and a Mughal painting of about 1625, attributed to Ustad Mansur, "
             "shows a dodo. Its disappearance made it the very image of extinction, remembered in "
             "the English phrase dead as a dodo.",
        remains="For two centuries Europe kept almost nothing of the dodo. The stuffed specimen in Oxford decayed until, "
                "by about 1755, only its head and a foot were kept; the story that the museum burned it is now "
                "thought to be a myth. In 1865 George Clark, the government schoolmaster at Mahebourg, found an "
                "abundance of dodo bones in the marsh of Mare aux Songes in Mauritius, and the bird could be studied "
                "at last.",
        icon="A dodo standing in a forest clearing, plump blue-grey body, tiny wings, a curly white tail tuft and a "
             "big hooked bill. One bold bird that reads at 32 pixels; no text.",
        coat="Repaint the turkey as a dodo: blue-grey plumage, a tuft of curly whitish tail feathers, tiny greyish "
             "wings, a large hooked bill pale with a dark tip, yellow legs; no red wattles or bare red skin."),
    "WHITE_STORK": dict(
        pedia="The white stork breeds in Europe, northwestern Africa and western Asia and winters in Africa south of "
              "the Sahara, as far as South Africa, with a few in India. It walks through wet meadows and fields "
              "taking insects, frogs, fish, mice and other small animals. Because it soars on rising warm air, which "
              "does not form over water, it avoids crossing the Mediterranean and funnels past the Bosphorus and the "
              "Levant or across the Strait of Gibraltar. Adults are almost silent; mates greet each other by "
              "clattering their bills.",
        folk="The stork builds its big nest of sticks on roofs, chimneys and churches, and in much of Europe that nest "
             "was welcome: in Germany it was thought to protect the house from fire, and people put up platforms to "
             "bring storks and their luck. Where storks went in winter was a puzzle until 1822, when a stork found "
             "near Kluetz in Mecklenburg carried a 75-centimetre spear from central Africa; this arrow stork, kept in "
             "the zoological collection of the University of Rostock, showed that birds migrate to distant winter "
             "quarters. It is the national bird of Lithuania, Belarus and Poland.",
        icon="A white stork standing on a big stick nest on top of a red-tiled chimney, white body, black wing "
             "feathers, bright red bill and legs, blue sky behind. One bold bird that reads at 32 pixels; no text.",
        coat="Repaint the flamingo as a white stork: pure white body and neck, black flight feathers along the back "
             "edge of the wings, bright red bill and legs; no pink anywhere."),
    "PANGOLIN": dict(
        pedia="Pangolins are mammals armoured in overlapping scales made of keratin, the stuff of human fingernails. "
              "The eight species live in Africa south of the Sahara and in South and Southeast Asia. They have no "
              "teeth: a sticky tongue up to 40 centimetres long gathers the ants and termites whose nests they tear "
              "open with strong front claws, and when threatened a pangolin curls into a ball. All eight species are "
              "threatened, and the pangolin is said to be the most trafficked mammal in the world, hunted for its meat "
              "and its scales.",
        folk="Its name comes from the Malay pengguling, one who rolls up. Among the Lele of the Kasai, in the Congo, "
             "the anthropologist Mary Douglas found the pangolin to be an animal that fitted none of their "
             "categories, and so the most powerful: in the pangolin cult, open only to men who had fathered both a son "
             "and a daughter by the same wife, eating it brought fertility. In 1876 the Maharaja of Datia gave the "
             "visiting Prince of Wales, the future Edward VII, a coat of armour and a helmet covered with gilded "
             "pangolin scales.",
        icon="A pangolin walking on its hind legs on a forest floor, tail held out behind, body covered in large "
             "overlapping olive-brown scales, small pointed head. One bold animal that reads at 32 pixels; no text.",
        coat="Repaint the armadillo as a pangolin: overlapping olive-brown to golden-brown scales over back, sides "
             "and tail, painted like large pine-cone scales; pale, sparsely haired face and belly (the model is "
             "scaled up to 1.2)."),
}

if __name__ == "__main__":
    main()
