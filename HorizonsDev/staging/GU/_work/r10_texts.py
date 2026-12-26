# -*- coding: utf-8 -*-
"""Round 10 "Strata" - THE table of every player-facing text written by r10-wr-text (batches GE texts, GU, GK).

Read by  staging/GE/_work/gen_ge.py   (the DLL's own keys -> Horizons_GE_CIV4GameText.xml)
         staging/GU/_work/gen_gu.py   (help texts that are not the DLL's -> Horizons_GU_CIV4GameText.xml)
         staging/GU/_work/apply_core_patch_gu.py  (the one core text line: "leave old improvements" help)
         staging/GK/_work/gen_gk.py   (the guide pages "Strata 1 ..." and the hints)
Edit the words HERE and re-run the generators; never edit the staged XML by hand.

Conventions: %s1_ImpName etc. are the engine's arguments (only in DLL keys - a guide page may not hold a percent
sign); [COLOR_WARNING_TEXT] ... [COLOR_REVERT] = the red the live "Will destroy" line uses; ASCII only (the writers
escape anything else); "main improvement" = the DLL's primary layer, "complementary" = layers 1 and 2.
"""

# ------------------------------------------------------------------------------------------------ GE: keys the DLL asks
# (key, English, where it shows, DLL site) - the site column feeds TEXT_AUDIT.md
GE = [
    ('TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS',
     'Map - Several Improvements per Tile',
     'game set-up screen, option list (last option); Custom Game', 'core1 XML CIV4GameOptionInfos.xml Description'),
    ('TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS_HELP',
     'A tile holds one main improvement - a farm, a mine, a town - and up to two complementary improvements beside '
     'it, such as a wind turbine, a watchtower or solar panels. Everything on the tile adds up.[NEWLINE]Some uses of the '
     'land cannot share a tile: solar panels cover the ground, so they are never laid on cropland, pasture or '
     'woodland. A complementary improvement that does not fit is not built; a main improvement built over '
     'complementary ones that refuse it destroys them.[NEWLINE]With the option off every improvement replaces what '
     'stood on the tile, as before. A game saved before this option existed goes on with it off.',
     'game set-up screen, hover over the option', 'core1 XML CIV4GameOptionInfos.xml Help'),
    ('TXT_KEY_STRATA_PLOT_COMPLEMENTARY',
     '%s1_ImpName (complementary)',
     'tile hover: one line per known complementary improvement, under the main improvement; an upgrade countdown may follow',
     'core2 T2 (CvGameTextMgr::setPlotHelp)'),
    ('TXT_KEY_STRATA_HELP_COMPLEMENTARY',
     'Complementary: stands beside the main improvement of its tile and keeps it. A tile has room for two '
     'complementary improvements of different families; a better one of the same family replaces this one.',
     'Civilopedia page and hover of a complementary improvement (option on)', 'core2 T8 (setImprovementHelp)'),
    ('TXT_KEY_STRATA_HELP_COMPLEMENTARY_OPTION_OFF',
     'Complementary when the game option Several Improvements per Tile is on. In this game it replaces the '
     "tile's improvement like any other.",
     'Civilopedia page and hover of a complementary improvement (option off)', 'core2 T8'),
    ('TXT_KEY_STRATA_HELP_LAND_USE',
     'Land use: %s1',
     'Civilopedia page and hover of an improvement that carries a land-use mark (comma list of mark names)', 'core2 T8'),
    ('TXT_KEY_STRATA_HELP_REFUSES',
     'Cannot share a tile with: %s1',
     'Civilopedia page and hover of an improvement that refuses marks (comma list of mark names)', 'core2 T8'),
    ('TXT_KEY_STRATA_ACTION_KEEPS',
     'Keeps the %s1_ImpName',
     'worker build button help: one line per improvement on the tile that stays', 'core2 T12 (CvDLLWidgetData build help)'),
    ('TXT_KEY_STRATA_ACTION_REPLACES',
     'Replaces the %s1_ImpName (same family)',
     'worker build button help: the older family member a complementary build replaces', 'core2 T12'),
    ('TXT_KEY_STRATA_ACTION_DOWNGRADE',
     '[COLOR_WARNING_TEXT]Cannot be built: the %s1_ImpName here is a better member of the same family[COLOR_REVERT]',
     'worker build button help, red (refusal 2: a lower rung over a higher one)', 'core2 T12'),
    ('TXT_KEY_STRATA_ACTION_NO_ROOM',
     '[COLOR_WARNING_TEXT]Cannot be built: both complementary places on this tile are taken[COLOR_REVERT]',
     'worker build button help, red (refusal 3)', 'core2 T12'),
    ('TXT_KEY_STRATA_ACTION_LAND_USE',
     '[COLOR_WARNING_TEXT]Cannot be built: it cannot share the tile with the %s1_ImpName[COLOR_REVERT]',
     'worker build button help, red (refusal 4: a land-use conflict; %s1 = the improvement in the way)', 'core2 T12'),
    ('TXT_KEY_STRATA_ACTION_FEATURE_NEEDED',
     '[COLOR_WARNING_TEXT]Cannot be built: it would clear the %s2_FeatureName that the %s1_ImpName needs[COLOR_REVERT]',
     'worker build button help, red (decision 11 Q4 + decision 24 item 2; %s1 = the improvement that needs the feature, '
     'the main one too since rc2; %s2 = the feature)', 'core2 T12 (rc2)'),
    ('TXT_KEY_STRATA_UPGRADE_WAITS',
     '[COLOR_WARNING_TEXT]Will not grow into the %s1_ImpName while the %s2_ImpName is here: they cannot share a tile'
     '[COLOR_REVERT]',
     "tile hover, under the main improvement's upgrade line, when that upgrade waits (decision 22 D2; %s1 = the "
     'upgrade, %s2 = the complementary improvement in the way)', 'core2 T2 (rc2)'),
]
# the 16 mark names; the DLL builds the key as "TXT_KEY_" + the mark name (core2 T8, core1 s_aszLandUseMarkNames)
MARKS = [
    ('LANDUSE_CROPLAND', 'cropland'),
    ('LANDUSE_PASTURE', 'pasture'),
    ('LANDUSE_WOODLAND', 'woodland'),
    ('LANDUSE_PRESERVE', 'nature preserve'),
    ('LANDUSE_SOLAR', 'solar cover'),
    ('LANDUSE_WIND', 'wind power'),
    ('LANDUSE_WIND_SEA', 'offshore wind'),
    ('LANDUSE_WATERWORKS', 'waterworks'),
    ('LANDUSE_MINING', 'mining'),
    ('LANDUSE_INDUSTRY', 'industry'),
    ('LANDUSE_SETTLEMENT', 'settlement'),
    ('LANDUSE_MILITARY', 'military works'),
    ('LANDUSE_WATER_SURFACE', 'water surface'),
    ('LANDUSE_SEABED', 'seabed'),
    ('LANDUSE_AIRSPACE', 'airspace'),
    ('LANDUSE_SPACE_COLLECTOR', 'space collector'),
]
MARK_NAME = dict(MARKS)

