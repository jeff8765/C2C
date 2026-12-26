# -*- coding: utf-8 -*-
"""Batch NT (round 8 "Crescendo"): tradition promotions and the destinies' veteran lines.

    python gen_nt.py

ONE table (this file) holds every name, number and text; it writes
  Modules/Horizons/Horizons_NT_CIV4PromotionLineInfos.xml   5 lines PROMOTIONLINE_HZ_VETERAN_<DESTINY>
  Modules/Horizons/Horizons_NT_CIV4PromotionInfos.xml       20 PROMOTION_HZ_TRADITION_<THREAD> + 15 veteran ranks
  XML/GameText/Modules/Horizons/Horizons_NT_CIV4GameText.xml
  traditions_NT.tsv (for the thread authors), art_NT.tsv
Never hand-edit the outputs. Tag order follows the PromotionInfo / PromotionLineInfo sequence of
Assets/XML/Schema/C2C_CIV4UnitSchema.xml (read at run time).
"""
import os, re, io, sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)                       # HZ\staging\NT
HZ = os.path.dirname(os.path.dirname(B))
MOD = os.path.dirname(HZ)
SCHEMA = os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml')

# Traditions are capstone-only: TECH_DUMMY blocks picking them with experience (CvUnit::canAcquirePromotion 19470,
# isPromotionValid 19681 check the tech only when NOT free), the capstone's free grant skips the tech. Mod idiom:
# PROMOTION_ARCHER_TRADITION, PROMOTION_TATTOO, PROMOTION_WEATHER_FORECAST_*. See capstone_tag_NT.md.
TRADITION_TECH = 'TECH_DUMMY'

# Round-8 technologies of the draft (content/r8/TECH_DRAFT_R8.tsv, Types final). If the architect drops or renames
# one, set USE_R8_TECHS = False (every rank then uses its live fallback) or fix the name here.
USE_R8_TECHS = True

FOOT = ['MELEE', 'ARCHER', 'THROWING', 'GUN']
FOOT_MOUNTED = FOOT[:3] + ['MOUNTED', 'GUN']
SHIPS = ['WOODEN_SHIPS', 'STEAM_SHIPS', 'DIESEL_SHIPS', 'NUCLEAR_SHIPS', 'SUBMARINE']
LAND_MIL = FOOT_MOUNTED + ['SIEGE', 'WHEELED', 'TRACKED']
AIR = ['EARLY_FIGHTERS', 'EARLY_BOMBERS', 'JET_FIGHTERS', 'BOMBERS', 'SUPERSONIC_PLANES', 'STEALTH', 'AIR_RECON',
       'ORBITAL_AIRCRAFT']
FORESTS = ['FEATURE_FOREST', 'FEATURE_JUNGLE', 'FEATURE_BAMBOO', 'FEATURE_FOREST_ANCIENT', 'FEATURE_FOREST_YOUNG',
           'FEATURE_FOREST_BURNT']          # as PROMOTION_WOODSMAN1
SEAS = ['TERRAIN_COAST', 'TERRAIN_OCEAN', 'TERRAIN_COAST_TROPICAL', 'TERRAIN_COAST_POLAR', 'TERRAIN_OCEAN_TROPICAL',
        'TERRAIN_OCEAN_POLAR']             # as PROMOTION_WEATHER_FORECAST_NAVAL

