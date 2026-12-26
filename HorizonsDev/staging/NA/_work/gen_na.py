# -*- coding: utf-8 -*-
"""Batch NA (round 11 "Grandeur"): the thirty new traditions, one per round-11 thread capstone.

    python gen_na.py

ONE table (this file) holds every name, number and text; it writes
  Modules/Horizons/Horizons_NA_CIV4PromotionInfos.xml      30 PROMOTION_HZ_TRADITION_<THREAD>
  XML/GameText/Modules/Horizons/Horizons_NA_CIV4GameText.xml
  traditions_NA.tsv (for the thread authors), art_NA.tsv
Never hand-edit the outputs. Tag order follows the PromotionInfo sequence of
Assets/XML/Schema/C2C_CIV4UnitSchema.xml (read at run time). Model: staging/NT/_work/gen_nt.py (round 8).

Traditions are granted only by the thread capstone's FreePromoTypes (BUILDING_HZ_CAPSTONE_<THREAD>, guide 3.1):
TechPrereq TECH_DUMMY keeps them from being earned with experience; the free grant skips the tech
(CvUnit::canAcquirePromotion 19470, isPromotionValid 19681 test it only when not free - staging/NT/capstone_tag_NT.md).
Not in a line (a free grant cannot give a rank above 1), no MinEraType / options / iLevelPrereq (they block free grants).
Every tradition lists its UnitCombats: an EMPTY list would hand the promotion to every unit (isPromotionValid 19709).
"""
import os, re, io, sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)                       # HZ\staging\NA
HZ = os.path.dirname(os.path.dirname(B))
MOD = os.path.dirname(HZ)
SCHEMA = os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml')

TRADITION_TECH = 'TECH_DUMMY'

FOOT = ['MELEE', 'ARCHER', 'THROWING', 'GUN']
FOOT_MOUNTED = FOOT[:3] + ['MOUNTED', 'GUN']
SHIPS = ['WOODEN_SHIPS', 'STEAM_SHIPS', 'DIESEL_SHIPS', 'NUCLEAR_SHIPS', 'SUBMARINE']
LAND_MIL = FOOT_MOUNTED + ['SIEGE', 'WHEELED', 'TRACKED']
AIR = ['EARLY_FIGHTERS', 'EARLY_BOMBERS', 'JET_FIGHTERS', 'BOMBERS', 'SUPERSONIC_PLANES', 'STEALTH', 'AIR_RECON',
       'ORBITAL_AIRCRAFT']
ARMOUR = ['TRACKED', 'WHEELED', 'HITECH', 'ASSAULT_MECH', 'DREADNOUGHT']
POLAR = ['TERRAIN_ICE', 'TERRAIN_PERMAFROST', 'TERRAIN_TUNDRA']
COLD = ['TERRAIN_TAIGA', 'TERRAIN_TUNDRA', 'TERRAIN_PERMAFROST', 'TERRAIN_ICE']
COASTS = ['TERRAIN_COAST', 'TERRAIN_COAST_TROPICAL', 'TERRAIN_COAST_POLAR', 'TERRAIN_LAKE', 'TERRAIN_LAKE_SHORE']