# ------------------------------------------------------------------------------------------------ GU
# The "leave old improvements" help (decision 11 Q3). LIVE key in Assets/XML/GameText/Global_CIV4GameText.xml; the
# pack has never defined a core key twice (0 duplicate tags in the whole mod, 2026-11-16), and which definition the exe
# keeps is unchecked, so the English line is changed in place by apply_core_patch_gu.py (byte-exact revert).
LEAVE_OLD_KEY = 'TXT_KEY_PLAYER_OPTION_WORKERS_LEAVE_OLD_IMPS_HELP'
LEAVE_OLD_LIVE = 'Automated workers will not change previously built improvements'
LEAVE_OLD_NEW = ('Automated workers will not change previously built improvements. Where a tile has a free '
                 'complementary place they may still add a complementary improvement beside what stands there (a '
                 'windmill beside a farm), but they never replace an improvement, not even with a better one of '
                 'its family, and never destroy one.')
# Every live English line the core patch changes: (file under Assets/XML/GameText, key, live English, new English).
# Ruling 2026-11-17 (coordinator): IMPROVEMENT_MODERN_WINDMILL is the "Wind Turbine" in the whole round, so its live
# name and its build's name change; its Civilopedia page is the Windmill's shared TXT_KEY_IMPROVEMENT_WINDMILL_PEDIA
# (no "Modern Windmill" in it). No other live English line names the "Modern Windmill" (grep 2026-11-17).
# display names the round's core edits change (gen_gk.py uses them instead of the live names)
RENAMED = {'IMPROVEMENT_MODERN_WINDMILL': 'Wind Turbine'}
CORE_EDITS = [
    ('Global_CIV4GameText.xml', LEAVE_OLD_KEY, LEAVE_OLD_LIVE, LEAVE_OLD_NEW),
    ('Improvements_CIV4GameText.xml', 'TXT_KEY_IMPROVEMENT_MODERNWINDMILL', 'Modern Windmill', 'Wind Turbine'),
    ('Build_CIV4GameText.xml', 'TXT_KEY_BUILD_MODERN_WINDMILL', 'Build [LINK=IMPROVEMENT_MODERN_WINDMILL]Modern '
     'Windmill[\\LINK]', 'Build [LINK=IMPROVEMENT_MODERN_WINDMILL]Wind Turbine[\\LINK]'),
]

