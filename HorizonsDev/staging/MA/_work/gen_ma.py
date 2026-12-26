# -*- coding: utf-8 -*-
"""Generator for batch MA of round 8 "Crescendo": fourteen units of the Prehistoric, Ancient and Classical eras.

ONE table (UNITS below) holds every name, number and text. Every unit is a deep copy of a live UnitInfo (comments
stripped) with the edits listed in its row; every art define is a deep copy of a live UnitArtInfo with a new Type,
Button and (where the row says so) fScale. Upgrade edges INTO the new units from live units are written as sparse merge
entries (Type + UnitUpgrades + restated FormationType + any tag a merge would lose) into
zDepend_Horizons_MA_CIV4UnitInfos.xml.  Re-run after any edit:  python gen_ma.py
"""
import json, os, re, copy
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
MA = os.path.abspath(os.path.join(HERE, '..'))
S = os.path.abspath(os.path.join(MA, '..', '..'))          # HorizonsDev
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
HZMOD = os.path.join(MOD, 'Assets', 'Modules', 'Horizons')


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def iter_files(kind, with_horizons=False):
    files = [os.path.join(MOD, rel) for rel in R['kinds'][kind]['files']]
    if with_horizons:
        suffix = {'UnitInfo': 'CIV4UnitInfos.xml', 'UnitArtInfo': 'CIV4ArtDefines_Unit.xml'}[kind]
        files += [os.path.join(HZMOD, f) for f in sorted(os.listdir(HZMOD)) if f.endswith(suffix)]
    return files


def load_live(kind, with_horizons=False):
    """Type -> element, first FULL definition wins (zDepend partial merge entries are collected separately)."""
    full, merges = {}, {}
    for path in iter_files(kind, with_horizons):
        root = etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        zd = os.path.basename(path).lower().startswith('zdepend')
        for e in root.iter():
            if ln(e) == kind:
                t = [c for c in e if ln(c) == 'Type']
                if not (t and t[0].text):
                    continue
                t = t[0].text.strip()
                if zd:
                    merges.setdefault(t, []).append((os.path.basename(path), e))
                elif t not in full:
                    full[t] = e
    return full, merges


UNITS_LIVE, UNIT_MERGES = load_live('UnitInfo', with_horizons=True)
ARTS, _ = load_live('UnitArtInfo')


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def X(s):
    return etree.fromstring(s.strip())


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def put(el, tag, value, after=None):
    """Set leaf <tag> text, or replace / insert a block when value is an element; a new tag goes after <after>."""
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    if after is None:
        el.append(new)
        return
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def drop(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is None:
            raise KeyError('cannot drop <%s>: not present' % tag)
        el.remove(c)


def upgrades(*types):
    return X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % t for t in types))


def free_promos(*promos):
    return X('<FreePromotions>%s</FreePromotions>' % ''.join(
        '<FreePromotion><PromotionType>%s</PromotionType><bFreePromotion>1</bFreePromotion></FreePromotion>' % p for p in promos))


def prop_block(prop, city, plot):
    s = ['<PropertyManipulators>']
    for obj, amt in (('GAMEOBJECT_CITY', city), ('GAMEOBJECT_PLOT', plot)):
        s.append('<PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType><PropertyType>%s</PropertyType>'
                 '<GameObjectType>%s</GameObjectType><RelationType>RELATION_SAME_PLOT</RelationType>'
                 '<iAmountPerTurn>%d</iAmountPerTurn></PropertySource>' % (prop, obj, amt))
    s.append('</PropertyManipulators>')
    return X(''.join(s))


def combat_mods(*pairs):
    return X('<UnitCombatMods>%s</UnitCombatMods>' % ''.join(
        '<UnitCombatMod><UnitCombatType>%s</UnitCombatType><iUnitCombatMod>%d</iUnitCombatMod></UnitCombatMod>' % p for p in pairs))


def or_bonuses(*bonuses):
    return X('<PrereqBonuses>%s</PrereqBonuses>' % ''.join('<BonusType>%s</BonusType>' % b for b in bonuses))


