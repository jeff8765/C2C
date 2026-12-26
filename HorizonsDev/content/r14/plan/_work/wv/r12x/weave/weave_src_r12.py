# -*- coding: utf-8 -*-
"""weave_src_r12.py - round 12's decisions for the tech weave (batch KT, "the Earthworks thread"; agent r12-kt,
2026-12-01).  Read by `techweave.py build`.

COLUMNS  round 12 inserts NO column (the brief; weave_conf.R12_NEW_COLUMNS = False): empty.
NEW      one entry per round-12 tech:
         N(type, x, row, or_, and_=(), to=(), name=..., era=..., note=...)
           x     the LIVE column of the installed layout (an int); the cell (x, row) must be free and no installed arrow
                 may pass through it (or the arrow is taken over by form a, see `to`)
           or_   the one OR prerequisite (the arrow), at most 3 columns to the left (weave_conf.MAX_ARROW_R12)
           and_  AND prerequisites (icons); an icon another prerequisite already implies is pruned (PRUNE_IMPLIED_ANDS)
           to    dependents: (TECH_X, 'c') adds this tech to X's AND list (an icon on X); (TECH_X, 'a') replaces X's OR
                 prerequisite or_ by this tech (X's arrow now comes from here - used where an installed arrow runs
                 through the chosen cell).  A 'c' naming an INSTALLED pack tech (round 7 / 8 / 11) is an AMENDMENT of
                 its frozen row (see weave_conf.py).
Source of every row: content\\r12\\plan\\techs.tsv (CONTENT_PLAN_R12.md section B, accepted in DECISIONS_R12 11); where a
cell or an edge of the plan was impossible in the installed tree the nearest legal one was taken - the reasons are in
`note` and in content\\r12\\weave\\WEAVE_R12.md.
"""
COLUMNS = []
PRUNE_IMPLIED_ANDS = True
NEW = []


def N(type_, x, row, or_, and_=(), to=(), name=None, era=None, note='', thread='KT', dev=None, leaf=False):
    NEW.append({'type': type_, 'slot': (x if isinstance(x, str) else int(x)), 'y': row, 'or': [or_] if isinstance(or_, str) else list(or_),
                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf, 'era': era,
                'thread': thread, 'name': name, 'note': note})


# ---- Earth -----------------------------------------------------------------------------------------------------------
N('TECH_HZ_EARTHEN_DAMS', 34, 7, 'TECH_HZ_FORTIFICATION', ['TECH_IRRIGATION', 'TECH_MASONRY'],
  [('TECH_CANAL_SYSTEMS', 'c')], name='Earthen Dams', era='ANCIENT',
  note='plan cell (34, free row 7); layout arrow from Fortification; Masonry implied by it')
N('TECH_HZ_DIVERSION_WEIRS', 42, 13, 'TECH_SIEGE_WARFARE', ['TECH_CANAL_SYSTEMS', 'TECH_HZ_EARTHEN_DAMS'],
  [('TECH_MACHINERY', 'a')], name='Diversion Weirs', era='CLASSICAL',
  note='plan column 42; the arrow Siege Warfare -> Machinery runs through (42,13): taken over (Machinery now needs the '
       'weir); Waterwheels already needs Machinery, so its icon would be implied')
N('TECH_HZ_DIKES_AND_SLUICES', 52, 11, 'TECH_OPTICS', ['TECH_ENGINEERING', 'TECH_WINDMILLS'],
  [('TECH_COMMERCIAL_WHALING', 'a'), ('TECH_HZ_FRONTIER_SETTLEMENT', 'c')], name='Dikes and Sluices', era='MEDIEVAL',
  note='plan column 52; every free cell there lies on an arrow: Optics -> Commercial Whaling taken over')
N('TECH_HZ_FLASH_LOCKS', 59, 15, 'TECH_HZ_INGENIOUS_DEVICES', ['TECH_HZ_DIVERSION_WEIRS', 'TECH_ENGINEERING'],
  [('TECH_HZ_CANAL_LOCKS', 'c')], name='Flash Locks', era='MEDIEVAL',
  note='plan cell (54,5) lies on Invention -> Mountaineering; nearest clean cell (59,15)')
N('TECH_HZ_WINDMILL_DRAINAGE', 60, 7, 'TECH_HZ_PLANNED_TOWNS', ['TECH_HZ_DIKES_AND_SLUICES', 'TECH_WINDMILLS'],
  [('TECH_CORPORATION', 'c')], name='Windmill Drainage', era='MEDIEVAL',
  note='plan column 65 (Renaissance) has no usable cell before Corporation (66): clean cell (60,7), last Medieval '
       'column (the first drainage mills are of c. 1408)')
