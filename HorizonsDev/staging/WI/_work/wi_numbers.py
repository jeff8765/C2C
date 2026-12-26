# -*- coding: utf-8 -*-
"""Batch WI - the NUMBERS of the one table (names, techs, terrains, yields, builds, units, art).
The texts are in wi_texts.py. gen_wi.py writes every staged file from these two modules only;
verify_wi.py and ai_wi.py import them. Change a number here, then run gen_wi.py, verify_wi.py and ai_wi.py.

Yields are food / production / commerce, ADDED to the terrain's own yield. A rung is (technology, yields) and adds
once that technology is known (CvTeam::processTech). No improvement repeats a technology among its rungs.
"""

# ---- terrain groups (live Types) -------------------------------------------------------------------------------
LAKES = ["TERRAIN_LAKE_SHORE", "TERRAIN_LAKE"]
COAST = ["TERRAIN_COAST"]
COAST_POLAR = ["TERRAIN_COAST_POLAR"]
COAST_TROP = ["TERRAIN_COAST_TROPICAL"]
DEEP_COLD = ["TERRAIN_COAST_DEEP", "TERRAIN_COAST_DEEP_POLAR"]
SEA_COLD = ["TERRAIN_SEA", "TERRAIN_SEA_POLAR"]
TUNDRA = ["TERRAIN_TUNDRA", "TERRAIN_PERMAFROST", "TERRAIN_TAIGA"]
ICE = ["TERRAIN_ICE"]
SUNNY_WASTE = ["TERRAIN_DESERT", "TERRAIN_DUNES", "TERRAIN_SALT_FLATS", "TERRAIN_BARREN"]
MARS_DRY = ["TERRAIN_MARTIAN_DESERT", "TERRAIN_MARTIAN_DUNES", "TERRAIN_MARTIAN_ROCKY"]
VENUS = ["TERRAIN_VENUS", "TERRAIN_VENUS_LOWLANDS", "TERRAIN_VENUS_HIGHLANDS"]
MERCURY = ["TERRAIN_MERCURY"]
ICE_MOONS = ["TERRAIN_EUROPA", "TERRAIN_GANYMEDE", "TERRAIN_CALLISTO", "TERRAIN_ENCELADUS", "TERRAIN_TRITON"]
TITAN = ["TERRAIN_TITAN"]

# ---- who builds what (live units; merge entries in zDepend_Horizons_WI_CIV4UnitInfos.xml) -----------------------
SEA_WORKERS = ["UNIT_WORKBOAT_CLASSIC", "UNIT_WORKBOAT_MIDDLE", "UNIT_WORKBOAT_MODERN", "UNIT_CONSTRUCT_SHIP",
               "UNIT_GONE_DAU"]
# the carriers of BUILD_MINE (live) plus the three late workers that no longer carry it
LAND_WORKERS = ["UNIT_GATHERER", "UNIT_WORKER", "UNIT_WORKANIMAL", "UNIT_WORKBUFFALO", "UNIT_WORKMULE",
                "UNIT_WORKELEPHANT", "UNIT_WORKLLAMA", "UNIT_WORKCAMEL", "UNIT_WORKER_INDUSTRIAL", "UNIT_WORKER_MODERN",
                "UNIT_CLONES", "UNIT_WORKER_ANDROID", "UNIT_UNDEAD_WORKER", "UNIT_WORKMAMMOTH", "UNIT_RAPANUIWORKER",
                "UNIT_FORTY_NINER", "UNIT_LULE_NOMADS", "UNIT_RIVER_WORKER", "UNIT_CIBOLA_PEASANT",
                "UNIT_MAHOGANY_WOODCUTTER"]
# the carriers of BUILD_MODERN_WINDMILL / BUILD_SOLAR_PANELS (live)
LATE_WORKERS = ["UNIT_WORKER_INDUSTRIAL", "UNIT_WORKER_MODERN", "UNIT_CLONES", "UNIT_WORKER_ANDROID",
                "UNIT_FORTY_NINER"]