# ======================================================================================================== THE TABLE
# Each row: Type, name, clone source, era, tech (column), cost / strength (the stats are also SET by the edits; the
# row values are what the checker compares), upgrade target, live units that gain an upgrade edge into this unit,
# art (source define, fScale factor), edits, pedia, help, art brief.  Edits: ('set', tag, value[, after]),
# ('xml', tag, element[, after]), ('drop', tag, ...).
UNITS = [
 dict(
  type='UNIT_HZ_WILD_HARVESTERS', name='Wild Harvesters', clone='UNIT_GATHERER', era='Prehistoric',
  tech='TECH_COMPOSITE_TOOLS', cost=32, combat=0, upgrade='UNIT_WORKER', merge_from=['UNIT_GATHERER'],
  art=('ART_DEF_UNIT_WORKER_ANCIENT_MEAST', 1.0),
  edits=[('set', 'PrereqTech', 'TECH_COMPOSITE_TOOLS'), ('set', 'iCost', 32), ('set', 'iWorkRate', 125),
         ('xml', 'UnitUpgrades', upgrades('UNIT_WORKER')), ('drop', 'SupersedingUnits')],
  mesh=(2, 2, 0, 2),
  pedia="Long before anyone sowed a field, people in the Levant were harvesting wild wheat, barley and rye. The Natufian culture, which flourished there between about 15,000 and 11,500 years ago, left the first true sickles: small flint blades set in a row in a handle of bone or wood, whose edges still carry the glossy polish that comes from cutting the silica-rich stems of grasses. Natufian sites also hold heavy stone mortars and pestles for grinding seed, storage pits and round stone houses, as at Ain Mallaha in the upper Jordan valley. Living from the harvest of wild stands let whole communities stay in one place for much of the year, a long step on the way to farming.",
  help="A better gatherer for the last ages of the Stone Age: it works faster than the gatherer and becomes a worker once your people settle down.",
  brief="Two Stone Age foragers in simple hide and woven clothing cutting tall golden wild wheat with curved sickles of bone set with small flint blades, a heavy stone mortar beside them. Warm late-summer light over a hillside in the Levant; the sickles are the key shape."),
 dict(
  type='UNIT_HZ_TRAILBLAZER', name='Trailblazer', clone='UNIT_SCOUT', era='Prehistoric',
  tech='TECH_HZ_SIGNALING', cost=45, combat=3, upgrade='UNIT_GUIDE', merge_from=['UNIT_SCOUT'],
  art=('ART_DEF_UNIT_WANDERER_MEAST', 1.0),
  edits=[('set', 'PrereqTech', 'TECH_HZ_SIGNALING'), ('set', 'iCost', 45), ('set', 'iCombat', 3),
         ('set', 'iWithdrawalProb', 45), ('set', 'iEarlyWithdraw', 28), ('set', 'ObsoleteTech', 'TECH_EXPLORATION'),
         ('xml', 'UnitUpgrades', upgrades('UNIT_GUIDE')), ('drop', 'SupersedingUnits'),
         ('xml', 'FreePromotions', free_promos('PROMOTION_WOODSMAN1'), 'FormationType')],
  mesh=(2, 1, 0, 1),
  pedia="To blaze a trail is to mark it, originally by cutting a patch of bark from trees along the way so that the pale wood shows; on open ground travellers piled stones instead. Hunting and foraging peoples carried a detailed knowledge of very large territories in their heads, of water, passes, landmarks and seasonal camps, and passed it on to the young on the journey itself. Some of that knowledge took solid form. In 1885 the Danish naval officer Gustav Holm, exploring the Ammassalik coast of eastern Greenland, bought from a man of Umivik named Kunit small wooden maps that show stretches of that coast in relief, headland after headland and fjord after fjord. They are kept today in the Greenland National Museum in Nuuk.",
  help="A tougher scout for the late Stone Age that moves well through forests; it becomes a guide once exploration is known.",
  brief="A lightly dressed prehistoric pathfinder with a spear and a bundle on his back cutting a pale blaze into the bark of a tree with a stone axe, a faint trail leading into a forest behind him. Green and brown forest tones with the bright cut mark as the focus."),
 dict(
  type='UNIT_HZ_MEDJAY', name='Medjay', clone='UNIT_ENFORCERS', era='Ancient',
  tech='TECH_CASTE_SYSTEM', cost=85, combat=4, upgrade='UNIT_TOWN_WATCHMEN', merge_from=['UNIT_ENFORCERS'],
  art=('ART_DEF_UNIT_PEDRO', 1.0),
  edits=[('set', 'PrereqTech', 'TECH_CASTE_SYSTEM'), ('set', 'iCost', 85), ('set', 'iCombat', 4), ('set', 'iPower', 5),
         ('set', 'iInvestigation', 10), ('set', 'iEnclose', 5), ('set', 'iDynamicDefense', 5),
         ('xml', 'UnitUpgrades', upgrades('UNIT_TOWN_WATCHMEN')), ('drop', 'SupersedingUnits'),
         ('xml', 'PropertyManipulators', prop_block('PROPERTY_CRIME', -5, -2))],
  mesh=(2, 2, 0, 2),
  pedia="The Medjay were at first a people of the deserts east of the Nile in Nubia, named in Egyptian texts as early as the autobiography of Weni, an official of King Pepi I in the Old Kingdom. Egypt hired them as scouts and soldiers, and they fought for King Kamose in his war against the Hyksos in the sixteenth century BC. In the New Kingdom the name lost its ethnic meaning and came to mean police: companies of medjay under their own captains patrolled the desert roads and the borders and guarded places of royal interest. They are best known as the guards of the royal palaces and tombs of Thebes. After the Twentieth Dynasty the word disappears from the records.",
  help="An early police force that holds down crime and can investigate; it needs a sentry post or a later police building and upgrades to town watchmen.",
  brief="A Nubian desert policeman of ancient Egypt in a white linen kilt with a bow and a long staff, standing guard on a rocky path below cliffs with tomb entrances. Sand gold, deep shadow and white linen; the bow and staff make the silhouette."),
 dict(
  type='UNIT_HZ_TOMB_ROBBERS', name='Tomb Robbers', clone='UNIT_ROGUE', era='Ancient',
  tech='TECH_MUMMIFICATION', cost=100, combat=4, upgrade='UNIT_BURGLAR', merge_from=['UNIT_ROGUE'],
  art=('ART_DEF_UNIT_TRACKER_EGYPTIAN', 1.0),
  edits=[('set', 'PrereqTech', 'TECH_MUMMIFICATION'), ('set', 'iCost', 100), ('set', 'iPower', 6),
         ('set', 'iEspionagePoints', 120), ('set', 'iBaseTrade', 30), ('set', 'ObsoleteTech', 'TECH_LOCKS'),
         ('set', 'Civilopedia', 'TXT_KEY_UNIT_HZ_TOMB_ROBBERS_PEDIA'),
         ('xml', 'UnitUpgrades', upgrades('UNIT_BURGLAR')), ('drop', 'SupersedingUnits'),
         ('xml', 'PropertyManipulators', prop_block('PROPERTY_CRIME', 14, 7))],
  mesh=(1, 1, 0, 1),
  pedia="Rich burials have always tempted thieves, and in Egypt the robbing of a royal tomb was a crime against the state. Two papyri of the reign of Ramesses IX, about 1100 BC, record what happened when it was found out. The Abbott Papyrus describes an inspection of the royal tombs on the west bank of Thebes after Paser, mayor of the east bank, charged that tombs in the care of his rival Pawero, mayor of the west bank, had been robbed; the inspectors found the pyramid tomb of King Sobekemsaf II broken into. Papyrus Leopold II preserves the confession of eight men led by one Amenpanefer, who told how they forced their way into that tomb, stripped the gold from the king and his queen and shared it out. Suspects were questioned under beating, and the penalty for violating a royal tomb was death.",
  help="A criminal of the age of rich burials: it hides in cities, raises crime there, can sabotage and steal, and becomes a burglar once locks are known. Police units are the answer to it.",
  brief="A museum-style scene of a dim stone tomb corridor lit by a single oil lamp, two shadowy men in simple linen kilts carrying a small gilded chest away from a broken sealed doorway. Dark browns with the lamp and gold as the only warm light."),
 dict(
  type='UNIT_HZ_ELEPHANT_ARCHERS', name='Elephant Archers', clone='UNIT_ELEPHANT_RIDER', era='Ancient',
  tech='TECH_BRONZE_WORKING', cost=180, combat=10, upgrade='UNIT_HZ_TOWER_ELEPHANT', merge_from=['UNIT_ELEPHANT_RIDER'],
  art=('ART_DEF_UNIT_ELEPHANT_RIDER_INDIA', 1.0),
  edits=[('set', 'PrereqTech', 'TECH_BRONZE_WORKING'), ('set', 'iCost', 180), ('set', 'iCombat', 10), ('set', 'iPower', 10),
         ('set', 'iChanceFirstStrikes', 1, 'iXPValueDefense'),
         ('xml', 'UnitUpgrades', upgrades('UNIT_HZ_TOWER_ELEPHANT')), ('drop', 'SupersedingUnits')],
  mesh=(2, 2, 2, 2),
  pedia="Asian elephants were probably first tamed in South Asia, and Indian armies were the first to take them to war, although when that began is not known. Indian tradition describes an army of four arms, elephants, chariots, horse and foot, and the elephant corps was its pride. Greek writers give the first eyewitness accounts. Darius III brought fifteen elephants to Gaugamela in 331 BC, and Alexander fought the elephants of King Porus at the Hydaspes five years later. Megasthenes, a Greek envoy to the Mauryan court about 300 BC, reported that each war elephant carried four men, its driver and three archers, who shot from its back while the animal broke the enemy line.",
  help="The Ancient step of the elephant line: stronger than the elephant rider, with archers who may strike first. It needs elephants and an elephant trainer and becomes a tower elephant.",
  brief="An Indian war elephant in side view with a decorated cloth and bronze bells, a driver on its neck holding a goad and three archers on its back drawing their bows. Rich reds and saffron against a dusty plain; strong side silhouette."),
 dict(
  type='UNIT_HZ_COVERED_RAM', name='Covered Ram', clone='UNIT_BATTERING_RAM', era='Ancient',
  tech='TECH_BRONZE_WORKING', cost=180, combat=4, upgrade='UNIT_SIEGE_RAM', merge_from=['UNIT_BATTERING_RAM'],
  art=('ART_DEF_UNIT_ASSYRIA_RAM', 0.9),
  edits=[('set', 'PrereqTech', 'TECH_BRONZE_WORKING'), ('set', 'iCost', 180), ('set', 'iWithdrawalProb', 15),
         ('set', 'iBreakdownChance', 28), ('set', 'iBreakdownDamage', 5), ('set', 'iPower', 4),
         ('xml', 'UnitUpgrades', upgrades('UNIT_SIEGE_RAM'))],
  mesh=(2, 2, 2, 2),
  pedia="The first siege engines known in detail are Assyrian. Stone reliefs from the palace of Ashurnasirpal II at Nimrud, carved about 865 BC and now in the British Museum, show a ram slung inside a wheeled wooden frame with a roof and a small turret, from which archers shot at the defenders while the crew below swung the ram against the wall. Later reliefs of Sennacherib's siege of Lachish in 701 BC show such engines pushed up ramps of earth and stone against the city, while the defenders threw burning torches down onto them. A roof over the crew turned the ram from a desperate rush into a slow and methodical tool of conquest.",
  help="A roofed ram on wheels for Bronze Age sieges: it wears down city defences, attacks only cities, and is replaced by the siege ram.",
  brief="A six-wheeled Assyrian siege engine with a wooden roof and a small turret with an archer, its iron-tipped ram striking a mud-brick city wall. Earthy browns and brick reds; the boxy wheeled shape is the key."),
 dict(
  type='UNIT_HZ_DROMEDARIUS', name='Dromedarius', clone='UNIT_CAMEL_RIDER', era='Classical',
  tech='TECH_MILITARY_TRAINING', cost=210, combat=9, upgrade='UNIT_CAMEL_KNIGHT', merge_from=['UNIT_CAMEL_RIDER'],
  art=('ART_DEF_UNIT_CAMEL_KNIGHT', 0.95),
  edits=[('set', 'PrereqTech', 'TECH_MILITARY_TRAINING'), ('set', 'iCost', 210), ('set', 'iCombat', 9), ('set', 'iPower', 10),
         ('set', 'iBaseUpkeep', 2), ('xml', 'PrereqBonuses', or_bonuses('BONUS_BRONZE_WARES', 'BONUS_IRON_WARES'), 'BonusType'),
         ('xml', 'UnitUpgrades', upgrades('UNIT_CAMEL_KNIGHT'))],
  mesh=(2, 2, 2, 2),
  pedia="Camels enter the history of war at Sardis, where, according to Herodotus, Cyrus the Great put the camels of his baggage train in front of his army about 547 BC, because horses cannot bear the sight and smell of them; the Lydian cavalry was thrown into disorder. Arab camel riders served in later Near Eastern armies, among them that of the Seleucid king Antiochus III at Magnesia in 190 BC. Rome raised regular camel troops, the dromedarii, in its desert provinces: Trajan formed a thousand-strong ala of them in Syria, and smaller detachments served with garrisons such as the Palmyrene cohort at Dura-Europos on the Euphrates. A camel needs little water and carries its rider far into country where a horse would fail.",
  help="The Classical step of the camel line: fast, strong against horsemen and wooden siege engines, poor in forest and jungle. It needs camels, bronze or iron wares and a camel trainer, and upgrades to the camel knight.",
  brief="A Roman auxiliary soldier riding a tall dromedary, wearing a mail shirt and a helmet and holding a long lance, desert dunes and a fort wall behind him. Sand and terracotta tones with steel highlights."),
 dict(
  type='UNIT_HZ_HORSE_TRANSPORT', name='Horse Transport', clone='UNIT_GALLEY', era='Classical',
  tech='TECH_SHIP_BUILDING', cost=200, combat=5, upgrade='UNIT_COG', merge_from=['UNIT_GALLEY'],
  art=('ART_DEF_UNIT_WARGALLEY', 1.1),
  edits=[('set', 'PrereqTech', 'TECH_SHIP_BUILDING'), ('set', 'iCost', 200), ('set', 'iCombat', 5), ('set', 'iCargo', 4),
         ('set', 'iPower', 5), ('xml', 'UnitUpgrades', upgrades('UNIT_COG'))],
  mesh=(2, 1, 1, 1),
  pedia="Moving cavalry by sea needed ships of a special kind, with room for the animals and a way to get them aboard and ashore. Herodotus says that Darius ordered horse transports along with his warships for the expedition against Greece that landed at Marathon in 490 BC. Thucydides records that in 430 BC Pericles sailed against the Peloponnese with a hundred ships carrying four thousand hoplites and three hundred cavalry, the horses in transports then made for the first time out of old galleys. Julius Caesar's first crossing to Britain in 55 BC shows how much depended on them: the eighteen transports carrying his cavalry were driven back by a storm, and he had to fight without horsemen.",
  help="A larger Classical transport for troops and horses: it carries four units, enters the open sea once seafaring is known, and upgrades to the cog.",
  brief="A broad ancient Greek galley with a single square sail and one bank of oars, a horse being led up a wooden ramp onto its deck from a beach. Mediterranean blue sea, warm wood and a white sail."),
 dict(
  type='UNIT_HZ_CORVUS_GALLEY', name='Corvus Galley', clone='UNIT_QUINQUEREME2', era='Classical',
  tech='TECH_ANCIENT_MACHINERY', cost=245, combat=7, upgrade='UNIT_GALLEASS', merge_from=['UNIT_QUINQUEREME2'],
  art=('ART_DEF_UNIT_QUINQUEREME', 1.1),
  edits=[('set', 'PrereqTech', 'TECH_ANCIENT_MACHINERY'), ('set', 'iCost', 245), ('set', 'iPower', 11),
         ('xml', 'UnitCombatMods', combat_mods(('UNITCOMBAT_WOODEN_SHIPS', 50)), 'iXPValueDefense'),
         ('xml', 'UnitUpgrades', upgrades('UNIT_GALLEASS'))],
  mesh=(2, 1, 1, 1),
  pedia="Rome entered the First Punic War in 264 BC with almost no navy against Carthage, the great sea power of the western Mediterranean. Its answer, as Polybius tells it, was the corvus, the raven: a boarding bridge about 1.2 metres wide and 11 metres long, raised on a pole at the bow, with a heavy iron spike shaped like a beak underneath. Dropped onto an enemy deck, it pinned the two ships together and let Roman soldiers fight as if on land. With it the consul Gaius Duilius won the battle of Mylae in 260 BC, capturing thirty Carthaginian ships, and the Romans won again at Ecnomus in 256 BC. The device is not mentioned after that; its weight at the bow may have made the ships harder to handle in rough seas.",
  help="A heavy Classical war galley that boards its enemies: strong against other wooden ships. It upgrades to the galleass.",
  brief="A Roman war galley with banks of oars and a tall pole at the bow from which a wooden boarding bridge with an iron spike is dropping onto a smaller enemy ship. Deep blue sea, red and bronze Roman fittings; the bridge is the key shape."),
 dict(
  type='UNIT_HZ_ROAD_BUILDERS', name='Road Builders', clone='UNIT_WORKER', era='Classical',
  tech='TECH_ROAD_BUILDING', cost=170, combat=0, upgrade='UNIT_WORKER_INDUSTRIAL', merge_from=['UNIT_WORKER'],
  upgrade_staged=[('UNIT_HZ_ASSARTERS', 'MB')],   # link pass 2026-11-15: batch MB's Medieval worker (Crop Rotation x46)
  art=('ART_DEF_UNIT_WORKER_GREEK', 1.0),
  edits=[('set', 'PrereqTech', 'TECH_ROAD_BUILDING'), ('set', 'iCost', 170), ('set', 'iWorkRate', 200),
         ('xml', 'UnitUpgrades', upgrades('UNIT_WORKER_INDUSTRIAL', 'UNIT_HZ_ASSARTERS'))],
  mesh=(2, 2, 0, 2),
  pedia="Empires were held together by roads. The Achaemenid Royal Road ran more than two thousand kilometres from Sardis to Susa, with posting stations along the way that Herodotus counted. In Italy the censor Appius Claudius Caecus began the Via Appia from Rome in 312 BC, and Roman roads were later laid across the empire on beds of layered stone and gravel, often by the soldiers of the legions themselves. In China the First Emperor's general Meng Tian built the Straight Road, some seven hundred kilometres from near the capital to the northern frontier, from 212 BC. All of them were built by thousands of labourers who quarried, carried and rammed earth and stone by hand.",
  help="A Classical work gang that needs no draught animals: it works faster than the worker and suits civilizations without horses, oxen or camels. It upgrades to the industrial era worker.",
  brief="Classical labourers in tunics laying large fitted paving stones on a road bed of gravel, one ramming the stones with a heavy wooden tamper, a straight road running to the horizon behind them. Stone greys and warm earth under a bright sky."),
 dict(
  type='UNIT_HZ_BEMATIST', name='Bematist', clone='UNIT_EXPLORER', era='Classical',
  tech='TECH_HZ_GEOGRAPHY', cost=210, combat=7, upgrade='UNIT_ADVENTURER', merge_from=['UNIT_EXPLORER'],
  art=('ART_DEF_UNIT_GUIDE_GREEK', 1.0),
  edits=[('set', 'PrereqTech', 'TECH_HZ_GEOGRAPHY'), ('set', 'iCost', 210), ('set', 'iCombat', 7),
         ('set', 'iWithdrawalProb', 62), ('set', 'iEarlyWithdraw', 37),
         ('xml', 'FreePromotions', free_promos('PROMOTION_GUERILLA1', 'PROMOTION_WOODSMAN1', 'PROMOTION_SENTRY')),
         ('xml', 'UnitUpgrades', upgrades('UNIT_ADVENTURER'))],
  mesh=(2, 1, 0, 1),
  pedia="Alexander the Great's army took with it bematists, step-measurers, whose task was to count the paces of each march and so record the distances between places. Four are known by name: Amyntas, Baeton, Diognetus and Philonides. Their figures for the routes across Persia and Central Asia are so accurate that some historians think they used a mechanical measuring device, although no ancient source mentions one. The measurements of Baeton and Diognetus survive because Pliny the Elder copied them into his Natural History, and Strabo gives others that Eratosthenes had used for his map of the known world. With the bematists a campaign became a survey.",
  help="A Classical explorer that maps as it goes: stronger than the explorer and with wider sight; it upgrades to the adventurer.",
  brief="A Greek soldier-surveyor in a short tunic and broad sun hat striding along a dusty road, counting paces on a knotted cord, with a wax tablet at his belt and distant mountains ahead. Dusty ochre and sky blue."),
 dict(
  type='UNIT_HZ_VENATOR', name='Venator', clone='UNIT_RANGER', era='Classical',
  tech='TECH_COMBAT_SPORTS', cost=205, combat=6, upgrade='UNIT_WARDEN', merge_from=['UNIT_RANGER'],
  art=('ART_DEF_UNIT_TRACKER_AFRICAN', 1.0),
  edits=[('set', 'PrereqTech', 'TECH_COMBAT_SPORTS'), ('set', 'iCost', 205), ('set', 'iCombat', 6), ('set', 'iPower', 3),
         ('set', 'iAnimalCombat', 150), ('set', 'iPursuit', 45),
         ('xml', 'UnitUpgrades', upgrades('UNIT_WARDEN'))],
  mesh=(2, 2, 0, 1),
  pedia="The Roman games included the venatio, the hunt, in which trained hunters, venatores, fought wild animals in the arena. Beasts were brought to Rome from every province: lions and leopards from Africa, bears from the north, crocodiles from Egypt. At the opening of the Flavian Amphitheatre, the Colosseum, in AD 80 about nine thousand animals were killed. Behind the spectacle lay a trade in catching animals alive with nets, pits and cages and shipping them across the sea. The great hunting mosaic of the Roman villa at Piazza Armerina in Sicily, laid in the early fourth century, shows such a capture from the chase to the loading of the ships.",
  help="A Classical hunter, better against wild animals than the ranger; it upgrades to the warden.",
  brief="A Roman beast hunter in a short tunic with leg wraps, holding a hunting spear and a net, facing a leopard among rocks. Ochre, olive green and the leopard's spotted gold."),
 dict(
  type='UNIT_HZ_FLAME_ENGINE', name='Flame Engine', clone='UNIT_ANCIENT_FLAMETHROWER', era='Classical',
  tech='TECH_SIEGE_WARFARE', cost=215, combat=8, upgrade='UNIT_ANCIENT_FLAMETHROWER', merge_from=['UNIT_ARSONIST'],
  art=('ART_DEF_UNIT_ANCIENT_FLAMETHROWER_MEAST', 1.0),
  edits=[('set', 'PrereqTech', 'TECH_SIEGE_WARFARE'), ('set', 'iCost', 215), ('set', 'iCombat', 8), ('set', 'iPower', 60),
         ('set', 'iBaseUpkeep', 2), ('set', 'iCityAttack', 40), ('set', 'iCityDefense', 0),
         ('xml', 'UnitCombatMods', combat_mods(('UNITCOMBAT_MELEE', 50), ('UNITCOMBAT_ANIMAL', 50))),
         ('xml', 'UnitUpgrades', upgrades('UNIT_ANCIENT_FLAMETHROWER'))],
  mesh=(2, 3, 3, 2),
  pedia="In 424 BC the Boeotians retook the fort of Delium on their border, which an Athenian force had fortified with a rampart of earth, timber and vines. Thucydides describes the engine they used: a great beam sawn in two and hollowed out, partly sheathed in iron, with a cauldron hung at its far end holding burning coals, sulphur and pitch. Brought up to the wall on carts and blown through with large bellows, it sent out a great flame that set the wooden defences alight, and the garrison fled. It is one of the earliest fire weapons recorded in any detail, and it worked because the walls it faced were made of wood.",
  help="A Classical fire engine for sieges: strong when attacking cities and against foot soldiers, weak in defence. It needs tar and a siege workshop and upgrades to the ancient flamethrower.",
  brief="An ancient siege engine on a wooden cart: a long iron-banded beam pointed at a timber palisade, flames bursting from its end while soldiers work a large leather bellows at the back. Fire orange against dark wood and smoke."),
 dict(
  type='UNIT_HZ_CRETAN_ARCHERS', name='Cretan Archers', clone='UNIT_COMPOSITE_BOWMAN', era='Classical',
  tech='TECH_CURRENCY', cost=185, combat=6, upgrade='UNIT_LONGBOWMAN', merge_from=['UNIT_COMPOSITE_BOWMAN'],
  art=('ART_DEF_UNIT_HUNTER_GREEK', 1.0),
  edits=[('set', 'PrereqTech', 'TECH_CURRENCY'), ('set', 'iCost', 185), ('set', 'iCombat', 6), ('set', 'iPower', 6),
         ('set', 'iBaseUpkeep', 2), ('set', 'iChanceFirstStrikes', 1, 'iFirstStrikes'),
         ('set', 'Civilopedia', 'TXT_KEY_UNIT_HZ_CRETAN_ARCHERS_PEDIA'),
         ('xml', 'UnitUpgrades', upgrades('UNIT_LONGBOWMAN'))],
  mesh=(3, 3, 3, 2),
  pedia="The island of Crete was famous throughout the Greek world for its archers, and its men served as mercenaries in many armies. When Cyrus the Younger gathered Greek soldiers in 401 BC for his march against his brother, the Persian king, the Spartan exile Clearchus came to him with two hundred Cretan bowmen among his troops, as Xenophon records in the Anabasis. Cretan archers fought for Alexander the Great, for the Hellenistic kings who divided his empire and later as auxiliaries of Rome. A Greek city that wanted good archers usually had to hire them, and Crete was where it found them.",
  help="A Classical archer that strikes first and holds cities and hills well; as mercenaries they cost more upkeep. They upgrade to the longbowman.",
  brief="A Greek mercenary archer from Crete in a short tunic and light cap drawing a powerful recurved bow, a quiver at his hip, rocky island hills and the sea behind him. Sun-bleached whites, olive and sea blue."),
]