# texts of live Types that the round changes. The live Solar Panels pedia is a core key
# (Assets/XML/GameText/Improvements_CIV4GameText.xml 1972); instead of changing it, GU defines a NEW key and batch GS's
# full entry of IMPROVEMENT_SOLAR_PANELS should point its <Civilopedia> at it (patch note for gen_gs.py).
GU = [
    ('TXT_KEY_IMPROVEMENT_HZ_SOLAR_PANELS_PEDIA',
     'Modern solar panel stations are being built now in desert areas, away from potentially crippling weather. '
     'These "solar farms" can be used to generate electricity, purify water, run a factory, or produce fuel.'
     '[NEWLINE][NEWLINE]Panels blanket the ground they stand on: nothing grows under them, so they are never laid on '
     'cropland, pasture, woodland or a nature preserve. They share a tile with a mine, a quarry, a town, a vertical '
     'farm or a wind turbine. On a worked tile they grow into a Photovoltaic Park and later a Tandem-Cell Solar Park once '
     'the technology is known; elsewhere a worker builds the better park over them.',
     'Civilopedia page of Solar Panels (needs GS to point Civilopedia here)', 'GS full entry of IMPROVEMENT_SOLAR_PANELS'),
]

# ------------------------------------------------------------------------------------------------ GK: the guide
TITLE = 'Strata'
# Page 1 is hand-written; {{L:TYPE}} = a link with the Type's display name, {{L:TYPE|label}} = with a label,
# {{P:KEY}} = a link to page KEY ("Strata n"). gen_gk.py resolves every Type and stops on an unknown one.
B, NL, P, BU = '[BOLD]', '[NEWLINE]', '[PARAGRAPH:2]', '[NEWLINE][ICON_BULLET]'
EB = '[\\BOLD]'
RED, REV = '[COLOR_WARNING_TEXT]', '[COLOR_REVERT]'
SHARING_TITLE = 'Sharing a tile'
SHARING = (
    'With the game option ' + B + 'Map - Several Improvements per Tile' + EB + ' (on unless you switch it off) a '
    'tile holds more than one improvement.' + P +
    B + 'Main and complementary' + EB + NL +
    'A tile has one place for a ' + B + 'main improvement' + EB + ' - a farm, a mine, a town, a fort, a lumber '
    'camp - and two places for ' + B + 'complementary improvements' + EB + ': works that stand beside the main one '
    'and keep it, such as a windmill, a watermill, a watchtower, a well or solar panels. The Civilopedia page of '
    'every complementary improvement says "Complementary". One can also stand on a tile without a main '
    'improvement.' + NL +
    'Everything on the tile adds up: food, production, commerce, health, culture and defence. Sight does not add '
    'up: a unit on the tile sees as far as the best tower there lets it. A resource is connected once, by whichever '
    'improvement on the tile can connect it.' + P +
    B + 'Families' + EB + NL +
    'Improvements that grow into one another are one family: {{L:IMPROVEMENT_WINDMILL}} and '
    '{{L:IMPROVEMENT_MODERN_WINDMILL}}; {{L:IMPROVEMENT_SOLAR_PANELS}}, {{L:IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK}} and '
    '{{L:IMPROVEMENT_HZ_TANDEM_SOLAR_PARK}}; {{L:IMPROVEMENT_HZ_HEDGEROWS}} and {{L:IMPROVEMENT_HZ_SHELTERBELT}}. '
    'The two complementary places hold two different families. A better member replaces the older one in its '
    'place: by itself on a worked tile once its technology is known, or at once when a worker builds it there. A '
    'worse member is never built over a better one.' + P +
    B + 'Land use: what refuses what' + EB + NL +
    'Some works use the ground in ways that exclude each other. An improvement may count as a land use - '
    'cropland, woodland, mining and so on - and may refuse others; its Civilopedia page lists both ("Land use", '
    '"Cannot share a tile with"). The rules you will meet most:' +
    BU + B + 'Solar panels blanket the ground.' + EB + ' Nothing grows under them, so they are never laid on '
    'cropland (farms, orchards, plantations, terraces, pivot irrigation), on pasture and herds, on woodland '
    '(lumber camps, managed forests, hedgerows) or in a nature preserve. A mine, a quarry, a well, a workshop, a '
    'town, a wind turbine or a vertical farm leaves the sunlight to them, and shares the tile. A '
    '{{L:IMPROVEMENT_HZ_SOLAR_FUEL_ARRAY}} is itself a blanket of collectors: it does not share a tile with solar '
    'panels.' +
    BU + B + 'Windmills and wind turbines refuse nothing.' + EB + ' They stand in a farm field and beside solar panels; only a '
    '{{L:IMPROVEMENT_HZ_SHELTERBELT}} refuses them, because its trees would take their wind.' +
    BU + 'A {{L:IMPROVEMENT_HZ_RECTENNA_FIELD}} lets light and rain through to the crop below: it is the energy '
    'layer of cropland and pasture, and refuses solar panels and woodland.' +
    BU + 'Mines, quarries and industry keep bee yards, shrines, inns, hedges and terraces off their tile.' + NL +
    '{{P:SHARES}} lists every improvement with its land use.' + P +
    B + 'Building over what is there' + EB + NL +
    'The help of a build button says what will happen:' +
    BU + '"Keeps the ..." - an improvement that stays.' +
    BU + '"Replaces the ... (same family)" - the older family member that goes.' +
    BU + RED + '"Will destroy the ..."' + REV + ' - a new MAIN improvement destroys the main one it replaces and '
    'every complementary improvement that refuses it: a farm built on a tile with solar panels destroys the '
    'panels. That is also the way to clear a tile; there is no order to remove an improvement.' +
    BU + RED + '"Cannot be built ..."' + REV + ' - a complementary build that does not fit, and why: both '
    'complementary places are taken, a better member of its family is already there, it cannot share the tile '
    'with an improvement there, or it would clear a forest (or another feature) that an improvement staying on '
    'the tile needs. A windmill is refused on a forested hill whose {{L:IMPROVEMENT_LUMBERJACK}} needs the trees; '
    'an {{L:IMPROVEMENT_HZ_AIRBORNE_WIND}} clears nothing and can stand there.' + NL +
    'A complementary build that must clear the ground first, such as solar panels on a forest tile, clears it as '
    'part of the work (it takes longer), unless an improvement staying on the tile needs the forest.' + P +
    B + 'Upgrades that wait' + EB + NL +
    'An improvement that would grow into something its neighbour refuses waits, and the tile\'s help says why. '
    '{{L:IMPROVEMENT_HZ_HEDGEROWS}} do not become a Shelterbelt while a windmill or a wind turbine stands on their tile; a main '
    'improvement whose upgrade would destroy a complementary one keeps its form while that one is there.' + P +
    B + 'Pillage' + EB + NL +
    'Pillage hits the newest complementary improvement first and, as pillage does to any improvement, '
    'downgrades it one step along its pillage chain: a Stone Watchtower becomes a Wooden Watchtower, a '
    'Shelterbelt falls back to Hedgerows. Only the last step removes it. Then comes the other complementary one, '
    'then the main improvement, then the road. You may pillage your own tile to take a complementary improvement '
    'down or off.' + P +
    B + 'Your workers, automated workers and the AI' + EB +
    BU + 'Automated workers and AI workers add complementary improvements in free places beside what is there, '
    'and judge them by what they add: a windmill on a worked farm is worth the windmill.' +
    BU + 'They never destroy a complementary improvement to build a main one. Only your own order does that.' +
    BU + 'With "Automated Workers Leave Old Improvements" they still fill free places, but never replace an '
    'improvement, not even with a better member of its family.' +
    BU + 'With "Automated Workers Leave Forests" they do not clear a wooded tile for solar panels.' +
    BU + 'The AI builds no watchtowers.' + P +
    B + 'Mills from the early ages' + EB + NL +
    'The {{L:IMPROVEMENT_WATERMILL}} ({{L:TECH_WATERWHEELS}}, Classical era) on a river and the '
    '{{L:IMPROVEMENT_WINDMILL}} ({{L:TECH_WINDMILLS}}, Medieval era) on a hill now add to the farm, pasture or mine '
    'on their tile instead of replacing it. Before them come the {{L:IMPROVEMENT_HZ_APIARY}}, the '
    '{{L:IMPROVEMENT_HZ_WAYSIDE_SHRINE}} and {{L:IMPROVEMENT_HZ_TERRACES}} of the Ancient era.' + P +
    B + 'Games saved before this round' + EB + NL +
    'A game saved before the option existed goes on with it off: there every improvement replaces the one before '
    'it, as it always did.'
)