MARS_WORKERS = ["UNIT_MARTIAN_WORKER"]
VENUS_WORKERS = ["UNIT_VENUS_WORKER"]
OUTER_WORKERS = ["UNIT_MAGSAIL_WORKER", "UNIT_NANOWORKER"]       # the carriers of the live Mercury / Jovian builds
SURFACE_ROUTE_WORKERS = ["UNIT_LUNAR_WORKER", "UNIT_LUNAR_BULLDOZER", "UNIT_MARTIAN_WORKER", "UNIT_VENUS_WORKER"]
CISLUNAR_ROUTE_WORKERS = ["UNIT_CISLUNAR_WORKER"]
SOLAR_ROUTE_WORKERS = ["UNIT_SOLAR_WORKER"]

LIVE_NIF = {
    "nets": ("Art/Structures/Improvements/Nets/Nets.nif", "Art/Structures/Improvements/Nets/Nets.kfm"),
    "watermill": ("Art/Structures/Improvements/WaterMill/WaterMill.nif",
                  "Art/Structures/Improvements/WaterMill/WaterMill.kfm"),
    "waterworked": ("Art/Structures/Improvements/WaterWorked/WaterWorked.nif",
                    "Art/Structures/Improvements/WaterWorked/WaterWorked.kfm"),
    "camp": ("Art/Structures/Improvements/Camp/Camp.nif", "Art/Structures/Improvements/Camp/Camp.kfm"),
    "radar": ("Art/Structures/Improvements/radar/Radar.nif", ""),
    "solar": ("Art/Structures/Improvements/Solar/soltown.nif", ""),
    "quarry": ("Art/Structures/Improvements/Quarry/Quarry.nif", "Art/Structures/Improvements/Quarry/Quarry.kfm"),
    "condenser": ("Art/Structures/Improvements/Condenser/condenser.nif", ""),
    "coremine": ("Art/Structures/Improvements/Core_Mine/coremine.nif",
                 "Art/Structures/Improvements/Mine/Mine_Modern.kfm"),
    "oilwell": ("Art/Structures/Improvements/OilWell/OilWell.nif", "Art/Structures/Improvements/OilWell/OilWell.kfm"),
}