ERAS_OK = ('Prehistoric', 'Ancient', 'Classical')
LOST_ON_MERGE = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')
WISHES = {}   # Road Builders -> MB's Assarters was a wish; done in the link pass of 2026-11-15


# ======================================================================================================== builders
def art_id(t):
    return 'ART_DEF_' + t


def button(t):
    return 'Art/Interface/Buttons/Horizons/%s.dds' % t[len('UNIT_'):].lower()


def mesh_block(u, size, melee, ranged, required, art):
    old = child(u, 'UnitMeshGroups')
    m = X('<UnitMeshGroups><iGroupSize>%d</iGroupSize><fMaxSpeed>1.75</fMaxSpeed><fPadTime>1</fPadTime>'
          '<iMeleeWaveSize>%d</iMeleeWaveSize><iRangedWaveSize>%d</iRangedWaveSize>'
          '<UnitMeshGroup><iRequired>%d</iRequired><EarlyArtDefineTag>%s</EarlyArtDefineTag></UnitMeshGroup>'
          '</UnitMeshGroups>' % (size, melee, ranged, required, art))
    for tag in ('fMaxSpeed', 'fPadTime'):
        if child(old, tag) is not None:
            child(m, tag).text = child(old, tag).text
    put(u, 'UnitMeshGroups', m)