# ------------------------------------------------------------------------------------------------------------------
# 1. Traditions: thread, batch, combats, effects (tag -> value; lists for the compound tags), effect in words,
#    pedia text, art brief
# ------------------------------------------------------------------------------------------------------------------
TRADITIONS = [
    dict(thread='ARENA', batch='CA', combats=FOOT_MOUNTED, fx={'iCombatPercent': 5},
         words='+5 percent strength: soldiers raised with games and drill are fitter (foot and mounted)',
         pedia='Sport and soldiering have long shared their training grounds. Pierre de Coubertin, who founded the International Olympic Committee on 23 June 1894 with Demetrios Vikelas as its first president, took much of his ideal from the sporting life of the English public schools, where games were meant to build fitness and character together. A city that keeps the great institution of sport raises fitter soldiers. Foot and mounted units trained in that city receive this tradition.',
         art='A gold laurel wreath around a pair of crossed running spikes; deep red ground'),
    dict(thread='BRUSH', batch='CB', combats=['RECON', 'EXPLORER', 'HUNTER', 'AIR_RECON', 'BALLOON'],
         fx={'iVisibilityChange': 1},
         words='+1 sight range: scouts trained in topographic sketching see and record more ground (recon, explorers, hunters, air recon, balloons)',
         pedia='Before photography, an officer who could draw could bring the ground itself back to his commander. The United States Military Academy at West Point taught its cadets topographical drawing: Seth Eastman\'s treatise on the subject, published in 1836, became the academy\'s textbook, and Robert Walter Weir taught drawing there from 1834 to 1876, among his pupils the young James McNeill Whistler. Scouts schooled in a city of painters see more and record what they see. Recon units, explorers, hunters, air reconnaissance and balloons trained in the city that holds the crowning institution of the visual arts receive this tradition.',
         art='A pencil crossed over a small folded map with contour lines; pale ochre ground'),
    dict(thread='STAGE', batch='CS', combats=['ENTERTAINER'], fx={'iCelebrityHappy': 1},
         words='+1 happiness in the city where the unit stands: performers schooled in a great theatre draw a crowd (entertainers, bards, the pack\'s troupes)',
         pedia='The Comedie-Francaise was founded on 8 August 1680, when Louis XIV ordered two Paris companies to merge: the troupe of the Hotel de Bourgogne and the troupe of the Guenegaud theatre, which had been formed from Moliere\'s company after his death. It is the oldest theatre company still playing. Performers schooled in such a house carry its craft wherever they go, and a town fills its squares to see them. Entertainers trained in the city that holds the crowning institution of the theatre receive this tradition.',
         art='A gold theatre mask, smiling, before a red curtain drawn aside'),
    dict(thread='TALE', batch='CT', combats=FOOT_MOUNTED + ['SIEGE'] + SHIPS, fx={'iExperiencePercent': 10},
         words='+10 percent experience gained: officers who read the histories of earlier wars learn faster from their own (land and sea military)',
         pedia='Soldiers have always learned from the stories of earlier wars. Napoleon\'s military maxims close with the advice to read again and again the campaigns of Alexander, Hannibal, Caesar, Gustavus Adolphus, Turenne, Eugene and Frederick, which he held to be the only way to master the art of war. Where a civilization keeps its great school of letters, its officers grow up on such histories and learn faster from their own battles. Land and sea military units trained in that city receive this tradition.',
         art='An open book with a small sword laid across its pages; dark green ground'),
    dict(thread='INN', batch='CI', combats=FOOT_MOUNTED + ['TRADE', 'SETTLER'], fx={'iFriendlyHealChange': 10},
         words='+10 healing per turn in friendly territory: billets, inns and hostels along the road (foot, mounted, caravans, settlers)',
         pedia='Herodotus describes the road the Persian kings kept from Sardis to Susa: along it stood royal stages with good resting-places, one hundred and eleven in all, and a traveller on foot needed ninety days for the whole journey. Armies, traders and settlers have always gone farther and arrived in better shape where the road offered shelter and a meal. Foot and mounted units, caravans and settlers trained in the city that holds the crowning institution of hospitality receive this tradition.',
         art='A hanging inn sign with a golden bed and a steaming bowl; warm brown ground'),
    dict(thread='LENS', batch='CL', combats=SHIPS + ['SIEGE', 'ROCKET_LAUNCHER'], fx={'iVisibilityChange': 1},
         words='+1 sight range: telescopes and rangefinders (ships, artillery)',
         pedia='On 25 August 1609 Galileo Galilei showed the lawmakers of Venice a telescope that magnified eight or nine times. For a sea power its value was plain: a lookout could see a sail long before he could be seen. Telescopes, and later the rangefinders of gunners and navies, made seeing farther a matter of glass and skill. Ships and artillery trained in the city that holds the crowning institution of optics receive this tradition.',
         art='A brass telescope pointing up and right, a white star of light at its lens; night blue ground'),
    dict(thread='FLASK', batch='CF', combats=['SIEGE', 'ROCKET_LAUNCHER'], fx={'iCollateralDamageChange': 10},
         words='+10 percent collateral damage: better propellants and fillings (siege, rocket artillery)',
         pedia='In 1884 the French chemist Paul Vieille made Poudre B, the first practical smokeless powder; from 1886 it loaded the cartridges of the Lebel rifle. It was far more powerful than black powder and left no cloud of smoke to hide the target, and chemistry has set the reach and force of guns and shells ever since. Siege units and rocket artillery trained in the city that holds the crowning institution of chemistry receive this tradition.',
         art='A glass flask with a bright orange flame rising from its neck; dark grey ground'),
    dict(thread='MINE', batch='CM', combats=['SIEGE', 'COMBAT_WORKER', 'WORKER'],
         fx={'iCityAttack': 10, 'iHillsWorkModifier': 25},
         words='+10 percent city attack (sapping and mining under walls: siege, combat engineers); +25 percent work rate on hills (workers)',
         pedia='At ten past three in the morning of 7 June 1917 nineteen mines exploded beneath the German front line on the Messines Ridge in Flanders. Canadian, Australian, New Zealand and British miners had laid them at the end of tunnels dug through a layer of blue clay up to 37 metres below the surface. Miners have served armies since the first sieges, digging under walls that could not be stormed. Siege units and combat engineers trained in the city that holds the crowning institution of mining attack cities better, and its workers work hill country faster.',
         art='A crossed pick and shovel over a small black mine-shaft head frame; earth brown ground'),
    dict(thread='WHEEL', batch='CW', combats=['WHEELED', 'TRACKED', 'TRADE'], fx={'bEnemyRoute': 1},
         words='may use enemy roads and railways: drivers trained on every kind of road (wheeled, tracked, caravans and supply)',
         pedia='From 25 August to 16 November 1944 the Red Ball Express, a convoy system of the United States Army, kept the Allied armies in France supplied by road; at its height it ran 5,958 vehicles and carried up to 12,500 tons of supplies a day toward the front. Drivers who know every kind of road keep an army moving on any of them, the enemy\'s included. Wheeled and tracked units and caravans trained in the city that holds the crowning institution of land transport receive this tradition.',
         art='A spoked wheel over a straight road running to the horizon; olive green ground'),
    dict(thread='WING', batch='CV', combats=AIR, fx={'iEvasionChange': 5},
         words='+5 percent chance to evade interception: airmanship (aircraft)',
         pedia='The Central Flying School opened at Upavon in Wiltshire on 12 May 1912 to train pilots for Britain\'s new military air service; it is the oldest flying training school still in existence. Airmanship taught there and in the schools that followed it is what brings an aircraft home through hostile skies. Aircraft trained in the city that holds the crowning institution of flight receive this tradition.',
         art='A pair of silver pilot\'s wings spread wide around a small blue roundel; sky blue ground'),
    dict(thread='SEAL', batch='CD', combats=LAND_MIL, fx={'iUpkeepModifier': -10},
         words='-10 percent unit upkeep: muster rolls and pay offices kept in order (land military)',
         pedia='On an 18 May, probably in the 90s AD, the prefect Iulius Verecundus had a strength report of the First Cohort of Tungrians written at Vindolanda in northern Britain: 752 men including 6 centurions, 456 absent (337 of them at Corbridge), 296 present, of whom 31 were sick, wounded or suffering from inflamed eyes. Armies that know exactly who serves where waste less on pay and stores. Land military units trained in the city that holds the crowning institution of government receive this tradition.',
         art='A red wax seal stamped on the corner of a ruled roll of names; parchment ground'),
    dict(thread='SHADOW', batch='CH', combats=['SPY', 'RECON', 'EXPLORER', 'STRIKE_TEAM'],
         fx={'iEvasionChange': 10, 'iWithdrawalChange': 10},
         words='spies: 10 points less chance of being caught on a mission (evasion lowers CvUnit::getSpyInterceptPercent); recon and strike teams: +10 percent withdrawal',
         pedia='Francis Walsingham, principal secretary to Elizabeth I of England from 1573 until his death in 1590, kept agents across Europe and a staff at home that included the decipherer Thomas Phelippes and Arthur Gregory, who could open and reseal letters without trace. In 1586 they read the secret letters that drew Mary, Queen of Scots, into the Babington Plot. Agents trained in such a service are hard to catch. Spies, recon units and strike teams trained in the city that holds the crowning institution of intelligence receive this tradition.',
         art='A black half-mask over a sealed letter with a broken red seal; charcoal ground'),
    dict(thread='WALL', batch='CR', combats=FOOT + ['SIEGE_DEFENSIVE'], fx={'iCityDefense': 10},
         words='+10 percent city defence: garrisons that know their walls (foot defenders, defensive siege)',
         pedia='From 18 May to 8 September 1565 the Knights Hospitaller under their Grand Master Jean Parisot de Valette held Malta against an Ottoman army. The defenders knew their works: Maltese masons had hidden guns inside the walls behind intact outer stone, and engineers tunnelled through the rubble to destroy the attackers\' siege engines. The Ottomans sailed away having lost perhaps a third of their men. Foot units and defensive siege units trained in the city that holds the crowning institution of fortification receive this tradition.',
         art='A grey stone bastion seen from above, its arrowhead point toward the viewer; stone grey ground'),
    dict(thread='BELL', batch='CU', combats=['HEALTH_CARE', 'LAW_ENFORCEMENT'],
         fx={'iSameTileHealChange': 5, 'iInvestigationChange': 10},
         words='healers: +5 healing for units on the same tile; police: +10 investigation (healers and police)',
         pedia='Two institutions of 19th-century London set a pattern for public safety: the Metropolitan Police, created by the Act that Robert Peel carried through Parliament in June 1829, and the Nightingale Training School for nurses, which opened at St Thomas\' Hospital on 9 July 1860. Both trained ordinary people to a common standard and sent them out to serve the public. Healers trained in the city that holds the crowning institution of public safety tend the units around them better; police trained there investigate better.',
         art='A bronze bell with a small white cross on its waist; deep blue ground'),
    dict(thread='ALTAR', batch='CP', combats=FOOT_MOUNTED, fx={'iVictoryHeal': 10},
         words='10 percent chance to heal after a victory: chaplains and the cure of souls (foot and mounted)',
         pedia='On 29 July 1775 the Continental Congress set the pay of chaplains in its army at twenty dollars a month, the date the United States Army Chaplain Corps counts as its founding; clergy had served with colonial militias before then. Armies of many faiths have kept such chaplains to care for soldiers in body and spirit, above all after a battle. Foot and mounted units trained in the city that holds the crowning institution of religious thought receive this tradition.',
         art='A small white lamp with a steady flame over an open hand; deep purple ground'),
    dict(thread='BEAST', batch='CZ', combats=['MOUNTED', 'HUNTER', 'RECON', 'EXPLORER'],
         fx={'UnitCombatMods': [('UNITCOMBAT_ANIMAL', 15)]},
         words='+15 percent strength against animals: people who live with animals know them (mounted, hunters, recon, explorers)',
         pedia='Xenophon, the Athenian soldier and historian, wrote On Horsemanship in about 355 BC, a treatise on choosing, keeping and riding horses; he advised riders to train by hunting on horseback. People who live and work with animals learn how they move and when they will turn. Mounted units, hunters, recon units and explorers trained in the city that holds the crowning institution of animal husbandry fight better against wild animals.',
         art='A horse\'s head in profile beside a hound\'s head, both facing left; tan ground'),
    dict(thread='GROVE', batch='CG', combats=FOOT + ['RECON', 'HUNTER'],
         fx={'FeatureDefenses': [(f, 10) for f in FORESTS]},
         words='+10 percent defence in forest and jungle: foresters\' woodcraft (foot, recon, hunters)',
         pedia='In November 1740 Frederick II of Prussia raised a mounted detachment of Jaeger, and foot companies followed after 1744. The German states recruited such troops from gamekeepers, huntsmen and foresters, men who knew how to move and shoot in woodland. Foot units, recon units and hunters trained in the city that holds the crowning institution of woods and gardens defend better in forest and jungle.',
         art='A green oak leaf and acorn over a hunting horn; forest green ground'),
    dict(thread='CLOUD', batch='CC', combats=SHIPS,
         fx={'TerrainDefenses': [(t, 10) for t in SEAS]},
         words='+10 percent defence at sea: storm warnings and weather routing (ships)',
         pedia='The loss of the steamship Royal Charter in a great storm off Anglesey in October 1859 moved Robert FitzRoy, then in charge of Britain\'s meteorological office, to forecast the weather. From 1860 storm-warning cones were hoisted at the principal ports when a gale was expected, and from 1861 his daily forecasts appeared in The Times. Ships that sail by such warnings meet fewer storms and fight on better terms. Ships trained in the city that holds the crowning institution of meteorology defend better at sea.',
         art='A black storm cone hoisted on a white signal mast under a grey cloud; sea green ground'),
    dict(thread='HOME', batch='CO', combats=['WORKER', 'SEA_WORKER', 'COMBAT_WORKER'], fx={'iWorkRateModifier': 10},
         words='+10 percent work rate: builders from a city of good houses and services (workers, work boats, engineers)',
         pedia='After the Great Stink of 1858, the summer when the smell of the Thames drove Parliament to act, Joseph Bazalgette\'s main drainage for London was begun in 1859: 82 miles of brick intercepting sewers fed by 1,100 miles of street sewers, opened in 1865 and completed about ten years later. Building and keeping such services trained a generation of engineers and work crews. Workers, work boats and engineers trained in the city that holds the crowning institution of domestic life work faster.',
         art='A small house front with a lit window above a brick sewer arch; warm orange ground'),
    dict(thread='MIND', batch='CN', combats=LAND_MIL, fx={'iCollateralDamageProtection': 10},
         words='+10 percent protection from collateral damage: steadier under bombardment, from the study of combat stress (land military)',
         pedia='The term shell shock was first printed in The Lancet on 13 February 1915, in an article by the British physician and psychologist Charles Myers. Army doctors learned in that war that soldiers broken by bombardment recovered best with rest close to the front and early, plain care. Armies that understand the mind under fire keep their soldiers steadier. Land military units trained in the city that holds the crowning institution of the study of mind suffer less from collateral damage.',
         art='A white profile of a head with a small gold spiral where the mind would be; violet ground'),
]