# ---- the sixteen improvements ------------------------------------------------------------------------------------
# key: Types are IMPROVEMENT_HZ_<key>, BUILD_HZ_<key>, ART_DEF_IMPROVEMENT_HZ_<key>; art id hz_impr_<key lower>
# area: sea / cold / earth / space (for the notes); next: ImprovementUpgrade (a staged key); pillage: ImprovementPillage
# props: (property, amount per turn) on the plot and its neighbours, as the live Forest Preserve / Offshore Platform
IMPS = [
    dict(key="FISH_WEIR", area="sea", water=True, tech="TECH_CONSTRUCTION",
         terrains=LAKES + COAST, yields=[1, 0, 0],
         rungs=[],
         build=dict(time=500, cost=10, hotkey="KB_W"), units=SEA_WORKERS, pillagegold=5,
         art=dict(live="nets", scale=0.8, iscale=0.6), model=False),
    dict(key="SALT_PANS", area="sea", water=True, tech="TECH_CANAL_SYSTEMS",
         terrains=COAST_TROP, yields=[0, 1, 2],
         rungs=[("TECH_WIRELESS_ELECTRICITY", [0, 0, 1]), ("TECH_WEATHER_CONTROL", [0, 1, 0])],
         build=dict(time=600, cost=30, hotkey="KB_S"), units=SEA_WORKERS, pillagegold=10,
         art=dict(live="waterworked", scale=1.0, iscale=0.6), model=True),
    dict(key="TIDE_MILL", area="sea", water=True, tech="TECH_ENGINEERING",
         terrains=COAST + COAST_POLAR, yields=[0, 1, 0],
         rungs=[("TECH_HYDROELECTRICITY", [0, 1, 0])],
         build=dict(time=700, cost=25, hotkey="KB_M"), units=SEA_WORKERS, pillagegold=10,
         art=dict(live="watermill", scale=0.8, iscale=0.6), model=False),
    dict(key="MUSSEL_BOUCHOTS", area="sea", water=True, tech="TECH_AGRICULTURAL_TOOLS",
         terrains=COAST + COAST_TROP, yields=[1, 0, 1], next="SHELLFISH_PARKS", upgtime=20,
         rungs=[],
         build=dict(time=600, cost=20, hotkey="KB_U"), units=SEA_WORKERS, pillagegold=10,
         props=("PROPERTY_WATER_POLLUTION", -2),
         art=dict(live="waterworked", scale=1.2, iscale=0.6), model=True),
    dict(key="SHELLFISH_PARKS", area="sea", water=True, tech="TECH_MARINE_BIOLOGY",
         terrains=COAST + COAST_TROP, yields=[1, 0, 2], pillage="MUSSEL_BOUCHOTS",
         rungs=[("TECH_WIRELESS_ELECTRICITY", [1, 0, 0]), ("TECH_WEATHER_CONTROL", [1, 0, 0])],
         build=dict(time=1200, cost=60, hotkey="KB_U"), units=SEA_WORKERS, pillagegold=25,
         props=("PROPERTY_WATER_POLLUTION", -3),
         art=dict(live="nets", scale=1.1, iscale=0.6), model=True),
    dict(key="NORI_FARM", area="sea", water=True, tech="TECH_BOTANY",
         terrains=DEEP_COLD, yields=[1, 0, 1], next="KELP_FARM", upgtime=30,
         rungs=[("TECH_FOOD_PRESERVATION", [0, 0, 1]), ("TECH_WEATHER_CONTROL", [0, 0, 1])],
         build=dict(time=800, cost=25, hotkey="KB_L"), units=SEA_WORKERS, pillagegold=10,
         props=("PROPERTY_WATER_POLLUTION", -2),
         art=dict(live="nets", scale=1.0, iscale=0.6), model=False),
    dict(key="KELP_FARM", area="sea", water=True, tech="TECH_GAIA_ECOLOGY",
         terrains=COAST + DEEP_COLD + SEA_COLD, yields=[2, 0, 2],
         rungs=[("TECH_WEATHER_CONTROL", [0, 1, 1])],
         build=dict(time=2000, cost=150, hotkey="KB_L"), units=SEA_WORKERS, pillagegold=40,
         props=("PROPERTY_WATER_POLLUTION", -4),
         art=dict(live="nets", scale=1.5, iscale=0.7), model=False),
    dict(key="REINDEER_CAMP", area="cold", water=False, tech="TECH_HZ_HORSE_COLLAR",
         terrains=TUNDRA, yields=[1, 0, 1],
         rungs=[("TECH_REFRIGERATION", [1, 0, 0])],
         build=dict(time=500, cost=10, hotkey="KB_R"), units=LAND_WORKERS, pillagegold=10,
         art=dict(live="camp", scale=0.9, iscale=0.6), model=False),
    dict(key="SEAL_CAMP", area="cold", water=False, tech="TECH_SPEARFISHING",
         terrains=ICE, yields=[1, 0, 0],
         rungs=[("TECH_COMMERCIAL_WHALING", [0, 0, 1])],
         build=dict(time=300, cost=5, hotkey="KB_H"), units=LAND_WORKERS, pillagegold=5,
         art=dict(live="camp", scale=0.7, iscale=0.6), model=False),
    dict(key="POLAR_STATION", area="cold", water=False, tech="TECH_HZ_SCIENTIFIC_EXPEDITIONS",
         terrains=ICE, yields=[0, 1, 7],
         rungs=[("TECH_ECOLOGY", [0, 0, 2]), ("TECH_WEATHER_CONTROL", [0, 0, 2])],
         build=dict(time=1000, cost=60, hotkey="KB_P"), units=LAND_WORKERS, pillagegold=30,
         art=dict(live="radar", scale=0.6, iscale=0.6), model=False),
    dict(key="SOLAR_FUEL_ARRAY", area="earth", water=False, tech="TECH_ARTIFICIAL_PHOTOSYNTHESIS",
         terrains=SUNNY_WASTE, yields=[0, 11, 2],
         rungs=[("TECH_WEATHER_CONTROL", [0, 1, 1])],
         build=dict(time=2500, cost=250, hotkey="KB_F"), units=LATE_WORKERS, pillagegold=50,
         props=("PROPERTY_AIR_POLLUTION", -3),
         art=dict(live="solar", scale=1.15, iscale=0.8), model=False),
    dict(key="REGOLITH_BRICKWORKS", area="space", water=False, flat=True, tech="TECH_GEOSCULPTING",
         terrains=["TERRAIN_MARTIAN_DESERT", "TERRAIN_MARTIAN_DUNES"], yields=[0, 17, 0],
         rungs=[("TECH_STELLAR_ENGINE", [0, 10, 4]), ("TECH_KARDASHEV_ASCENSION", [0, 14, 6])],
         build=dict(time=3000, cost=400, hotkey="KB_C"), units=MARS_WORKERS, pillagegold=100,
         art=dict(live="quarry", scale=1.0, iscale=0.7), model=False),
    dict(key="AEROSTAT_HABITAT", area="space", water=False, tech="TECH_COLONY_ARCOLOGY",
         terrains=VENUS, yields=[4, 0, 12],
         rungs=[("TECH_ECOSYNTHESIS", [1, 0, 2]), ("TECH_STELLAR_ENGINE", [3, 0, 8]), ("TECH_KARDASHEV_ASCENSION", [4, 0, 12])],
         build=dict(time=3500, cost=500, hotkey="KB_A"), units=VENUS_WORKERS, pillagegold=100,
         art=dict(live="condenser", scale=0.3, iscale=0.6), model=True),
    dict(key="REPLICATOR_MINE", area="space", water=False, tech="TECH_PLANET_CRACKING",
         terrains=MERCURY, yields=[0, 20, 0],
         rungs=[("TECH_STELLAR_ENGINE", [0, 16, 4]), ("TECH_KARDASHEV_ASCENSION", [0, 22, 8])],
         build=dict(time=3500, cost=700, hotkey="KB_M"), units=OUTER_WORKERS, pillagegold=100,
         art=dict(live="coremine", scale=1.3, iscale=0.7), model=False),
    dict(key="ICE_BOREHOLE", area="space", water=False, tech="TECH_ASTROECOLOGY",
         terrains=ICE_MOONS, yields=[6, 1, 4],
         rungs=[("TECH_ARTIFICIAL_STARS", [8, 4, 8])],
         build=dict(time=3500, cost=500, hotkey="KB_O"), units=OUTER_WORKERS, pillagegold=100,
         art=dict(live="oilwell", scale=1.2, iscale=0.7), model=False),
    dict(key="DUNE_QUARRY", area="space", water=False, tech="TECH_CLOSED_ECONOMIES",
         terrains=TITAN, yields=[2, 18, 6],
         rungs=[("TECH_ARTIFICIAL_STARS", [4, 8, 8])],
         build=dict(time=3500, cost=500, hotkey="KB_Q"), units=OUTER_WORKERS, pillagegold=100,
         art=dict(live="quarry", scale=1.0, iscale=0.7), model=False),
]

