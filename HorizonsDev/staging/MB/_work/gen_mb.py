# -*- coding: utf-8 -*-
"""Generator for batch MB of round 8 "Crescendo": fourteen units of the Medieval and Renaissance eras.

Pattern of batch UA (round 2): every unit is a deep copy of a live UnitInfo (comments stripped) with a short list of
edits; every art define is a deep copy of a live UnitArtInfo with a new Type and Button (models, animations and
shadows are all existing ones).  Upgrade edges INTO the new units from live units are sparse merge entries
(zDepend file; lists unite - CvUnitInfo::copyNonDefaults - and the five tags a merge loses are restated).

ONE table (UNITS below) holds every name, number and text; the XML is written from it.  Re-run after any edit:
    python gen_mb.py
Writes: Modules/Horizons/Horizons_MB_CIV4UnitInfos.xml, Modules/Horizons/zDepend_Horizons_MB_CIV4UnitInfos.xml,
Modules/Horizons/Horizons_MB_CIV4ArtDefines_Unit.xml, XML/GameText/Modules/Horizons/Horizons_MB_CIV4GameText.xml,
art_MB.tsv."""
import json, os, re, copy
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
MB = os.path.abspath(os.path.join(HERE, '..'))
S = os.path.abspath(os.path.join(MB, '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind):
    """Type -> element, first FULL definition wins (zDepend partial patches are skipped)."""
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                t = [c for c in e if ln(c) == 'Type']
                if t and t[0].text and t[0].text.strip() not in out:
                    out[t[0].text.strip()] = e
    return out


LIVE = load_live('UnitInfo')
ARTS = load_live('UnitArtInfo')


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
    """Set leaf <tag> text, or replace/insert a block when value is an element. Inserted after <after> if new."""
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    if after is None:
        raise KeyError('<%s> not in clone and no anchor given' % tag)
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


def livecopy(src, tag):
    return strip_ns(copy.deepcopy(child(LIVE[src], tag)))


def upgrades(*types):
    return X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % t for t in types))


def unitais(*ais):
    return X('<UnitAIs>%s</UnitAIs>' % ''.join('<UnitAI><UnitAIType>%s</UnitAIType><bUnitAI>1</bUnitAI></UnitAI>' % a for a in ais))


def buildings(tag, *bs):
    return X('<%s>%s</%s>' % (tag, ''.join('<BuildingType>%s</BuildingType>' % b for b in bs), tag))


def builds(*bs):
    return X('<Builds>%s</Builds>' % ''.join('<BuildType>%s</BuildType>' % b for b in bs))


def free_promos(*promos):
    return X('<FreePromotions>%s</FreePromotions>' % ''.join(
        '<FreePromotion><PromotionType>%s</PromotionType><bFreePromotion>1</bFreePromotion></FreePromotion>' % p for p in promos))


def remove_ai(u, ai):
    blk = child(u, 'UnitAIs')
    hit = [c for c in blk if child(c, 'UnitAIType') is not None and child(c, 'UnitAIType').text.strip() == ai]
    if not hit:
        raise KeyError('UnitAI %s not in clone' % ai)
    blk.remove(hit[0])


def sub_swap(u, old, new):
    """Swap one SubCombatType (new=None removes it)."""
    blk = child(u, 'SubCombatTypes')
    hit = [c for c in blk if c.text and c.text.strip() == old]
    if not hit:
        raise KeyError('SubCombatType %s not in clone' % old)
    if new is None:
        blk.remove(hit[0])
    else:
        hit[0].text = new


def sub_add(u, new, after_sub):
    blk = child(u, 'SubCombatTypes')
    hit = [c for c in blk if c.text and c.text.strip() == after_sub]
    e = etree.Element('SubCombatType')
    e.text = new
    hit[0].addnext(e)


def set_constant(u, value):
    """The ADAPT constant of the clone's single outcome (hurry production caravan)."""
    cs = [e for e in u.iter() if ln(e) == 'Constant']
    if len(cs) != 1:
        raise KeyError('expected one <Constant>, found %d' % len(cs))
    cs[0].text = str(value)


def mesh(u, group_size, melee, ranged, groups):
    """Replace the mesh groups, keep the clone's own fMaxSpeed / fPadTime. groups = [(iRequired, early_art)]."""
    old = child(u, 'UnitMeshGroups')
    s = ['<UnitMeshGroups><iGroupSize>%d</iGroupSize><fMaxSpeed>1.75</fMaxSpeed><fPadTime>1</fPadTime>'
         '<iMeleeWaveSize>%d</iMeleeWaveSize><iRangedWaveSize>%d</iRangedWaveSize>' % (group_size, melee, ranged)]
    for req, art in groups:
        s.append('<UnitMeshGroup><iRequired>%d</iRequired><EarlyArtDefineTag>%s</EarlyArtDefineTag></UnitMeshGroup>' % (req, art))
    s.append('</UnitMeshGroups>')
    m = X(''.join(s))
    for tag in ('fMaxSpeed', 'fPadTime'):
        if child(old, tag) is not None:
            child(m, tag).text = child(old, tag).text
    put(u, 'UnitMeshGroups', m)