# intros of the generated pages (gen_gk.py adds the lists)
INTRO = {
    'SHARES': ('Every improvement that is complementary, and every improvement that carries or refuses a land use, '
               'read from the game files of this round. Two improvements cannot share a tile when one of them '
               'refuses a land use the other one counts as. Improvements not named here count as no land use and '
               'refuse none.'),
    'ENERGY': ('Complementary improvements that make energy - production and commerce - beside the main '
               'improvement. "Built" is what an improvement gives when it is new, "at best" with every technology '
               'that improves it. Solar panels give about twice a wind turbine when they arrive and about three '
               'times at the top of their ladder; in return they cover the ground.'),
    'LAND': ('Complementary works of field, road and border, from the Ancient era to the Nanotech era.'),
    'WATER_SPACE': ('Complementary works for water tiles and for open space.'),
}
# which page a staged complementary Type goes to (by mark or by batch); the rest of GL -> LAND
# Numbers that changed by a ruling before the table row was changed: gen_gk.py shows these and accepts the table /
# staged XML at either the old or the new value, and says when the override can go (both equal it).
# Decision 38 (M1: London +88.7 percent production > +50): the prepared cut of the top rung.
# (decision 38's Tandem cut is in the table and GS since 2026-11-17 08:25: no override left)
YIELD_OVERRIDE = {}
ENERGY_TYPES = ('IMPROVEMENT_SOLAR_PANELS', 'IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK', 'IMPROVEMENT_HZ_TANDEM_SOLAR_PARK',
                'IMPROVEMENT_HZ_AIRBORNE_WIND', 'IMPROVEMENT_HZ_RECTENNA_FIELD', 'IMPROVEMENT_COLONY_SOLAR_ARRAY')