def build_unit(row):
    u = strip_ns(copy.deepcopy(UNITS_LIVE[row['clone']]))
    t = row['type']
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    for e in row['edits']:
        op = e[0]
        if op == 'set':
            put(u, e[1], e[2], e[3] if len(e) > 3 else None)
        elif op == 'xml':
            put(u, e[1], copy.deepcopy(e[2]), e[3] if len(e) > 3 else None)
        elif op == 'drop':
            drop(u, *e[1:])
        else:
            raise ValueError(op)
    size, melee, ranged, req = row['mesh']
    mesh_block(u, size, melee, ranged, req, art_id(t))
    return u


def build_art(row):
    src, scale = row['art']
    a = strip_ns(copy.deepcopy(ARTS[src]))
    put(a, 'Type', art_id(row['type']))
    put(a, 'Button', button(row['type']))
    if scale != 1.0:
        fs = child(a, 'fScale')
        fs.text = '%.3g' % (float(fs.text) * scale)
    return a


def full_entry_with_merges(t):
    """The live full entry plus every live zDepend merge entry of the same Type (what the engine ends up with)."""
    els = [UNITS_LIVE[t]] + [e for f, e in UNIT_MERGES.get(t, [])]
    return els


def build_merge(src, targets):
    m = etree.Element('UnitInfo')
    put(m, 'Type', src)
    put(m, 'UnitUpgrades', upgrades(*targets))
    for tag in LOST_ON_MERGE:
        for e in full_entry_with_merges(src):
            c = child(e, tag)
            if c is not None:
                put(m, tag, strip_ns(copy.deepcopy(c)))
                break
    put(m, 'FormationType', 'FORMATION_TYPE_DEFAULT')
    return m