N('TECH_HZ_RIVER_HYDRAULICS', 69, 19, 'TECH_HZ_AIR_PRESSURE', ['TECH_HZ_WINDMILL_DRAINAGE'],
  [('TECH_HZ_ENCLOSED_DOCKS', 'c')], name='River Hydraulics', era='RENAISSANCE',
  note='plan cell (69,19); arrow from Air Pressure, a true predecessor')
N('TECH_HZ_RIVER_REGULATION', 77, 3, 'TECH_HZ_ROYAL_MANUFACTORIES', ['TECH_HZ_RIVER_HYDRAULICS', 'TECH_SURVEYING'],
  [('TECH_HYDROELECTRICITY', 'c')], name='River Regulation', era='RENAISSANCE',
  note='plan cell (77,3); layout arrow from Royal Manufactories')
N('TECH_HZ_STEAM_DREDGING', 81, 19, 'TECH_RAILROAD', ['TECH_STEAM_POWER', 'TECH_HZ_RIVER_REGULATION'],
  [('TECH_REFINING', 'a')], name='Steam Dredging', era='INDUSTRIAL',
  note='plan cell (81,19) lies on Railroad -> Refining: taken over; Civil Engineering would carry 5 AND icons, so '
       'it is reached through Ship Canals instead')
N('TECH_HZ_SHIP_CANALS', 86, 15, 'TECH_IMPERIALISM', ['TECH_CIVIL_ENGINEERING', 'TECH_HZ_STEAM_DREDGING'],
  [('TECH_ARTILLERY', 'a'), ('TECH_FOREIGN_POLICY', 'c')], name='Ship Canals', era='INDUSTRIAL',
  note='plan column 86; every free cell lies on an arrow: Imperialism -> Artillery taken over')
N('TECH_HZ_PERENNIAL_IRRIGATION', 95, 19, 'TECH_HZ_MAIL_ORDER', ['TECH_AGRICULTURAL_ENGINEERING', 'TECH_HZ_RIVER_REGULATION'],
  [('TECH_HZ_NITROGEN_FIXATION', 'c')], name='Perennial Irrigation', era='INDUSTRIAL',
  note='plan column 91 has no usable cell: clean cell (95,19); straight layout arrow from Mail Order')
N('TECH_HZ_SOIL_MECHANICS', 101, 11, 'TECH_MECHANIZED_WARFARE', ['TECH_CIVIL_ENGINEERING', 'TECH_GEOLOGY'],
  [('TECH_ADVANCED_AVIATION', 'a'), ('TECH_HZ_EARTHQUAKE_ENGINEERING', 'c')], name='Soil Mechanics', era='ATOMIC',
  note='plan cell (98,7) lies on Propaganda -> Consumerism; (101,11) on Mechanized Warfare -> Advanced Aviation taken '
       'over (airfield and trafficability soil studies); Highway Systems (101) cannot follow it')
N('TECH_HZ_RIVER_BASIN_PLANNING', 103, 9, 'TECH_FRANCHISES', ['TECH_HYDROELECTRICITY', 'TECH_HZ_PERENNIAL_IRRIGATION'],
  [('TECH_CONGLOMERATES', 'a'), ('TECH_HZ_GREEN_REVOLUTION', 'c')], name='River Basin Planning', era='ATOMIC',
  note='plan column 102: every free cell lies on an arrow; (103,9) on Franchises -> Conglomerates taken over')
N('TECH_HZ_DESERT_RECLAMATION', 108, 5, 'TECH_ECOLOGY', ['TECH_HZ_GREEN_REVOLUTION', 'TECH_HZ_RIVER_BASIN_PLANNING'],
  [('TECH_RECYCLING', 'a')], name='Desert Reclamation', era='ATOMIC',
  note='plan column 108; (108,5) on Ecology -> Recycling taken over; Ecological Engineering then needs it through '
       'Biomaterials (an icon would be implied and give it 5)')
N('TECH_HZ_BUILDING_WITH_NATURE', 117, 19, 'TECH_HZ_MACHINE_TRANSLATION', ['TECH_HZ_COASTAL_ENGINEERING'],
  [('TECH_INDUSTRIAL_ECOLOGY', 'c')], name='Building with Nature', era='ATOMIC',
  note='plan column 126 (Information) has no usable cell: clean cell (117,19), last Atomic columns; Ecological '
       'Engineering (125) can no longer precede it')