# The mule's (and every animal worker's) 64-build list: the full pre-industrial list of the mod.
MULE_BUILDS = [c.text.strip() for c in child(LIVE['UNIT_WORKMULE'], 'Builds')]

# ======================================================================================================== THE TABLE
# One row per unit: Type, display name, era, clone source, technology, numbers, upgrade target(s), live units that
# gain an upgrade edge into it (merge entries), art source define + fScale factor, pedia, help, art brief.
UNITS = [
 dict(t='UNIT_HZ_GRAIN_BARGE', name='Grain Barge', era='Medieval', src='UNIT_CARRACK_MERCHANT',
      tech='TECH_CIVIL_SERVICE', cost=240, moves=3, combat=2, food=204, upg=[], from_=[],
      art_src='ART_DEF_UNIT_TRADE_JUNK', scale=0.85,
      pedia="Cities that grew beyond what their own fields could feed lived on grain brought by water. The largest system of all was China's Grand Canal, whose main line was completed under Emperor Yang of Sui between 604 and 609 to carry rice from the Yangtze valley to the northern capitals. The Ming dynasty renovated it almost in its entirety between 1411 and 1415, and by the middle of the fifteenth century some 121,500 soldiers and officers manned a fleet of 11,775 government grain barges that moved the tax grain north every year. Smaller barges, poled, rowed, sailed or towed from the bank, did the same work on the rivers of medieval Europe.",
      help="A coastal food carrier: sail it into one of your cities to add food to its growth box at once (the barge is used up). It keeps to coastal waters until Astronomy and does not fight.",
      brief="A broad, flat-bottomed wooden grain barge with a single square matting sail, piled with sacks of grain, being poled along a calm canal lined with willows. A boatman in a straw hat leans on a long pole at the stern."),
 dict(t='UNIT_HZ_HOBELARS', name='Hobelars', era='Medieval', src='UNIT_MOUNTED_INFANTRY',
      tech='TECH_FEUDALISM', cost=270, moves=2, combat=11, withdraw=30, power=10, upg=['UNIT_DRAGOON'],
      from_=['UNIT_MOUNTED_INFANTRY'], art_src='ART_DEF_UNIT_LIGHT_CAVALRY', scale=0.95,
      pedia="Hobelars were lightly armed horsemen who rode small, hardy horses called hobbies, about twelve to fourteen hands high. They are first recorded in Ireland in 1296, and Edward I brought them into his wars in Scotland, where several hundred served in the armies of 1302 and 1303. They were valued for scouting, patrols and raids rather than for charging: a hobelar could ride to a fight and dismount, much as later mounted infantry did. By the 1320s most were English, raised in border counties such as Cumberland and Westmorland, and in 1346 a man with ten pounds of goods was required to serve armed as one. Mounted archers replaced them as the main mounted auxiliary in the decades that followed.",
      help="A cheap, fast medieval horseman that withdraws from losing fights more often than knights do: use it to scout, raid and chase down archers. It needs horses, a horse trainer and iron or bronze wares.",
      brief="A lightly armoured medieval rider in a padded jacket and open steel cap, carrying a lance, on a small shaggy brown pony, trotting along a moorland track. Low hills and a stone border tower behind."),
 dict(t='UNIT_HZ_SIEGE_MINERS', name='Siege Miners', era='Medieval', src='UNIT_TREBUCHET',
      tech='TECH_SURVEYING', cost=290, combat=6, bombard=18, power=12, upg=['UNIT_HZ_SAPPERS'], from_=[],
      art_src='ART_DEF_UNIT_SIEGE_ENGINEER', scale=1.0,
      pedia="When stone walls were too thick for engines, besiegers went under them. Miners dug a tunnel to the foot of a wall or tower, held up its roof with timber props, packed the gallery with brushwood and set it alight; when the props burned through, the masonry above collapsed. In October 1215 King John laid siege to rebel-held Rochester Castle, ordered picks for his miners and had a mine driven beneath the south-east corner of the great keep. On 25 November he wrote asking for forty of the fattest pigs, least good for eating, to fire the props, and the corner of the keep came down. The garrison surrendered on 30 November. When the keep was repaired, the fallen corner was rebuilt as a round tower.",
      help="A siege team that brings walls down from below: it reduces city defences a little faster than the trebuchet and ignores the extra defence of walls and castles, but it is weak in open battle and does no collateral damage. It upgrades to sappers.",
      brief="Two medieval miners with picks and a torch in a low timber-propped tunnel under a stone castle wall, bundles of brushwood stacked against the props. Dim orange torchlight, rough earth and masonry overhead."),
 dict(t='UNIT_HZ_ASSARTERS', name='Assarters', era='Medieval', src='UNIT_WORKER',
      tech='TECH_CROP_ROTATION', cost=210, workrate=240, upkeep=2, upg=['UNIT_HZ_NAVVIES'], obsolete='TECH_HZ_CANAL_LOCKS',
      from_=['UNIT_WORKER'], promos=['PROMOTION_FOREST_WORKER1', 'PROMOTION_FOREST_WORKER2'],
      art_src='ART_DEF_UNIT_WORKER', scale=1.0,
      pedia="To assart, from the French essarter, was to grub out woodland and turn it into fields: not just to fell the trees, which would grow again, but to dig out the roots and make arable land. Individual farmers, whole villages, lords and monastic orders, the Cistercians above all, cleared forest and common waste, and in the thirteenth century assarting was at its height. In England, clearing land inside a royal forest without leave was counted the greatest trespass a man could commit there, and the Crown collected assart rents on land so won. Place names such as Les Essarts in northern France and Ridding in northern England remember the work. After the Black Death of the late 1340s many clearings went back to woodland.",
      help="A medieval worker that needs no draught animals and is trained in clearing woodland (Forest Worker I and II): use it to open forested land for farms. It upgrades to navvies.",
      brief="Medieval peasants in hoods and tunics grubbing up tree stumps with mattocks and an axe at the edge of an oak wood, a newly ploughed strip of brown earth beside them. Morning light through the trees."),
 dict(t='UNIT_HZ_PONTOON_TRAIN', name='Pontoon Train', era='Renaissance', src='UNIT_WORKER',
      tech='TECH_LEADERSHIP', cost=260, workrate=320, upkeep=2, upg=['UNIT_WORKER_INDUSTRIAL'], from_=[],
      blds=['BUILD_ROAD', 'BUILD_PAVED_ROAD', 'BUILD_FORT'],
      art_src='ART_DEF_UNIT_SUPPLY_TRAIN', scale=1.0,
      pedia="A pontoon bridge is a row of shallow boats or floats moored across a river with a roadway laid over them. The idea is ancient: Xerxes crossed the Hellespont on bridges of boats in 480 BC, and the Roman writer Vegetius advised that an army should always carry such boats on carriages. Early modern armies took the advice seriously. In 1584 the Duke of Parma closed the Scheldt below Antwerp with a bridge of ships, and before the battle of Worcester on 3 September 1651 Oliver Cromwell had two pontoon bridges thrown across the Severn and the Teme so that his troops could attack on both banks. Armies came to carry their boats with them on wagons in pontoon trains, and in 1812 General Eble's engineers saved the remains of Napoleon's army by bridging the Berezina in freezing water.",
      help="Military engineers who build roads, paved roads and forts faster than any other worker of their time, but nothing else: send them ahead of an army to open the road and fortify the crossing points.",
      brief="A line of horse-drawn wagons each carrying a flat-bottomed wooden boat upside down, with soldiers in tricorne hats beside a river where a bridge of boats and planks is half built. Summer light, green banks."),
 dict(t='UNIT_HZ_BARBER_SURGEON', name='Barber-Surgeon', era='Renaissance', src='UNIT_DR',
      tech='TECH_BATTLEFIELD_MEDICINE', cost=390, combat=8, upkeep=6, heal=(14, 1, 10, 0), support=7, disease=(-12, -6),
      asset=6, power=11, upg=['UNIT_SURGEON'], from_=['UNIT_DR'], art_src='ART_DEF_UNIT_DOCTOR', scale=1.0,
      pedia="For centuries the people who cut hair also pulled teeth, let blood, set bones and amputated limbs, because they owned razors and had steady hands. In London the Company of Barbers and the Fellowship of Surgeons were united in 1540 as the Company of Barber-Surgeons, and the surgeons only split away in 1745. The most famous of the trade was Ambroise Pare, born about 1510 and trained under his brother, a barber-surgeon in Paris. As an army surgeon he found that soldiers whose gunshot wounds he dressed with egg yolk, oil of roses and turpentine recovered better than those scalded with boiling oil, and in 1545 he published a book on the treatment of wounds from firearms. He later tied off arteries in amputations instead of searing them, and served four kings of France.",
      help="A healer of the age of gunpowder: keep it with an army to speed the healing of soldiers and their horses, or in a city to fight disease. It needs medicines and a doctor's office or better.",
      brief="A sixteenth-century barber-surgeon in a dark doublet and apron binding a soldier's bandaged arm in a tent, a brass basin, razor and small saw on a table beside them. Warm lantern light."),
 dict(t='UNIT_HZ_MULE_TRAIN', name='Mule Train', era='Renaissance', src='UNIT_SUPPLY_TRAIN',
      tech='TECH_COLONIALISM', cost=330, trade=85, hurry=330, upg=['UNIT_FREIGHT'], from_=['UNIT_SUPPLY_TRAIN'],
      art_src='ART_DEF_UNIT_WORKER_MULE', scale=1.0,
      pedia="Where there were no navigable rivers and the roads were tracks, goods moved on the backs of mules, which can carry around ninety kilograms each over mountain paths that would break a wagon. In the Spanish empire strings of pack mules led by muleteers, arrieros in Spanish, carried the silver of Peru across the isthmus of Panama along the Camino Real, from the Pacific port of Panama to Nombre de Dios on the Caribbean coast. These trains were rich enough to tempt raiders: in April 1573 Francis Drake, French privateers under Guillaume Le Testu and Cimarron allies ambushed a train of silver-laden mules near Nombre de Dios. Muleteers still haul cork out of the oak forests of southern Spain and Portugal.",
      help="A Renaissance caravan: travel to a city and spend it to add production to the current build, or send it to a distant city for a trade mission. It upgrades to freight.",
      brief="A string of laden pack mules with wooden pack saddles and leather bundles winding along a narrow mountain path, led by a muleteer in a broad hat and poncho. Dry rocky slopes and blue distant peaks."),
 dict(t='UNIT_HZ_HERRING_BUSS', name='Herring Buss', era='Renaissance', src='UNIT_WORKBOAT_MIDDLE',
      tech='TECH_MERCANTILISM', cost=340, moves=4, workrate=250, upg=['UNIT_WORKBOAT_MODERN'], from_=['UNIT_WORKBOAT_MIDDLE'],
      art_src='ART_DEF_UNIT_FLUYT', scale=0.75,
      pedia="The herring buss was the factory ship of the Dutch Republic. The first is said to have been built at Hoorn around 1415, and the last in 1841 at Vlaardingen. About twenty metres long and crewed by eighteen to thirty men, a buss shot its drift nets at night and its crew gutted, salted and packed the catch in barrels on board, so the boats could follow the shoals far from home for weeks. Fleets of four to five hundred busses, often escorted by warships, sailed each summer to the Dogger Bank and the waters off Shetland, making three or four voyages a season. In 1614 the English writer Tobias Gentleman reckoned that a thousand Dutch busses with twenty thousand sailors put to sea at the end of May.",
      help="A Renaissance work boat: builds fishing boats, whaling ships and the other sea improvements faster and moves further than the medieval workboat. It upgrades to the modern workboat.",
      brief="A stout Dutch fishing vessel with two or three short masts and tanned sails, its crew hauling a long drift net full of silver herring over the side, barrels stacked on deck. Grey North Sea and low cloud."),
 dict(t='UNIT_HZ_HORSE_ARTILLERY', name='Horse Artillery', era='Renaissance', src='UNIT_FALCONET',
      tech='TECH_CAVALRY_TACTICS', cost=470, moves=2, combat=17, withdraw=20, power=40, upg=['UNIT_LIGHT_ARTILLERY', 'UNIT_HZ_RIFLED_FIELD_GUN'],
      from_=['UNIT_FALCONET'], art_src='ART_DEF_UNIT_FALCONET', scale=1.0,
      pedia="Ordinary field artillery moved at the pace of its gunners, who marched beside the guns or rode on the limbers. Horse artillery mounted every member of the crew, so that light guns could keep up with cavalry. Sweden used irregular units of this kind in the Thirty Years' War, and Russia attached small batteries of light guns to its cavalry in the early eighteenth century; Frederick the Great, impressed by the Russians, formed the first regular horse artillery unit in the Prussian army in 1759. Its task was to gallop into range, fire at infantry formed in squares so that cavalry could break them, outpace the slower foot artillery and cover the rear of an army in retreat.",
      help="A light gun that moves two tiles and keeps pace with cavalry: strong against foot soldiers and archers, weaker against walls than heavy guns. It needs a cannon forge and a horse trainer, and upgrades to the rifled field gun or light artillery.",
      brief="A light bronze cannon on a two-wheeled carriage galloping behind a team of horses, the gunners in blue coats and plumed helmets riding alongside. A dusty eighteenth-century battlefield with smoke on the horizon."),
 dict(t='UNIT_HZ_NAVVIES', name='Navvies', era='Renaissance', src='UNIT_WORKER',
      tech='TECH_HZ_CANAL_LOCKS', cost=400, workrate=280, upkeep=3, upg=['UNIT_WORKER_INDUSTRIAL'], from_=[],
      promos=['PROMOTION_HILL_WORKER1', 'PROMOTION_HILL_WORKER2'], art_src='ART_DEF_UNIT_WORKERMODERN', scale=1.0,
      pedia="Navvy is short for navigator. In eighteenth-century Britain a new canal was called a navigation, and the labourers who dug it with picks, shovels and wheelbarrows became navigators. Gangs of navvies cut the canals of the late eighteenth century through hills and across valleys, then moved on to the railways, which replaced canal building from 1830; at the height of railway building some 250,000 men were at work. High wages drew Irish labourers to the Erie Canal in New York State by 1818. Most worked with hand tools, helped by gunpowder for rock, and the work was dangerous: on the railways an average of three men died for every mile of line laid.",
      help="The last and best hand-tool workers before machines: fast, and trained in digging through hills (Hill Worker I and II). They upgrade to industrial workers.",
      brief="A gang of eighteenth-century labourers in shirtsleeves and waistcoats digging a deep canal cutting with picks and shovels, one pushing a loaded wheelbarrow up a plank. Raw clay banks and a grey sky."),
 dict(t='UNIT_HZ_SAPPERS', name='Sappers', era='Renaissance', src='UNIT_GREAT_BOMBARD',
      tech='TECH_MINE_WARFARE', cost=515, combat=18, bombard=18, power=30, upg=['UNIT_LIGHT_ARTILLERY'], from_=[],
      art_src='ART_DEF_UNIT_GRENADIER', scale=1.0,
      pedia="A sap is a trench dug toward a fortress under fire, and the soldiers who dug it were sappers, from the French saper, to undermine. The method was perfected by Sebastien Le Prestre de Vauban at the siege of Maastricht in June 1673. Under the eyes of Louis XIV his men dug three trenches parallel to the walls, linked by zig-zag approaches angled so that the defenders could not fire along them, and brought the guns forward into the trenches to batter the base of the walls at close range; engineers tunnelled under the outworks. The town surrendered on 30 June after eighteen days, and the musketeer captain d'Artagnan was killed in the fighting. Vauban's system remained the standard way to attack a fortress until the early twentieth century.",
      help="Siege engineers who dig their way up to the walls: they reduce city defences faster than the guns of their time and attack cities with a large bonus, but are poor in open battle and cause no collateral damage. They upgrade to light artillery.",
      brief="Soldiers in tricorne hats and long coats digging a zig-zag trench toward a star-shaped fortress, wicker baskets of earth stacked as cover in front of them. Gunsmoke rising from the bastions."),
 dict(t='UNIT_HZ_CONESTOGA_WAGON', name='Conestoga Wagon', era='Renaissance', src='UNIT_FOOD_SUPPLY_TRAIN',
      tech='TECH_ECONOMICS', cost=450, food=380, upg=['UNIT_FOOD_FREIGHT'], from_=['UNIT_FOOD_SUPPLY_TRAIN'],
      art_src='ART_DEF_UNIT_WORKER_WAGON', scale=1.0,
      pedia="The Conestoga wagon took its name from the Conestoga River valley in Lancaster County, Pennsylvania; the fur trader James Logan bought a Conestogoe Waggon at the end of 1717. Its bed curved upward at both ends like a boat, so that the load settled toward the middle on steep roads, and a white cloth cover on hoops kept it dry. Drawn by four to six heavy horses, it could carry up to eight short tons. From about 1750 to 1850 such wagons hauled flour and iron ore from the farms and forges of the interior to Philadelphia and brought back salt, rum, lead and gunpowder. Canals and railways ended their trade, and the Conestoga horse, a heavy draught breed raised to pull them, died out with it.",
      help="A Renaissance food wagon: drive it into one of your cities to add food to the growth box at once (the wagon is used up). It needs horses and a trading post or shopping district.",
      brief="A large blue-painted wagon with a boat-shaped bed and a white canvas cover on hoops, drawn by six heavy black horses with bells on their harness, on a dirt road between farmland. Bright eighteenth-century countryside."),
 dict(t='UNIT_HZ_PACKET_SHIP', name='Packet Ship', era='Renaissance', src='UNIT_CLIPPER_MERCHANT',
      tech='TECH_SEXTANT', cost=420, moves=5, trade=95, combat=8, upg=['UNIT_LIBERTY_MERCHANT', 'UNIT_HZ_TRAMP_STEAMER'], from_=['UNIT_CLIPPER_MERCHANT'],
      art_src='ART_DEF_UNIT_BRIGANTINE', scale=0.95,
      pedia="Packet ships carried the mails, and with them passengers, freight and news, on a regular schedule. Most sailing ships left port when they had a full cargo; a packet left on a fixed day whether it was full or not. The idea was first made to work across the Atlantic by the Black Ball Line, which began operating on 1 January 1818 with four ships offering a monthly service between New York and Liverpool. Rival lines soon followed, and for decades the packets were the fastest regular link between Europe and America. Merchants waited for them on the quays, because the letters, newspapers and price lists they carried decided what to buy and sell.",
      help="A fast late-Renaissance merchant ship: send it to a distant foreign city for a trade mission, which needs open borders. It upgrades to the tramp steamer or the Liberty merchant.",
      brief="A three-masted sailing ship under full sail with a large black ball painted on its fore-topsail, mail sacks and passengers on deck, crossing a choppy grey Atlantic. Clouds breaking to sunlight."),
 dict(t='UNIT_HZ_SURVEY_BARQUE', name='Survey Barque', era='Renaissance', src='UNIT_CARAVEL',
      tech='TECH_HZ_SCIENTIFIC_EXPEDITIONS', cost=470, moves=5, combat=12, cargo=2, withdraw=40, power=22, upg=['UNIT_HZ_SURVEY_SHIP'],
      from_=['UNIT_CARAVEL'], art_src='ART_DEF_UNIT_SLOOP', scale=1.05,
      pedia="The ship that made the best-known survey voyage of the eighteenth century was a coal carrier. Built at Whitby in 1764 as the collier Earl of Pembroke, she was bought by the Royal Navy in 1768 and commissioned as His Majesty's Bark Endeavour under James Cook. Sailing from Plymouth on 26 August 1768, the expedition observed the transit of Venus at Tahiti on 3 June 1769 for the Royal Society, charted the coasts of New Zealand and sighted the east coast of Australia on 19 April 1770, landing at Botany Bay ten days later. Endeavour returned in July 1771 with new charts, astronomical observations and the collections of the naturalists aboard.",
      help="The best explorer ship before steam: fast, sturdy, able to escape most fights and to carry two people units, such as explorers or missionaries, to an unknown coast. It upgrades to the survey ship.",
      brief="A small, bluff-bowed three-masted wooden ship at anchor in a turquoise tropical bay, a rowing boat with officers in blue coats heading for a palm-fringed beach. A brass telescope glints on the quarterdeck."),
]