# ======================================================================================================== writers
def ser(el, depth, out):
    ind = '\t' * depth
    kids_ = [c for c in el if ln(c)]
    if not kids_:
        out.append('%s<%s>%s</%s>' % (ind, ln(el), (el.text or '').strip(), ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in kids_:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))


def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    assert '--' not in s, s
    return s


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines))


def write_units():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 8 batch MA: fourteen units of the Prehistoric, Ancient and Classical eras. Each one is a copy of a live unit of the same role and fills a long gap in an existing upgrade line. Generated by HorizonsDev/staging/MA/_work/gen_ma.py: do not edit by hand -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for row in UNITS:
        out.append('\t\t<!-- %s: copy of %s; upgrades to %s -->' % (row['name'], row['clone'], row['upgrade']))
        ser(build_unit(row), 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(MA, 'Modules', 'Horizons', 'Horizons_MA_CIV4UnitInfos.xml'), out)


def write_merges():
    edges = {}
    for row in UNITS:
        for src in row['merge_from']:
            edges.setdefault(src, []).append(row['type'])
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 8 batch MA: upgrade edges from live units INTO the new MA units. -->',
           '<!-- Sparse merge entries: Type + UnitUpgrades (united with the live list by copyNonDefaults) + FormationType restated as -->',
           '<!-- FORMATION_TYPE_DEFAULT (the engine then keeps the live value) + any of CivilizationNames, ExtraHoverText, -->',
           '<!-- iAttackCombatModifier, iDefenseCombatModifier that the live unit has (a merge would lose them). Same form as -->',
           '<!-- zDepend_Horizons_OT_CIV4UnitInfos.xml. Generated by HorizonsDev/staging/MA/_work/gen_ma.py: do not edit by hand -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for src in edges:
        ser(build_merge(src, edges[src]), 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(MA, 'Modules', 'Horizons', 'zDepend_Horizons_MA_CIV4UnitInfos.xml'), out)