# ------------------------------------------------------------------------------------------------------------------
# 2. Veteran lines of the destinies' roads: earned by late military units (Nanotech era on, MinEraType) of the
#    home guard and the Fleet of Sol. Ranks: (round-8 tech or None, live fallback, effects, pedia)
# ------------------------------------------------------------------------------------------------------------------
HOME_GUARD = ['ROBOT', 'CLONES', 'HITECH', 'ASSAULT_MECH', 'DREADNOUGHT', 'NANITE', 'TRACKED', 'HOVERCRAFT',
              'ANTIGRAV_CRAFT', 'HELICOPTER', 'GUNSHIP', 'STRIKE_TEAM', 'SIEGE', 'GUN', 'ORBITAL_AIRCRAFT',
              'STEALTH', 'SUPERSONIC_PLANES', 'NUCLEAR_SHIPS', 'SUBMARINE']
FLEET = ['HZ_SPACE_ESCORT', 'HZ_SPACE_CAPITAL', 'HZ_SPACE_CARRIER', 'HZ_SPACE_INFANTRY',      # batch NS
         'EARLY_SPACESHIP', 'NUCLEAR_SPACESHIP', 'ANTIMATTER_SPACESHIP']                        # live primaries
VET_COMBATS = HOME_GUARD + FLEET
VET_NOT_ON = ['PACIFIST', 'HZ_SPACE_CIVIL']
VET_MIN_ERA = 'C2C_ERA_NANOTECH'
ROMAN = ['I', 'II', 'III']