# ------------------------------------------------------------------------------------------------------------------
# 1. Traditions: thread, batch, combats, effects (tag -> value; lists for the compound tags), effect in words,
#    pedia text (rides on <Help>, the only route to the pedia - NV notes), art brief (what it LOOKS like)
# ------------------------------------------------------------------------------------------------------------------
CITY = 'trained in the city that holds the crowning institution of'
TRADITIONS = [
    dict(thread='SWORD', batch='RW', combats=FOOT, fx={'iChanceFirstStrikesChange': 1},
         words='+1 chance of a first strike: drilled volleys (melee, archer, throwing, gun)',
         pedia='In a letter of 8 December 1594 William Louis of Nassau proposed to his cousin Maurice of Nassau a drill he had taken from the Roman writer Aelian: ranks of musketeers would fire in turn, each stepping back to reload while the next fired. The Dutch army drilled this countermarch through the 1590s, and in 1607 Jacob de Gheyn published the movements of musket and pike as engraved plates. Drilled soldiers strike first. Foot units %s the art of war receive this tradition.' % CITY,
         art='Two crossed muskets behind an upright pike, a small drum at their foot; steel grey ground'),
    dict(thread='POWDER', batch='RP', combats=['SIEGE', 'ROCKET_LAUNCHER'], fx={'iBombardRateChange': 5},
         words='+5 bombard rate: city defences fall faster (siege, rocket artillery)',
         pedia='In the months before the siege of 1453 the gun founder Orban cast for Sultan Mehmed II a great bronze bombard that fired stone balls weighing several hundred kilograms. With the rest of the Ottoman guns it battered the land walls of Constantinople from 6 April 1453 until the city fell on 29 May. Gunpowder artillery ended the age in which a high wall alone could hold a city. Siege units and rocket artillery %s explosives batter defences down faster.' % CITY,
         art='A squat bronze bombard on a timber bed, a puff of white smoke at its mouth; dark red ground'),
    dict(thread='SADDLE', batch='RH', combats=['MOUNTED'], fx={'iWithdrawalChange': 10},
         words='+10 percent withdrawal: strike and ride away (mounted)',
         pedia='At Carrhae in northern Mesopotamia in 53 BC the Parthian general Surena met the army of Marcus Licinius Crassus with horse archers and armoured lancers. The archers rode in, shot and wheeled away before the legions could close, and a train of camels kept them supplied with arrows; Crassus lost most of his army and his own life. Riders who can strike and get away again are hard to catch. Mounted units %s horsemanship receive this tradition.' % CITY,
         art='A rider on a galloping horse turning in the saddle to loose an arrow backwards; sand yellow ground'),
    dict(thread='CROWN', batch='RC', combats=FOOT_MOUNTED, fx={'iRevoltProtection': 10, 'iCityDefense': 5},
         words='+10 revolt protection, +5 percent city defence: household troops sworn to the court (foot, mounted)',
         pedia='On 22 January 1506 a company of 150 Swiss soldiers under Captain Kaspar von Silenen entered Rome to guard Pope Julius II; their successors guard the Pope to this day. On 6 May 1527, when the troops of Charles V sacked Rome, 147 of the 189 guards died in the fighting around St Peter\'s while a small detachment led Pope Clement VII to safety in the Castel Sant\'Angelo. Household troops sworn to a court keep its cities steady. Foot and mounted units %s the court receive this tradition.' % CITY,
         art='A gold crown resting on a red cushion before a crossed halberd; royal purple ground'),
    dict(thread='FORUM', batch='RF', combats=FOOT, fx={'iUpkeepModifier': -10},
         words='-10 percent upkeep: citizen soldiers raised by their own assembly (melee, archer, throwing, gun)',
         pedia='On 23 August 1793 the National Convention of the French Republic decreed the levee en masse: until the enemy was driven from the Republic, all French people were in permanent requisition for the armies. The young men would fight, married men forge arms and carry supplies, women make tents and clothes and serve in the hospitals, and the old men would go to the public squares to rouse the courage of the soldiers. A citizen army raised by its own assembly costs less to keep in the field. Foot units %s public life receive this tradition.' % CITY,
         art='A speaker\'s platform with a raised hand above a crowd of small heads; terracotta ground'),
    dict(thread='TREK', batch='RM', combats=['SETTLER'], fx={'iMovesChange': 1},
         words='+1 move: pioneers who know the trail (settlers)',
         pedia='Between the early 1840s and the completion of the first transcontinental railroad in 1869, several hundred thousand emigrants crossed North America by wagon on the Oregon, California and Mormon trails, about 2,000 miles from the Missouri River through lands long home to Native American peoples. The journey took four to six months. Companies elected their own leaders, set the day\'s pace and kept to the known camps and river crossings. Settlers %s migration make faster journeys.' % CITY,
         art='A covered wagon with a white canvas top on a trail toward low hills; warm ochre ground'),
    dict(thread='GUILD', batch='RG', combats=['WORKER', 'COMBAT_WORKER'], fx={'iWorkRateModifier': 10, 'iUpkeepModifier': -10},
         words='+10 percent work rate, -10 percent upkeep: craftsmen who served a full apprenticeship (workers, combat workers)',
         pedia='England\'s Statute of Artificers of 1563 made seven years of apprenticeship the rule before a man could practise most crafts, a rule the guilds of Europe had long kept in their own ordinances. An apprentice lived in his master\'s house and learned the whole of a trade, from its tools to its customs, before he could work as a journeyman. Craftsmen trained so work quickly and waste little. Workers and combat workers %s the crafts receive this tradition.' % CITY,
         art='A carpenter\'s square and a mallet crossed over a small guild shield; oak brown ground'),
    dict(thread='BAZAAR', batch='RB', combats=['TRADE', 'EXECUTIVE'], fx={'iCaptureResistanceModifierChange': 20, 'iUpkeepModifier': -10},
         words='+20 capture resistance, -10 percent upkeep: merchants of a great guarded market (trade, executives)',
         pedia='Soon after the conquest of Constantinople, Sultan Mehmed II had a domed stone hall built from the winter of 1455 to 1456 for the trade in cloth and precious goods. Around it grew the Grand Bazaar of Istanbul, one of the largest covered markets in the world, with its own guards and gates closed at night. Traders who deal through such markets travel more safely and pay less to do business. Caravans, trade ships and executives %s commerce receive this tradition.' % CITY,
         art='A row of small domes over an arched market gate with hanging lamps; turquoise ground'),
    dict(thread='COURIER', batch='RU', combats=['DIPLOMAT', 'TRADE', 'EXECUTIVE'], fx={'iMovesChange': 1},
         words='+1 move: relays and fresh horses (diplomats, trade, executives)',
         pedia='The Pony Express carried the mail between St. Joseph, Missouri, and Sacramento, California, from 3 April 1860 until October 1861. Riders changed horses at relay stations along the route and handed the pouch to a fresh rider after 75 to 100 miles, bringing a letter across nearly 2,000 miles in about ten days. The telegraph line across the continent, completed in October 1861, ended the service. Diplomats, caravans and executives %s the post travel faster.' % CITY,
         art='A leather mail pouch with a red wax seal over a galloping horse in silhouette; tan ground'),
    dict(thread='JEWEL', batch='RJ', combats=FOOT_MOUNTED + AIR, fx={'iExperiencePercent': 10},   # review r11-rev-u2: + foot and mounted (the capstone stands at x76, aircraft come ~30 columns later)
         words='+10 percent experience: decorations made by master goldsmiths and enamellers (foot, mounted, aircraft)',
         pedia='Frederick II of Prussia founded the order Pour le Merite in 1740, a cross of blue enamel and gold that became the highest Prussian decoration for officers. On 12 January 1916 the airmen Oswald Boelcke and Max Immelmann became the first aviators to receive it, and for the rest of that war it was the honour every pilot of the German air service hoped for. Decorations made by fine goldsmiths and enamellers have long spurred soldiers to learn and dare. Foot, mounted and air units %s the luxury crafts gain experience faster.' % CITY,
         art='A blue enamel cross with gold eagles between its arms, on a black ribbon; deep blue ground'),
    dict(thread='KILN', batch='RK', combats=ARMOUR, fx={'iDefenseCombatModifierChange': 10},
         words='+10 percent strength when defending: ceramic composite armour (tracked, wheeled, hi-tech, assault mechs, dreadnoughts)',
         pedia='In the 1960s engineers at the British tank research establishment on Chobham Common in Surrey developed a composite armour that set tiles of ceramic between layers of metal and other materials. Hard ceramic breaks up and wears away a penetrating shot or jet far better than steel of the same weight, and Chobham armour became the general name for such protection, carried by many tanks built since. Armoured units %s ceramics defend better.' % CITY,
         art='A cut-away armour plate showing a row of white ceramic tiles between steel layers; khaki ground'),
    dict(thread='HARBOR', batch='RO', combats=SHIPS, fx={'iFriendlyHealChange': 10},
         words='+10 heal per turn in friendly lands: dockyards and dry docks (ships)',
         pedia='In 1495 Henry VII of England had a dry dock built at Portsmouth, the first in Britain: a basin that could be closed by gates and emptied of water, so that shipwrights could work on the bottom of a ship as if on land. Portsmouth grew around it into a great naval dockyard, and a navy with such docks could repair its ships in weeks instead of hauling them up on a beach. Ships %s ports and coastal works heal faster in friendly waters.' % CITY,
         art='A ship\'s hull standing in a stone dry dock with its gates closed; harbour blue ground'),
    dict(thread='CRADLE', batch='RD', combats=['HEALTH_CARE'], fx={'iNumHealSupport': 1},
         words='+1 unit healed: carers used to the care of many (healers)',
         pedia='Thomas Coram, a retired sea captain moved by the infants he saw abandoned in the streets of London, received a royal charter for his Foundling Hospital on 17 October 1739. Its children were nursed in the country, then taught and apprenticed, and its physicians and governors learned to care for hundreds of children at once; George Frideric Handel gave benefit performances of Messiah in its chapel from 1750. Healers %s childhood care for more units at once.' % CITY,
         art='A small cradle under a white cross-stitched blanket with a gold star above; soft rose ground'),
    dict(thread='ALMS', batch='RA', combats=LAND_MIL, fx={'iEnemyHealChange': 10},
         words='+10 heal per turn in enemy lands: neutral field hospitals (land military)',
         pedia='After he saw the wounded left lying on the field of Solferino on 24 June 1859, the Geneva businessman Henry Dunant wrote A Memory of Solferino, published in 1862, proposing relief societies in every country to care for the wounded of every side. The International Committee of the Red Cross was founded in Geneva in 1863, and on 22 August 1864 twelve states signed the first Geneva Convention, which made field hospitals and their staff neutral. Land military units %s charity heal better in enemy territory.' % CITY,
         art='A red cross on a white flag flying over a field tent; light grey ground'),
    dict(thread='TOMB', batch='RT', combats=FOOT_MOUNTED, fx={'iVictoryStackHeal': 5},
         words='5 percent chance to heal every hurt unit on its plot after a victory: the fallen are honoured (foot, mounted)',
         pedia='The Imperial War Graves Commission, founded by royal charter on 21 May 1917 at the urging of Fabian Ware, resolved that the dead of the First World War would lie where they fell, near their comrades, under headstones of one pattern for officer and private alike, and that the missing would be named on memorials. Soldiers who know that their fallen will be honoured recover heart after a battle. Foot and mounted units %s remembrance sometimes heal their whole stack after a victory.' % CITY,
         art='A plain white headstone with a small cross before a row of others; dark green ground'),
    dict(thread='FEAST', batch='RE', combats=['ENTERTAINER'], fx={'iMovesChange': 1},
         words='+1 move: performers who tour the festivals (entertainers, the pack\'s troupes)',
         pedia='When the first Edinburgh International Festival opened in August 1947, eight theatre companies that had not been invited came anyway and played on the fringe of the programme. Within a few years the Festival Fringe had become a gathering of companies from many countries, and festivals on its model now draw travelling performers from city to city every summer. Entertainers %s festivals move faster.' % CITY,
         art='Strings of coloured festival bunting over a small round stage; bright orange ground'),
    dict(thread='TONGUE', batch='RL', combats=['SPY', 'DIPLOMAT', 'RECON', 'EXPLORER'], fx={'iEvasionChange': 10, 'iNeutralHealChange': 5},
         words='+10 evasion (spies are caught less often), +5 heal in neutral lands: they speak the language (spies, diplomats, recon, explorers)',
         pedia='In 1669 Jean-Baptiste Colbert founded in France the school of the jeunes de langues, where boys were trained from childhood in Turkish, and later in Arabic and Persian, to serve as dragomans, the interpreters and go-betweens of French embassies and consulates in the Ottoman lands. Agents who speak a country\'s language as its own people do pass unnoticed and find shelter where others find none. Spies, diplomats, recon units and explorers %s language receive this tradition.' % CITY,
         art='Two speech scrolls in different scripts crossing over a quill; parchment ground'),
    dict(thread='STREET', batch='RY', combats=LAND_MIL, fx={'iCityAttack': 5, 'iCityDefense': 5},
         words='+5 percent city attack, +5 percent city defence: soldiers who know how a city is laid out (land military)',
         pedia='The Greek historian Polybius, who knew the Roman army in the second century BC, described how it built the same camp wherever it halted: a square with its streets, the general\'s tent, the tribunes\' quarters and the lines of each unit laid out by measure, so that every soldier knew his street and his place as citizens know the way home in their own city. Soldiers schooled in the plan of a city fight and hold one better. Land military units %s town planning attack and defend cities better.' % CITY,
         art='A square town plan of straight streets crossing at a central forum, seen from above; stone ground'),
    dict(thread='NET', batch='RN', combats=SHIPS + ['SEA_WORKER'], fx={'iWithdrawalChange': 10},
         words='+10 percent withdrawal: fishermen\'s seamanship (ships, work boats)',
         pedia='In the Second World War the Royal Naval Patrol Service, manned largely by fishermen of the naval reserve with their trawlers and drifters, swept mines and escorted convoys around the coasts of Britain from its central depot at Lowestoft. Fishermen bring to war a lifetime of seamanship in bad weather and know when to run for it. Ships and work boats %s the fisheries withdraw from combat more often.' % CITY,
         art='A fishing net hung from a trawler\'s mast with a small naval ensign; slate blue ground'),
    # integration r11 (DECISIONS_R11 19, the tradition check): the Dome's capstone stands at x93 (Industrial) and the
    # first aircraft come at x97 (Flight, Atomic) - no unit of the capstone's era could receive an aircraft-only
    # tradition. Explorers and recon units (among them the thread's own Eclipse Expedition, x93) now receive it too,
    # with +1 sight; aircraft keep +1 air range.
    dict(thread='DOME', batch='RZ', combats=AIR + ['EXPLORER', 'RECON'], fx={'iAirRangeChange': 1, 'iVisibilityChange': 1},
         words='+1 air range, +1 sight: celestial navigation (aircraft, explorers, recon)',
         pedia='On long flights over the sea and at night, the air navigators of the Second World War found their position from the stars. A bubble sextant, which needs no visible horizon, was held up to a clear dome in the roof of the aircraft, the astrodome, and sights on two or three stars, worked out with printed tables, gave a fix. Explorers and surveyors in unmapped country had long fixed their place the same way, from the stars. Navigators schooled in the clockwork of the sky go farther. Aircraft, explorers and recon units %s astronomy gain range and sight.' % CITY,
         art='A clear glass dome on an aircraft\'s back under three bright stars; night blue ground'),
    dict(thread='HELIX', batch='RX', combats=['HEALTH_CARE'], fx={'iAdjacentTileHealChange': 5},
         words='+5 heal on adjacent plots: blood of the right group for the wounded (healers)',
         pedia='In 1901 Karl Landsteiner in Vienna showed that human blood falls into groups whose mixing makes the red cells clump, the discovery that made safe transfusion possible; he received the Nobel Prize for it in 1930. In 1937 Bernard Fantus opened at Cook County Hospital in Chicago a store of donated blood that he called a blood bank. Medics who carry blood of the right group save the wounded around them. Healers %s the life sciences heal units on adjacent plots.' % CITY,
         art='A double helix in red and gold wound around a small glass vial; white ground'),
    dict(thread='GEAR', batch='RR', combats=['GUN', 'SIEGE', 'WHEELED', 'TRACKED', 'ROBOT'], fx={'iUpgradeDiscount': 20},
         words='-20 percent upgrade cost: interchangeable parts (gun, siege, wheeled, tracked, robots)',
         pedia='In 1785 Thomas Jefferson, then the American minister in Paris, visited the gunsmith Honore Blanc, who showed him the parts of fifty musket locks taken to pieces and sorted into compartments. Jefferson put several locks together himself from pieces taken at random, and they fitted perfectly, as he wrote to John Jay on 30 August 1785. Weapons and machines built from interchangeable parts can be repaired and rebuilt from stores. Gun, siege, wheeled, tracked and robot units %s mechanisms upgrade at less cost.' % CITY,
         art='Three interlocking brass gears with one tooth picked out in gold; graphite ground'),
    dict(thread='SCREEN', batch='RV', combats=AIR + ['BALLOON'], fx={'iVisibilityChange': 1},
         words='+1 sight: aerial photography and its interpreters (aircraft, balloons)',
         pedia='In 1858 the Paris photographer Nadar took pictures of the land below from a tethered balloon, the first aerial photographs on record; the earliest that survives, a view of Boston, was taken from a balloon by James Wallace Black and Samuel King in 1860. In the First World War reconnaissance aircraft photographed the enemy\'s lines every day, and trained interpreters read the prints. Aircraft and balloons %s recorded images see farther.' % CITY,
         art='An old box camera hanging beneath a small balloon over a patchwork of fields; sepia ground'),
    dict(thread='QUEST', batch='RQ', combats=['EXPLORER', 'RECON', 'HUNTER'],
         fx={'TerrainDoubleMoves': POLAR},
         words='double moves on ice, permafrost and tundra: skis and dog sledges (explorers, recon, hunters)',
         pedia='Roald Amundsen\'s party of five reached the South Pole on 14 December 1911 with skis and sledges drawn by dogs, having learned from the Netsilik Inuit during the Gjoa expedition of 1903 to 1906 how to dress in furs and drive dogs across the ice. They returned safely to their base at the Bay of Whales on 25 January 1912. Explorers who learn the ways of the peoples of the ice cross it quickly. Explorers, recon units and hunters %s exploration move twice as fast over ice, permafrost and tundra.' % CITY,
         art='A dog sledge with a small flag crossing white ice toward a low sun; ice blue ground'),
    dict(thread='BEACON', batch='LB', combats=SHIPS, fx={'TerrainDefenses': [(t, 10) for t in COASTS]},
         words='+10 percent defence on coasts and lakes: lighthouses (ships)',
         pedia='In 1823 the lens designed by the French physicist Augustin Fresnel was installed in the Cordouan lighthouse at the mouth of the Gironde: rings of glass prisms that gathered the light of a lamp into a beam far brighter than any mirror could make. Within a few decades such lenses lit coasts all over the world. Ships that know the lights of a coast can hold it in any weather and in the dark. Ships %s artificial light defend better on coasts and lakes.' % CITY,
         art='A lighthouse lantern with ringed glass lenses sending out a yellow beam; dusk violet ground'),
    dict(thread='FROST', batch='LF', combats=FOOT + ['RECON'], fx={'TerrainAttacks': [(t, 10) for t in COLD]},
         words='+10 percent attack on taiga, tundra, permafrost and ice: winter warfare (foot, recon)',
         pedia='In the Winter War of 1939 to 1940 Finnish soldiers fought the Red Army in deep snow at temperatures down to minus forty degrees. At Suomussalmi, between December 1939 and January 1940, small Finnish units on skis moved through the forests, cut the road-bound Soviet columns into pockets and destroyed two divisions. Troops at home in the cold strike hard where others can barely move. Foot units and recon units %s the cold attack better on taiga, tundra, permafrost and ice.' % CITY,
         art='A white-clad skier with a rifle on his back between snowy spruce trees; pale blue ground'),
    # integration r11 (DECISIONS_R11 19): re-targeted from submarines / nuclear ships to the high-technology land and
    # air units an INLAND capstone city trains (the Quantum capstone at Field Theory, x94, has no coastal requirement):
    # armour (tracked, wheeled, hi-tech, assault mechs, dreadnoughts; the first at x99) and aircraft (from Flight, x97).
    # Effect +1 sight (the AI values iVisibilityChange - the Screen's tradition uses it). Facts: Wikipedia "Chain Home",
    # section "Daventry experiment" (fetched 2026-11-28): Dowding demanded a demonstration; Wilkins proposed the BBC's
    # 10 kW shortwave station at Daventry; on 26 February 1935 the van with receiver and oscilloscope stood in a field
    # near Upper Stowe; a Handley Page Heyford made four passes, clear effects on three; 21 Chain Home stations were
    # operational at the outbreak of war in September 1939.
    dict(thread='QUANTUM', batch='LQ', combats=ARMOUR + AIR, fx={'iVisibilityChange': 1},
         words='+1 sight: radio location, the physics of the echo (tracked, wheeled, hi-tech, assault mechs, dreadnoughts, aircraft)',
         pedia='Before Hugh Dowding of the Air Ministry would pay for the radio detection of aircraft, he asked to see it work. Arnold Wilkins proposed the BBC\'s shortwave transmitter at Daventry, and on 26 February 1935 a van with a receiver and an oscilloscope stood in a field near Upper Stowe while a Heyford bomber flew through the beam: on three of its four passes the echo showed clearly. By September 1939 twenty-one Chain Home stations watched the coasts of Britain. Armoured units and aircraft %s physics see farther.' % CITY,
         art='A lattice radar mast with a curved dish sending out three bright echo arcs over a dark field; deep teal ground'),
    dict(thread='LEDGER', batch='LE', combats=SHIPS + AIR, fx={'iUpkeepModifier': -10},
         words='-10 percent upkeep: navies and air forces that keep their accounts (ships, aircraft)',
         pedia='Samuel Pepys, Clerk of the Acts to the English Navy Board from 1660 and Secretary to the Admiralty from 1673, brought order to the accounts and contracts of the navy: he learned to judge timber, rope and canvas, compared what the dockyards paid with the market, kept careful lists of ships and stores, and in 1677 set the first examination for lieutenants. A fleet that knows what it spends wastes less. Ships and aircraft %s economics cost less to keep.' % CITY,
         art='An open ledger with ruled columns and a small anchor drawn in its margin; cream ground'),
    dict(thread='MIRROR', batch='LM', combats=FOOT_MOUNTED, fx={'iNeutralHealChange': 10},
         words='+10 heal per turn in neutral lands: hygiene on campaign (foot, mounted)',
         pedia='The army physician John Pringle published Observations on the Diseases of the Army in 1752. From his service with the British army in Flanders during the War of the Austrian Succession he showed that clean and dry camps, fresh air in hospitals and the washing of bodies, clothes and bedding saved more soldiers than any medicine. Armies that care for the body keep their soldiers fit on the march. Foot and mounted units %s the care of the body heal better in neutral territory.' % CITY,
         art='A round hand mirror beside a bar of soap and a folded white towel; mint green ground'),
    dict(thread='FATHOM', batch='LA', combats=['STRIKE_TEAM', 'RECON'], fx={'bAmphib': 1},
         words='amphibious: no penalty when attacking from the water (strike teams, recon)',
         pedia='In the night of 18 to 19 December 1941 six Italian navy divers rode three slow-running torpedoes, steered from astride, into the harbour of Alexandria and fixed charges beneath the battleships Queen Elizabeth and Valiant, which settled on the harbour floor. The divers breathed oxygen from closed-circuit sets that sent up no bubbles. Raiders trained to work under the sea can come ashore where no one expects them. Strike teams and recon units %s undersea work attack from the water without penalty.' % CITY,
         art='A diver\'s mask and a pair of fins above a dark wave line; deep sea green ground'),
]