# Merge entries need no other row: from_ lists the live units that gain an upgrade edge; plus one wish of the brief.
EXTRA_MERGES = [('UNIT_OUTRIGGER', 'UNIT_HZ_LONGSHIP', 'the sea-explorer edge the brief asks for (Outrigger x14 -> Longship x45, pack batch UA)')]
LOST_ON_MERGE = ['CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier']


# ======================================================================================================== EDITS
def texts(u, t):
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')


def art_type(r):
    return 'ART_DEF_UNIT_HZ_' + r['t'][len('UNIT_HZ_'):]


def build(r):
    u = strip_ns(copy.deepcopy(LIVE[r['src']]))
    t = r['t']
    put(u, 'Type', t)
    texts(u, t)
    put(u, 'PrereqTech', r['tech'])
    put(u, 'iCost', r['cost'])
    if r['upg']:
        put(u, 'UnitUpgrades', upgrades(*r['upg']))
    k = t[len('UNIT_HZ_'):]
    a = art_type(r)
    if k == 'GRAIN_BARGE':
        cap = etree.Element('iInstanceCostModifier'); cap.text = '15'
        u.replace(child(u, 'iMaxPlayerInstances'), cap)
        put(u, 'DefaultUnitAI', 'UNITAI_MERCHANT')
        put(u, 'Advisor', 'ADVISOR_GROWTH')
        put(u, 'UnitAIs', unitais('UNITAI_MERCHANT'))
        drop(u, 'ObsoleteTech', 'iBaseTrade', 'iTradeMultiplier')
        put(u, 'iMoves', r['moves'])
        put(u, 'iBaseFoodChange', r['food'], after='iMoves')
        put(u, 'iCombat', r['combat'])
        drop(u, 'UnitUpgrades')                              # no later food boat exists (wish for batch MC)
        # coastal only until Astronomy, exactly as the medieval workboat and the cog (same place in the tag order)
        put(u, 'TerrainImpassableTypes', livecopy('UNIT_WORKBOAT_MIDDLE', 'TerrainImpassableTypes'), after='iBaseFoodChange')
        put(u, 'TerrainPassableTechs', livecopy('UNIT_WORKBOAT_MIDDLE', 'TerrainPassableTechs'), after='TerrainImpassableTypes')
        mesh(u, 1, 1, 0, [(1, a)])
    elif k == 'HOBELARS':
        put(u, 'iCombat', r['combat'])
        put(u, 'iWithdrawalProb', r['withdraw'])
        put(u, 'iPower', r['power'])
        mesh(u, 3, 3, 0, [(3, a)])
    elif k == 'SIEGE_MINERS':
        sub_swap(u, 'UNITCOMBAT_SIEGE_WOODEN', None)        # no engine to burn
        put(u, 'bIgnoreBuildingDefense', 1, after='bNoDefensiveBonus')
        remove_ai(u, 'UNITAI_COLLATERAL')
        drop(u, 'iCollateralDamage', 'iCollateralDamageLimit', 'iCollateralDamageMaxUnits')
        put(u, 'iCombat', r['combat'])
        put(u, 'iBombardRate', r['bombard'])
        put(u, 'iPower', r['power'])
        put(u, 'ObsoleteTech', 'TECH_MINE_WARFARE', after='UnitAIs')
        mesh(u, 2, 2, 0, [(2, a)])
    elif k in ('ASSARTERS', 'NAVVIES', 'PONTOON_TRAIN'):
        put(u, 'Capture', t)
        put(u, 'Builds', builds(*(r.get('blds') or MULE_BUILDS)))
        put(u, 'ObsoleteTech', r.get('obsolete', 'TECH_NITROGLYCERIN'))
        put(u, 'iBaseUpkeep', r['upkeep'])
        put(u, 'iWorkRate', r['workrate'])
        mesh(u, 2, 2, 0, [(2, a)])
        if r.get('promos'):
            put(u, 'FreePromotions', free_promos(*r['promos']), after='FormationType')
        if k == 'PONTOON_TRAIN':
            put(u, 'Advisor', 'ADVISOR_MILITARY')
            put(u, 'bMilitarySupport', 1, after='bWorkerTrade')
            mesh(u, 1, 1, 0, [(1, a)])
    elif k == 'BARBER_SURGEON':
        put(u, 'iCombat', r['combat'])
        put(u, 'iBaseUpkeep', r['upkeep'])
        put(u, 'iNumHealSupport', r['support'])
        hp, hpa, ha, haa = r['heal']
        heal = child(u, 'HealUnitCombatTypes')
        vals = [hp, hpa, ha, haa]
        nums = [e for e in heal.iter() if ln(e) in ('iHeal', 'iAdjacentHeal')]
        assert len(nums) == 4, nums
        for e, v in zip(nums, vals):
            e.text = str(v)
        amts = [e for e in child(u, 'PropertyManipulators').iter() if ln(e) == 'iAmountPerTurn']
        assert len(amts) == 2
        amts[0].text, amts[1].text = str(r['disease'][0]), str(r['disease'][1])
        put(u, 'iAsset', r['asset'])
        put(u, 'iPower', r['power'])
        put(u, 'ObsoleteTech', 'TECH_ELIXIRS_AND_TONICS', after='UnitAIs')
        mesh(u, 1, 1, 0, [(1, a)])
    elif k == 'MULE_TRAIN':
        put(u, 'Capture', t)
        sub_swap(u, 'UNITCOMBAT_WHEELED', None)            # pack animals, no wheels
        put(u, 'iBaseTrade', r['trade'])
        set_constant(u, r['hurry'])
        mesh(u, 1, 2, 0, [(2, a)])
    elif k == 'CONESTOGA_WAGON':
        put(u, 'Capture', t)
        sub_add(u, 'UNITCOMBAT_WHEELED', 'UNITCOMBAT_SIZE_HUGE')
        put(u, 'PrereqOrBuildings', livecopy('UNIT_SUPPLY_TRAIN', 'PrereqOrBuildings'))
        put(u, 'BonusType', 'BONUS_HORSE', after='PrereqTech')
        put(u, 'iBaseFoodChange', r['food'])
        put(u, 'ObsoleteTech', 'TECH_MOTORIZED_TRANSPORTATION', after='NotUnitAIs')
        mesh(u, 1, 1, 0, [(1, a)])
    elif k == 'HERRING_BUSS':
        put(u, 'Capture', t)
        put(u, 'iMoves', r['moves'])
        put(u, 'iWorkRate', r['workrate'])
        mesh(u, 1, 1, 0, [(1, a)])
    elif k == 'HORSE_ARTILLERY':
        sub_swap(u, 'UNITCOMBAT_MOTILITY_FOOT', 'UNITCOMBAT_MOTILITY_RIDING')
        sub_swap(u, 'UNITCOMBAT_SPEED_SLOW', 'UNITCOMBAT_SPEED_FAST')
        sub_add(u, 'UNITCOMBAT_MOUNT_HORSE', 'UNITCOMBAT_MOTILITY_RIDING')
        put(u, 'Capture', t)
        put(u, 'PrereqAndBuildings', buildings('PrereqAndBuildings', 'BUILDING_CANNON_FORGE', 'BUILDING_ANIMAL_TRAINER_HORSE'))
        put(u, 'iMoves', r['moves'])
        put(u, 'iCombat', r['combat'])
        put(u, 'iWithdrawalProb', r['withdraw'], after='iXPValueDefense')
        put(u, 'iPower', r['power'])
        mesh(u, 1, 1, 0, [(1, a)])
    elif k == 'SAPPERS':
        put(u, 'Capture', t)
        remove_ai(u, 'UNITAI_COLLATERAL')
        drop(u, 'iCollateralDamage', 'iCollateralDamageLimit', 'iCollateralDamageMaxUnits')
        put(u, 'PrereqAndBuildings', buildings('PrereqAndBuildings', 'BUILDING_SIEGE_WEAPONS_WORKSHOP'))
        put(u, 'iCombat', r['combat'])
        put(u, 'iBombardRate', r['bombard'])
        put(u, 'iPower', r['power'])
        put(u, 'ObsoleteTech', 'TECH_ARTILLERY', after='UnitAIs')
        mesh(u, 3, 3, 0, [(3, a)])
    elif k == 'PACKET_SHIP':
        sub_swap(u, 'UNITCOMBAT_STEAM_SHIPS', 'UNITCOMBAT_WOODEN_SHIPS')   # a sailing ship, as the carrack
        put(u, 'iMoves', r['moves'])
        put(u, 'iBaseTrade', r['trade'])
        put(u, 'iCombat', r['combat'])
        mesh(u, 1, 1, 0, [(1, a)])
    elif k == 'SURVEY_BARQUE':
        put(u, 'iMoves', r['moves'])
        put(u, 'iCombat', r['combat'])
        put(u, 'iWithdrawalProb', r['withdraw'], after='iXPValueDefense')
        put(u, 'iCargo', r['cargo'])
        put(u, 'iPower', r['power'])
        mesh(u, 1, 1, 0, [(1, a)])
    else:
        raise KeyError(k)
    return u