VETERANS = [
    dict(key='SWARM', name='Veteran of the Swarm',
         ranks=[
             ('TECH_HZ_MOLECULAR_MACHINES', 'TECH_NANOTECHNOLOGY', {'iCityDefense': 15},
              'In 1960 the physicist Freeman Dyson argued in the journal Science that a civilization whose need for energy kept growing would at last gather the light of its own star with structures in orbit around it, and that such a civilization might be found by the infrared glow those structures would give off. He later made clear that he meant not a solid shell but a swarm of objects on independent orbits. A civilization that builds such a swarm must guard its foundries and collectors, and its soldiers learn to defend them.'),
             ('TECH_HZ_MERCURY_DISASSEMBLY', 'TECH_PLANETARY_DEFENSES', {'iCityDefense': 15, 'iCollateralDamageProtection': 15},
              'Guards rotate through the foundries and collector stations until every one of them knows each habitat\'s defenses by heart.'),
             (None, 'TECH_STAR_LIFTING', {'iCombatPercent': 10},
              'A veteran of the Swarm has stood watch over the greatest works of the age and fights with the confidence of it.'),
         ],
         art='a ring of small gold hexagons around a bright sun'),
    dict(key='VOYAGE', name='Veteran of the Voyage',
         ranks=[
             ('TECH_HZ_EXO_EARTH_IMAGING', 'TECH_NANOTECHNOLOGY', {'iVisibilityChange': 1},
              'From 1973 to 1978 a team of the British Interplanetary Society led by Alan Bond designed Project Daedalus, an uncrewed probe driven by fusion that would reach about 12 percent of the speed of light and pass Barnard\'s Star, 5.9 light years away, some fifty years after launch. A civilization that prepares to send ships to other stars trains crews to watch far and to endure long voyages.'),
             ('TECH_HZ_CYCLER_ORBITS', 'TECH_PLANETARY_DEFENSES', {'iNeutralHealChange': 10, 'iEnemyHealChange': 10},
              'Crews learn to keep themselves and their craft in repair far from any friendly port.'),
             (None, 'TECH_HZ_GENERATION_SHIPS', {'iMovesChange': 1},
              'A veteran of the Voyage crosses the Solar System as others cross a harbor.'),
         ],
         art='a white star with a thin silver trail of a ship leaving it toward the upper right'),
    dict(key='GARDEN', name='Veteran of the Garden',
         ranks=[
             ('TECH_HZ_SOLAR_GEOENGINEERING', 'TECH_NANOTECHNOLOGY', {'iFriendlyHealChange': 10},
              'From 26 September 1991 to 26 September 1993 four women and four men lived sealed inside Biosphere 2 at Oracle, Arizona, a glass-roofed world of rainforest, ocean, desert and farmland built to learn how a closed living system could sustain people. A civilization that sets out to make worlds live trains its soldiers to protect life, their own and that of the units beside them.'),
             ('TECH_HZ_ECOPOIESIS', 'TECH_PLANETARY_DEFENSES', {'iAdjacentTileHealChange': 10},
              'Field medics and engineers of the Garden care for every unit around them.'),
             (None, 'TECH_PLANETARY_TERRAFORMING', {'iCombatPercent': 10},
              'A veteran of the Garden defends the new living worlds with skill and conviction.'),
         ],
         art='a green sprout rising from a red Martian globe'),
    dict(key='CONCORD', name='Veteran of the Concord',
         ranks=[
             ('TECH_HZ_COMMONS_GOVERNANCE', 'TECH_NANOTECHNOLOGY', {'iUpkeepModifier': -15},
              'The United Nations Emergency Force, approved by the General Assembly on 7 November 1956 after the Suez crisis, was the first UN force of its kind; the Canadian minister Lester B. Pearson, who proposed it, later received the Nobel Peace Prize, and in 1988 the prize was awarded to the UN peacekeeping forces as a whole. A civilization that seeks an assembly of all the worlds of the Sun trains soldiers to keep the peace at little cost.'),
             ('TECH_HZ_INTERPLANETARY_FEDERALISM', 'TECH_FUSION_SPACECRAFT', {'iCityDefense': 15},
              'Peacekeepers learn to hold a city or a habitat steady without needing to fight for it.'),
             (None, 'TECH_CULTURAL_EVOLUTION', {'iCombatPercent': 10, 'iUpkeepModifier': -15},
              'A veteran of the Concord is trusted everywhere and costs its people little to keep.'),
         ],
         art='a light blue olive branch across a ring of nine small white planets'),
    dict(key='CHRONICLE', name='Veteran of the Chronicle',
         ranks=[
             ('TECH_HZ_DEEP_TIME_ARCHIVES', 'TECH_NANOTECHNOLOGY', {'iExperiencePercent': 25},
              'Since midnight of 2 July 1937 soldiers have guarded the Tomb of the Unknown Soldier at Arlington National Cemetery without a break, day and night; since 1948 the guard has come from the 3rd United States Infantry Regiment, The Old Guard. A civilization that keeps the memory of humankind has its own honor guards, and the soldiers who serve in them learn the history of every war before they fight.'),
             ('TECH_HZ_MEMORY_PROSTHESES', 'TECH_EXOCORTEX_NETWORKS', {'iFirstStrikesChange': 1},
              'Honor guards drill until the first blow is always theirs.'),
             (None, 'TECH_COSMIC_PERSPECTIVE', {'iCombatPercent': 10},
              'A veteran of the Chronicle fights as the heir of every army it has studied.'),
         ],
         art='an hourglass of gold sand standing on a closed book'),
]