# live improvements that become complementary with their numbers unchanged: one closing line per page
# (gen_gk.py stops if a complementary Type of the staged XML is in none of the pages)
LIVE_ON_PAGE = {
    'ENERGY': ('IMPROVEMENT_WINDMILL', 'IMPROVEMENT_MODERN_WINDMILL', 'IMPROVEMENT_WATERMILL', 'IMPROVEMENT_HYDRO_DAM',
               'IMPROVEMENT_SEA_MILL', 'IMPROVEMENT_HZ_TIDE_MILL', 'IMPROVEMENT_TIDAL_HARNESS'),
    'LAND': ('IMPROVEMENT_WOODEN_WATCHTOWER', 'IMPROVEMENT_STONE_WATCHTOWER', 'IMPROVEMENT_STEEL_WATCHTOWER',
             'IMPROVEMENT_RADAR_TOWER', 'IMPROVEMENT_RADIO_TOWER', 'IMPROVEMENT_GROUNDWATER_WELL',
             'IMPROVEMENT_ARCHEOLOGICAL_SITE', 'IMPROVEMENT_FOSSIL_DIG_SITE'),
    'WATER_SPACE': ('IMPROVEMENT_AQUATIC_ANTI_AIR_DEFENSE', 'IMPROVEMENT_SPACE_SOLAR_ARRAY',
                    'IMPROVEMENT_SOLAR_CONCENTRATOR', 'IMPROVEMENT_HZ_MIRROR_SWARM', 'IMPROVEMENT_LISTENING_NODE'),
}
LIVE_LINE = {
    'ENERGY': 'Complementary now, with their numbers as before: %s. A tile holds one of each family, so a wind turbine '
              'and solar panels together are the usual pair.',
    'LAND': 'Complementary now, with their numbers as before: %s.',
    'WATER_SPACE': 'Complementary now, with their numbers as before: %s. The three collectors of open space refuse '
                   'each other, so a habitat tile takes one of them; the Listening Node, which no worker could '
                   'build before, can now be built by the three space workers.',
}

HINTS = [
    'A windmill or a watermill no longer replaces the farm on its tile: complementary improvements stand beside '
    'the main one, and everything on the tile adds up.',
    'Solar panels give far more than a wind turbine but blanket the ground: no crops, pasture or woodland under them. '
    'Mines, towns, wind turbines and vertical farms share a tile with them.',
    'A Qanat carries irrigation through dry hills, a town or a mine; Terraces carry it across a hill. Farms beyond '
    'them can then be watered.',
    'A Pumpjack connects oil or natural gas without removing the farm or town above it.',
    'Hedgerows and Shelterbelts keep a tile green: solar panels will not be laid on a hedged tile.',
    'Pillaging your own tile removes its newest complementary improvement first.',
    'The Civilopedia pages "Strata" explain how improvements share a tile.',
]