# ======================================================================================================== WRITERS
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


def wr(rel, lines):
    p = os.path.join(MB, *rel.split('/'))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='ascii', newline='\n').write('\n'.join(lines))


def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def main():
    built = [(r, build(r)) for r in UNITS]
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 8 batch MB: fourteen units of the Medieval and Renaissance eras (workers, caravans, boats of daily life, sea explorers, siege engineers, guns, a healer). Every unit is a clone of a live unit with a short list of edits; generated by HorizonsDev/staging/MB/_work/gen_mb.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r, u in built:
        out.append('\t\t<!-- %s: clone of %s -->' % (r['name'], r['src']))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    wr('Modules/Horizons/Horizons_MB_CIV4UnitInfos.xml', out)

    # merge entries: one per live unit that gains an upgrade edge
    merges = {}
    for r in UNITS:
        for src in r['from_']:
            merges.setdefault(src, []).append((r['t'], 'into %s' % r['name']))
    for src, tgt, why in EXTRA_MERGES:
        merges.setdefault(src, []).append((tgt, why))
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 8 batch MB: upgrade edges from live units into the new units (and Outrigger -> Longship). -->',
           '<!-- Sparse merge entries: Type + UnitUpgrades; CvUnitInfo::copyNonDefaults unites the UnitUpgrades lists, so every live upgrade stays. -->',
           '<!-- FormationType is restated as FORMATION_TYPE_DEFAULT (the engine then keeps the live value); CivilizationNames, ExtraHoverText, -->',
           '<!-- iAttackCombatModifier and iDefenseCombatModifier would be lost and are copied from the live entry where it has them. Generated by gen_mb.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for src in sorted(merges):
        live = LIVE[src]
        out.append('\t\t<!-- %s -->' % '; '.join('%s %s' % (t, w) for t, w in merges[src]))
        e = etree.Element('UnitInfo')
        ty = etree.SubElement(e, 'Type'); ty.text = src
        for tag in LOST_ON_MERGE:
            c = child(live, tag)
            if c is not None and tag in ('CivilizationNames', 'ExtraHoverText'):
                e.append(strip_ns(copy.deepcopy(c)))
        e.append(upgrades(*[t for t, w in merges[src]]))
        for tag in ('iAttackCombatModifier', 'iDefenseCombatModifier'):
            c = child(live, tag)
            if c is not None:
                e.append(strip_ns(copy.deepcopy(c)))
        f = etree.SubElement(e, 'FormationType'); f.text = 'FORMATION_TYPE_DEFAULT'
        ser(e, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    wr('Modules/Horizons/zDepend_Horizons_MB_CIV4UnitInfos.xml', out)

    # art defines
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 8 batch MB: unit art defines. Every model, animation and shadow is an existing one; only Type, Button and fScale are new -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for r, u in built:
        a = strip_ns(copy.deepcopy(ARTS[r['art_src']]))
        put(a, 'Type', art_type(r))
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % r['t'][len('UNIT_'):].lower())
        if r['scale'] != 1.0:
            sc = child(a, 'fScale')
            sc.text = '%.3g' % (float(sc.text) * r['scale'])
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (r['name'], r['art_src'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    wr('Modules/Horizons/Horizons_MB_CIV4ArtDefines_Unit.xml', out)

    # text
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for r, u in built:
        for key, val in (('TXT_KEY_%s' % r['t'], r['name']), ('TXT_KEY_%s_PEDIA' % r['t'], r['pedia']), ('TXT_KEY_%s_HELP' % r['t'], r['help'])):
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    wr('XML/GameText/Modules/Horizons/Horizons_MB_CIV4GameText.xml', out)

    # art requests
    rows = ['id\tkind\tsubject\tbrief']
    for r, u in built:
        rows.append('\t'.join([r['t'][len('UNIT_'):].lower(), 'icon', r['name'], esc(r['brief'] + ' Unit button, readable at 64 pixels.')]))
    wr('art_MB.tsv', rows + [''])

    for r, u in built:
        print('%-30s %-16s %-12s %-32s cost %4d  pedia %3d words' % (r['t'], r['name'], r['era'], r['tech'], r['cost'], len(r['pedia'].split())))
    print('units: %d   merge entries: %d' % (len(built), len(merges)))


if __name__ == '__main__':
    main()