# ---- Sol -------------------------------------------------------------------------------------------------------------
N('TECH_HZ_COMPARATIVE_PLANETOLOGY', 117, 13, 'TECH_HZ_DIAMOND_SYNTHESIS', ['TECH_ASTROGEOLOGY', 'TECH_HZ_ATMOSPHERIC_CHEMISTRY'],
  [], name='Comparative Planetology', era='ATOMIC',
  note='plan cell (117,13); Planetary Exploration would carry 5 AND icons: required by Albedo Modification and '
       'Planetary Quarantine instead')
N('TECH_HZ_ALBEDO_MODIFICATION', 118, 13, 'TECH_HZ_COMPARATIVE_PLANETOLOGY', ['TECH_CLIMATE_MODELS'],
  [('TECH_HZ_SOLAR_GEOENGINEERING', 'c')], name='Albedo Modification', era='ATOMIC',
  note='plan column 146 (Nanotech) has no clean cell and its crossed cells would make Skyroads / Quantum Computing / '
       'Ion Beams need it: clean cell (118,13) right of Comparative Planetology (Sagan 1973)')
N('TECH_HZ_PLANETARY_QUARANTINE', 122, 9, 'TECH_PLANETARY_EXPLORATION', ['TECH_ASTROBIOLOGY', 'TECH_HZ_COMPARATIVE_PLANETOLOGY'],
  [('TECH_EXOPLANET_DISCOVERY', 'a'), ('TECH_HZ_SPACE_LAW', 'c')], name='Planetary Quarantine', era='INFORMATION',
  note='plan column 122; (122,9) on Planetary Exploration -> Exoplanet Discovery taken over')
N('TECH_HZ_SUPER_GREENHOUSE_GASES', 159, 13, 'TECH_GAIA_ECOLOGY',
  ['TECH_HZ_ATMOSPHERIC_CHEMISTRY', 'TECH_PLANETARY_MANUFACTURING', 'TECH_HZ_ALBEDO_MODIFICATION'],
  [('TECH_THERMAL_NEGATION', 'a')], name='Super-Greenhouse Gases', era='TRANSHUMAN',
  note='plan column 160: (159,13) on Gaia Ecology -> Thermal Negation taken over; Planetary Climate Engineering then '
       'needs it through Weather Control (its icon would be implied)')
N('TECH_HZ_SOLID_STATE_GREENHOUSE', 162, 19, 'TECH_HZ_REGOLITH_GLASS', ['TECH_HZ_ALBEDO_MODIFICATION'],
  [], name='Solid-State Greenhouse', era='TRANSHUMAN',
  note='plan column 150 (Nanotech) has no usable cell: clean cell (162,19); Ecopoiesis (160) cannot follow it - '
       'required by Soil Genesis')
N('TECH_HZ_SOIL_GENESIS', 163, 13, 'TECH_MOLECULAR_SCANNING',
  ['TECH_HZ_ECOPOIESIS', 'TECH_DESIGNER_MICROBIOLOGY', 'TECH_HZ_SOLID_STATE_GREENHOUSE'],
  [('TECH_EXTRATERRESTRIAL_AGRICULTURE', 'a')], name='Soil Genesis', era='TRANSHUMAN',
  note='plan column 163; (163,13) on Molecular Scanning -> Extraterrestrial Agriculture taken over (the plan\'s '
       'dependent itself)')
N('TECH_HZ_ARTIFICIAL_LUNAR_ATMOSPHERE', 170, 7, 'TECH_LAUNCH_ARCOLOGY', ['TECH_HZ_VOLATILE_IMPORT', 'TECH_PARATERRAFORMING'],
  [('TECH_LUNAR_TERRAFORMING', 'c')], name='Artificial Lunar Atmosphere', era='STELLAR',
  note='plan cell (170,7); layout arrow from Launch Arcology (an arrow from Planetary Terraforming would overlap '
       'another run)')
N('TECH_HZ_ATMOSPHERIC_FREEZE_OUT', 171, 17, 'TECH_HZ_GUIDED_SUCCESSION', ['TECH_HZ_PLANETARY_SUNSHADES'],
  [('TECH_GRAVITY_CONTROL', 'c')], name='Atmospheric Freeze-Out', era='STELLAR',
  note='plan column 172: clean cell (171,17); straight layout arrow from Guided Succession (an arrow from Planetary '
       'Sunshades would overlap another run)')


# ---- round 14 PLAN CHECK (content\r14\plan\_work): the 26 threads' rows are added as if they were more round-12 rows
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', '..')))
import r14_rows as _r14
_r14.add(N, COLUMNS)