# ------------------------------------------------------------------------------------------------------------------
# 3. Writers
# ------------------------------------------------------------------------------------------------------------------
def schema_order(name):
    t = io.open(SCHEMA, encoding='utf-8', errors='replace').read()
    m = re.search(r'<ElementType name="%s"[^>]*>(.*?)</ElementType>' % name, t, re.S)
    return re.findall(r'<element type="(\w+)"', m.group(1))


PROMO_ORDER = schema_order('PromotionInfo')
LINE_ORDER = schema_order('PromotionLineInfo')


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def uc(c):
    return 'UNITCOMBAT_' + c


def button(artid):
    return 'Art/Interface/Buttons/Horizons/%s.dds' % artid


def rank_tech(rank):
    return rank[0] if (rank[0] and USE_R8_TECHS) else rank[1]


def render(fields, order):
    """fields: tag -> list of lines (already indented one level below the entry). Emits in schema order."""
    unknown = [k for k in fields if k not in order]
    if unknown:
        sys.exit('tag not in schema: %s' % unknown)
    out = []
    for tag in order:
        if tag in fields:
            out += fields[tag]
    return out


I3, I4, I5, I6 = '\t\t\t', '\t\t\t\t', '\t\t\t\t\t', '\t\t\t\t\t\t'


def simple(tag, val):
    return [I3 + '<%s>%s</%s>' % (tag, val, tag)]