def write_arts():
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 8 batch MA: unit art defines. Every model, animation and shadow is an existing one; only the buttons (and a few scales) are new. Generated by gen_ma.py -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for row in UNITS:
        a = build_art(row)
        out.append('\t\t<!-- %s: copy of %s (model %s), scale x%s -->' % (row['name'], row['art'][0], (child(a, 'NIF').text or '').strip(), row['art'][1]))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(MA, 'Modules', 'Horizons', 'Horizons_MA_CIV4ArtDefines_Unit.xml'), out)


def write_text():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for row in UNITS:
        t = row['type']
        for key, val in (('TXT_KEY_%s' % t, row['name']), ('TXT_KEY_%s_PEDIA' % t, row['pedia']), ('TXT_KEY_%s_HELP' % t, row['help'])):
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    write(os.path.join(MA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_MA_CIV4GameText.xml'), out)


def write_art_requests():
    rows = ['id\tkind\tsubject\tbrief']
    for row in UNITS:
        rows.append('\t'.join(['hz_' + row['type'][len('UNIT_HZ_'):].lower(), 'icon', row['name'], esc(row['brief'])]))
    write(os.path.join(MA, 'art_MA.tsv'), rows + [''])


if __name__ == '__main__':
    write_units()
    write_merges()
    write_arts()
    write_text()
    write_art_requests()
    for row in UNITS:
        print('%-28s %-18s %-11s %-26s cost %4d str %2d -> %s  pedia %d words' % (
            row['type'], row['name'], row['era'], row['tech'], row['cost'], row['combat'], row['upgrade'], len(row['pedia'].split())))
    print('units:', len(UNITS), ' merge edges:', sum(len(r['merge_from']) for r in UNITS))