# ---- the three routes ----------------------------------------------------------------------------------------------
# value: RouteInfo iValue (the AI's ranking); never a value a live route has on the same terrain (see notes_WI.md)
ROUTES = [
    dict(key="HOP_NETWORK", tech="TECH_LAUNCH_ARCOLOGY", value=3, move=25, flat=25, yields=[1, 1, 2],
         build=dict(time=800, cost=150, hotkey="KB_R"), units=SURFACE_ROUTE_WORKERS, advstart=30,
         models_from="ROUTE_PLANETARY_MAGLEV"),
    dict(key="TETHER_RELAY", tech="TECH_ATOMIC_SCALE_ENGINEERING", value=4, move=40, flat=40, yields=[1, 1, 2],
         build=dict(time=800, cost=150, hotkey="KB_R"), units=CISLUNAR_ROUTE_WORKERS, advstart=30,
         models_from="ROUTE_ORBITAL_TRAJECTORY"),
    dict(key="DEPOT_LANE", tech="TECH_FUSION_SPACECRAFT", value=3, move=25, flat=25, yields=[1, 1, 2],
         build=dict(time=800, cost=200, hotkey="KB_R"), units=SOLAR_ROUTE_WORKERS, advstart=30,
         models_from="ROUTE_SOLAR_TRAJECTORY"),
]


def imp(key):
    for x in IMPS:
        if x["key"] == key:
            return x
    raise KeyError(key)