def effects(fx):
    f = {}
    for tag, val in fx.items():
        if tag == 'UnitCombatMods':
            f[tag] = [I3 + '<UnitCombatMods>'] + sum(
                [[I4 + '<UnitCombatMod>', I5 + '<UnitCombatType>%s</UnitCombatType>' % c,
                  I5 + '<iUnitCombatMod>%d</iUnitCombatMod>' % v, I4 + '</UnitCombatMod>'] for c, v in val], []) + \
                [I3 + '</UnitCombatMods>']
        elif tag == 'FeatureDefenses':
            f[tag] = [I3 + '<FeatureDefenses>'] + sum(
                [[I4 + '<FeatureDefense>', I5 + '<FeatureType>%s</FeatureType>' % c,
                  I5 + '<iFeatureDefense>%d</iFeatureDefense>' % v, I4 + '</FeatureDefense>'] for c, v in val], []) + \
                [I3 + '</FeatureDefenses>']
        elif tag == 'TerrainDefenses':
            f[tag] = [I3 + '<TerrainDefenses>'] + sum(
                [[I4 + '<TerrainDefense>', I5 + '<TerrainType>%s</TerrainType>' % c,
                  I5 + '<iTerrainDefense>%d</iTerrainDefense>' % v, I4 + '</TerrainDefense>'] for c, v in val], []) + \
                [I3 + '</TerrainDefenses>']
        else:
            f[tag] = simple(tag, int(val))
    return f