# ------------------------------------------------------------------------------------------------------------------
# 2. Writers (from gen_nt.py)
# ------------------------------------------------------------------------------------------------------------------
def schema_order(name):
    t = io.open(SCHEMA, encoding='utf-8', errors='replace').read()
    m = re.search(r'<ElementType name="%s"[^>]*>(.*?)</ElementType>' % name, t, re.S)
    return re.findall(r'<element type="(\w+)"', m.group(1))


PROMO_ORDER = schema_order('PromotionInfo')
I2, I3, I4, I5 = '\t\t', '\t\t\t', '\t\t\t\t', '\t\t\t\t\t'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def uc(c):
    return 'UNITCOMBAT_' + c


def button(artid):
    return 'Art/Interface/Buttons/Horizons/%s.dds' % artid


def render(fields, order):
    unknown = [k for k in fields if k not in order]
    if unknown:
        sys.exit('tag not in schema: %s' % unknown)
    out = []
    for tag in order:
        if tag in fields:
            out += fields[tag]
    return out


def simple(tag, val):
    return [I3 + '<%s>%s</%s>' % (tag, val, tag)]


def pairs(outer, inner, key, valtag, items):
    x = [I3 + '<%s>' % outer]
    for k, v in items:
        x += [I4 + '<%s>' % inner, I5 + '<%s>%s</%s>' % (key[0], k, key[0]),
              I5 + '<%s>%d</%s>' % (valtag, v, valtag), I4 + '</%s>' % inner]
    return x + [I3 + '</%s>' % outer]