def unitcombats(combats):
    x = [I3 + '<UnitCombats>']
    for c in combats:
        x += [I4 + '<UnitCombat>', I5 + '<UnitCombatType>%s</UnitCombatType>' % uc(c),
              I5 + '<bUnitCombat>1</bUnitCombat>', I4 + '</UnitCombat>']
    return x + [I3 + '</UnitCombats>']


def write(path, text):
    p = os.path.join(B, path)
    d = os.path.dirname(p)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(p, 'w', encoding='utf-8', newline='\r\n') as fh:
        fh.write(text)


def gen():
    texts, art, promos = [], [], []

    # traditions
    for T in TRADITIONS:
        t = 'PROMOTION_HZ_TRADITION_' + T['thread']
        artid = 'hz_promo_tradition_' + T['thread'].lower()
        disp = 'Tradition of the ' + T['thread'].capitalize()
        f = {'Type': simple('Type', t), 'Description': simple('Description', 'TXT_KEY_' + t),
             'Help': simple('Help', 'TXT_KEY_%s_PEDIA' % t), 'Sound': simple('Sound', 'AS2D_IF_LEVELUP'),
             'TechPrereq': simple('TechPrereq', TRADITION_TECH), 'UnitCombats': unitcombats(T['combats']),
             'Button': simple('Button', button(artid))}
        f.update(effects(T['fx']))
        promos.append([I2 + '<PromotionInfo>'] + render(f, PROMO_ORDER) + [I2 + '</PromotionInfo>'])
        texts += [('TXT_KEY_' + t, disp), ('TXT_KEY_%s_PEDIA' % t, T['pedia'])]
        art.append((artid, 'promo', disp + ' (promotion)',
                    '%s. A small gold ribbon along the bottom edge marks it as a tradition. One bold emblem that reads at 32 pixels; no text.' % T['art']))

    # veteran lines
    lines = []
    for V in VETERANS:
        lt = 'PROMOTIONLINE_HZ_VETERAN_' + V['key']
        f = {'Type': simple('Type', lt), 'Description': simple('Description', 'TXT_KEY_' + lt),
             'Button': simple('Button', button('hz_promo_veteran_%s1' % V['key'].lower())),
             'UnitCombatPrereqTypes': [I3 + '<UnitCombatPrereqTypes>'] +
                                      [I4 + '<UnitCombatPrereqType>%s</UnitCombatPrereqType>' % uc(c) for c in VET_COMBATS] +
                                      [I3 + '</UnitCombatPrereqTypes>'],
             'NotOnUnitCombatTypes': [I3 + '<NotOnUnitCombatTypes>'] +
                                     [I4 + '<NotOnUnitCombatType>%s</NotOnUnitCombatType>' % uc(c) for c in VET_NOT_ON] +
                                     [I3 + '</NotOnUnitCombatTypes>']}
        lines.append([I2 + '<PromotionLineInfo>'] + render(f, LINE_ORDER) + [I2 + '</PromotionLineInfo>'])
        texts.append(('TXT_KEY_' + lt, V['name'] + ' Promotion Line'))
        for i, rank in enumerate(V['ranks']):
            t = 'PROMOTION_HZ_VETERAN_%s%d' % (V['key'], i + 1)
            artid = 'hz_promo_veteran_%s%d' % (V['key'].lower(), i + 1)
            disp = '%s %s' % (V['name'], ROMAN[i])
            f = {'Type': simple('Type', t), 'Description': simple('Description', 'TXT_KEY_' + t),
                 'Help': simple('Help', 'TXT_KEY_%s_PEDIA' % t), 'Sound': simple('Sound', 'AS2D_IF_LEVELUP'),
                 'TechPrereq': simple('TechPrereq', rank_tech(rank)), 'MinEraType': simple('MinEraType', VET_MIN_ERA),
                 'PromotionLine': simple('PromotionLine', lt), 'iLinePriority': simple('iLinePriority', i + 1),
                 'UnitCombats': unitcombats(VET_COMBATS),
                 'NotOnUnitCombatTypes': [I3 + '<NotOnUnitCombatTypes>'] +
                                         [I4 + '<NotOnUnitCombatType>%s</NotOnUnitCombatType>' % uc(c) for c in VET_NOT_ON] +
                                         [I3 + '</NotOnUnitCombatTypes>'],
                 'Button': simple('Button', button(artid))}
            if i > 0:
                f['PromotionPrereq'] = simple('PromotionPrereq', 'PROMOTION_HZ_VETERAN_%s%d' % (V['key'], i))
            f.update(effects(rank[2]))
            promos.append([I2 + '<PromotionInfo>'] + render(f, PROMO_ORDER) + [I2 + '</PromotionInfo>'])
            texts += [('TXT_KEY_' + t, disp), ('TXT_KEY_%s_PEDIA' % t, rank[3])]
            art.append((artid, 'promo', disp + ' (promotion)',
                        'The emblem of the road: %s; %s small silver chevron%s along the bottom edge mark the rank. Deep blue ground; one bold emblem that reads at 32 pixels; no text.'
                        % (V['art'], ['one', 'two', 'three'][i], '' if i == 0 else 's')))

    head = '<?xml version="1.0" encoding="UTF-8"?>'
    x = [head,
         '<!-- Horizons module, batch NT (round 8): the veteran lines of the destinies\' roads. Generated by HorizonsDev/staging/NT/_work/gen_nt.py - do not edit. -->',
         '<Civ4PromotionLineInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<PromotionLineInfos>']
    for l in lines:
        x += l
    x += ['\t</PromotionLineInfos>', '</Civ4PromotionLineInfos>', '']
    write(r'Modules\Horizons\Horizons_NT_CIV4PromotionLineInfos.xml', '\n'.join(x))

    x = [head,
         '<!-- Horizons module, batch NT (round 8): 20 tradition promotions (granted only by the thread capstones\' FreePromoTypes;',
         '     TECH_DUMMY keeps them from being picked with experience, the free grant skips the tech) and the 5 veteran lines',
         '     of the destinies\' roads (3 ranks each, late military units only: MinEraType). Generated by gen_nt.py - do not edit. -->',
         '<Civ4PromotionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<PromotionInfos>']
    for p in promos:
        x += p
    x += ['\t</PromotionInfos>', '</Civ4PromotionInfos>', '']
    write(r'Modules\Horizons\Horizons_NT_CIV4PromotionInfos.xml', '\n'.join(x))

    x = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in texts:
        x += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    x += ['</Civ4GameText>', '']
    write(r'XML\GameText\Modules\Horizons\Horizons_NT_CIV4GameText.xml', '\n'.join(x))

    rows = ['\t'.join(['thread', 'batch', 'promotion', 'display_name', 'capstone', 'unit_combats', 'effect_tags',
                       'effect_words'])]
    for T in TRADITIONS:
        fx = []
        for k, v in T['fx'].items():
            if isinstance(v, list):
                fx.append('%s %s' % (k, ' '.join('%s=%d' % (a, b) for a, b in v)))
            else:
                fx.append('%s=%d' % (k, v))
        rows.append('\t'.join([T['thread'], T['batch'], 'PROMOTION_HZ_TRADITION_' + T['thread'],
                               'Tradition of the ' + T['thread'].capitalize(), 'BUILDING_HZ_CAPSTONE_' + T['thread'],
                               ' '.join(T['combats']), '; '.join(fx), T['words']]))
    write('traditions_NT.tsv', '\n'.join(rows) + '\n')

    rows = ['id\tkind\tsubject\tbrief'] + ['\t'.join(a) for a in art]
    write('art_NT.tsv', '\n'.join(rows) + '\n')
    print('gen_nt: %d promotions, %d lines, %d texts, %d art rows' % (len(promos), len(lines), len(texts), len(art)))


I2 = '\t\t'

if __name__ == '__main__':
    gen()