def effects(fx):
    f = {}
    for tag, val in fx.items():
        if tag == 'UnitCombatMods':
            f[tag] = pairs(tag, 'UnitCombatMod', ('UnitCombatType',), 'iUnitCombatMod', val)
        elif tag == 'FeatureDefenses':
            f[tag] = pairs(tag, 'FeatureDefense', ('FeatureType',), 'iFeatureDefense', val)
        elif tag == 'TerrainDefenses':
            f[tag] = pairs(tag, 'TerrainDefense', ('TerrainType',), 'iTerrainDefense', val)
        elif tag == 'TerrainAttacks':
            f[tag] = pairs(tag, 'TerrainAttack', ('TerrainType',), 'iTerrainAttack', val)
        elif tag == 'TerrainDoubleMoves':
            f[tag] = pairs(tag, 'TerrainDoubleMove', ('TerrainType',), 'bTerrainDoubleMove', [(t, 1) for t in val])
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


def disp(T):
    return 'Tradition of the ' + T['thread'].capitalize()


def fx_words(fx):
    out = []
    for k, v in fx.items():
        if isinstance(v, list):
            out.append('%s %s' % (k, ' '.join(('%s=%d' % a) if isinstance(a, tuple) else a for a in v)))
        else:
            out.append('%s=%d' % (k, v))
    return '; '.join(out)


def gen():
    texts, art, promos = [], [], []
    for T in TRADITIONS:
        t = 'PROMOTION_HZ_TRADITION_' + T['thread']
        artid = 'hz_promo_tradition_' + T['thread'].lower()
        f = {'Type': simple('Type', t), 'Description': simple('Description', 'TXT_KEY_' + t),
             'Help': simple('Help', 'TXT_KEY_%s_PEDIA' % t), 'Sound': simple('Sound', 'AS2D_IF_LEVELUP'),
             'TechPrereq': simple('TechPrereq', TRADITION_TECH), 'UnitCombats': unitcombats(T['combats']),
             'Button': simple('Button', button(artid))}
        f.update(effects(T['fx']))
        promos.append([I2 + '<PromotionInfo>'] + render(f, PROMO_ORDER) + [I2 + '</PromotionInfo>'])
        texts += [('TXT_KEY_' + t, disp(T)), ('TXT_KEY_%s_PEDIA' % t, T['pedia'])]
        art.append((artid, 'promo', disp(T) + ' (promotion)',
                    '%s. A small gold ribbon along the bottom edge marks it as a tradition (as round 8\'s). One bold emblem that reads at 32 pixels; no text.' % T['art']))

    head = '<?xml version="1.0" encoding="UTF-8"?>'
    x = [head,
         '<!-- Horizons module, batch NA (round 11): 30 tradition promotions, granted only by the round-11 thread capstones\'',
         '     FreePromoTypes (TECH_DUMMY keeps them from being picked with experience, the free grant skips the tech).',
         '     Generated by HorizonsDev/staging/NA/_work/gen_na.py - do not edit. -->',
         '<Civ4PromotionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<PromotionInfos>']
    for p in promos:
        x += p
    x += ['\t</PromotionInfos>', '</Civ4PromotionInfos>', '']
    write(r'Modules\Horizons\Horizons_NA_CIV4PromotionInfos.xml', '\n'.join(x))

    x = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in texts:
        x += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    x += ['</Civ4GameText>', '']
    write(r'XML\GameText\Modules\Horizons\Horizons_NA_CIV4GameText.xml', '\n'.join(x))

    rows = ['\t'.join(['thread', 'batch', 'promotion', 'display_name', 'capstone', 'unit_combats', 'effect_tags',
                       'effect_words'])]
    for T in TRADITIONS:
        rows.append('\t'.join([T['thread'], T['batch'], 'PROMOTION_HZ_TRADITION_' + T['thread'], disp(T),
                               'BUILDING_HZ_CAPSTONE_' + T['thread'], ' '.join(T['combats']), fx_words(T['fx']),
                               T['words']]))
    write('traditions_NA.tsv', '\n'.join(rows) + '\n')

    rows = ['id\tkind\tsubject\tbrief'] + ['\t'.join(a) for a in art]
    write('art_NA.tsv', '\n'.join(rows) + '\n')
    print('gen_na: %d promotions, %d texts, %d art rows' % (len(promos), len(texts), len(art)))


if __name__ == '__main__':
    gen()
