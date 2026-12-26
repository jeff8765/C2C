# -*- coding: utf-8 -*-
"""Generator for batch UC of round 11 "Grandeur": unit lines, Renaissance to Industrial (14 units).

Method of batches UA / MB / MC / UR / UB: every unit is a deep copy of a LIVE UnitInfo (the plan's `clone`, as the
game merges it - livexml_uc.py) with a short list of edits; every art define is a deep copy of the live art define of
the plan's `art_donor` (mesh group 0) with a new Type, Button and fScale (a re-scale; PRIMER 4.4).  Upgrade edges INTO
the new units from live units are sparse merge entries in zDepend_Horizons_UC_CIV4UnitInfos.xml (Type + UnitUpgrades
+ FormationType DEFAULT + any CivilizationNames / ExtraHoverText / iAttackCombatModifier / iDefenseCombatModifier the
live unit has, verbatim - PRIMER 4.0).

ONE table (the unit() blocks below + TEXT + HELP + ART_REQ) holds every name, number and text.  Re-run after any edit:
    python gen_uc.py
Technologies are resolved at RUN time (DECISIONS_R11 7.2): a slot with `prefer` takes that round-11 technology only
if content/r11/TECH_PLAN_R11.tsv holds it (round 11) AND its column lies strictly between the columns of the unit's
upgrade neighbours (round-11 grid, cols_uc.py); otherwise the live technology of the plan.  One upgrade source lies in
batch UB (Epibatai -> Sea Soldiers): batch UB carries that edge itself; its roles are read from staging/UB.

Writes: Modules/Horizons/Horizons_UC_CIV4UnitInfos.xml, Horizons_UC_CIV4ArtDefines_Unit.xml,
zDepend_Horizons_UC_CIV4UnitInfos.xml, XML/GameText/Modules/Horizons/Horizons_UC_CIV4GameText.xml, art_UC.tsv,
_work/units_UC.tsv (summary read by verify_uc.py)."""
import copy, csv, io, os, re, statistics, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
BB = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(BB, '..', '..'))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(R11, 'units', '_work'))
from livexml_uc import load, child, ln, strip_ns  # noqa: E402
import common as PL  # noqa: E402  (planner's live_units.pkl: tech columns, unit columns, generic test)
import cols_uc as C  # noqa: E402  (one grid: round-11 columns)

UNITS, ARTS, ORIGIN = load()
TCOL = dict((t, r['col']) for t, r in PL.T.items() if r['live'])
PLAN11 = C.PLAN11
BATCH, OTHER_B = 'UC', 'UB'   # OTHER_B: the author's other unit batch (cross-batch upgrade edges)

# ------------------------------------------------------------------ schema order (insert new tags at their place)
_raw = open(os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4UnitSchema.xml'), encoding='utf-8', errors='replace').read()
_m = re.search(r'<ElementType name="UnitInfo"[^>]*>(.*?)</ElementType>', _raw, re.S)
ORDER = re.findall(r'<element type="([^"]+)"', _m.group(1))
POS = dict((t, i) for i, t in enumerate(ORDER))


def X(s):
    return etree.fromstring(s.strip())


def put(el, tag, value):
    """Set leaf <tag>, or replace / insert a block (value = element). A new tag goes after the last child that the
    schema puts before it."""
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    p = POS.get(tag, 10 ** 6)
    anchor = None
    for c in el:
        if ln(c) and POS.get(ln(c), -1) < p:
            anchor = c
    if anchor is None:
        el.insert(1, new)
    else:
        anchor.addnext(new)


def drop(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is not None:
            el.remove(c)


def leaf(el, tag):
    c = child(el, tag)
    return (c.text or '').strip() if c is not None and not [k for k in c if ln(k)] else ''


def lst(outer, inner, items):
    return X('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


def unit_ais(*ais):
    return X('<UnitAIs>%s</UnitAIs>' % ''.join('<UnitAI><UnitAIType>%s</UnitAIType><bUnitAI>1</bUnitAI></UnitAI>' % a for a in ais))


def ais_of(el):
    c = child(el, 'UnitAIs')
    return [leaf(x, 'UnitAIType') for x in c if ln(x)] if c is not None else []


def add_ais(el, *ais):
    have = ais_of(el)
    put(el, 'UnitAIs', unit_ais(*(have + [a for a in ais if a not in have])))


def union_ais(el, *units):
    """role-union rule (brief notes 1.2): every UnitAIs entry of every source (live, or staged in the other batch)."""
    for s in units:
        src = UNITS.get(s)
        if src is None:
            src = (OTHER_STAGED or {}).get(s)
        if src is None:
            LOG.append('role union: %s not staged yet - re-run after its batch is' % s)
            continue
        add_ais(el, *ais_of(src))


def heal_block(pairs):
    return X('<HealUnitCombatTypes>%s</HealUnitCombatTypes>' % ''.join(
        '<HealUnitCombatType><UnitCombatType>%s</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal></HealUnitCombatType>'
        % p for p in pairs))


def prop_block(prop, city, plot):
    """PropertyManipulators of the live shape (PROPERTYSOURCE_CONSTANT on the city and on the plot)."""
    src = ('<PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType><PropertyType>%s</PropertyType>'
           '<GameObjectType>%s</GameObjectType><RelationType>RELATION_SAME_PLOT</RelationType><iAmountPerTurn>%d</iAmountPerTurn>'
           '</PropertySource>')
    return X('<PropertyManipulators>%s%s</PropertyManipulators>' % (src % (prop, 'GAMEOBJECT_CITY', city),
                                                                      src % (prop, 'GAMEOBJECT_PLOT', plot)))


def free_promos(*promos):
    return X('<FreePromotions>%s</FreePromotions>' % ''.join(
        '<FreePromotion><PromotionType>%s</PromotionType><bFreePromotion>1</bFreePromotion></FreePromotion>' % p for p in promos))


# ------------------------------------------------------------------ the plan rows (this batch; the other batch's rows for cross-batch edges)
_ROWS = list(csv.DictReader(io.open(os.path.join(R11, 'units', 'UNITS_PLAN_R11.tsv'), encoding='utf-8'), delimiter='\t'))
PLAN = dict((r['type'], r) for r in _ROWS if r['batch'] == BATCH)
OTHER = dict((r['type'], r) for r in _ROWS if r['batch'] == OTHER_B)
SPECS = []
LOG = []


def _other_staged():
    """the other batch's units as staged: Type -> element (None if it is not staged yet)."""
    p = os.path.join(HZ, 'staging', OTHER_B, 'Modules', 'Horizons', 'Horizons_%s_CIV4UnitInfos.xml' % OTHER_B)
    if not os.path.exists(p):
        return None
    out = {}
    for e in etree.parse(p, etree.XMLParser(remove_comments=True)).getroot().iter('{*}UnitInfo'):
        out[e.find('{*}Type').text.strip()] = strip_ns(e)
    return out


OTHER_STAGED = _other_staged()


def other_tech(t):
    if OTHER_STAGED and t in OTHER_STAGED:
        return leaf(OTHER_STAGED[t], 'PrereqTech')
    LOG.append('%s: batch %s not staged - its plan technology used' % (t, OTHER_B))
    return OTHER[t]['tech']


def ucol(t):
    for d in SPECS:
        if d['type'] == t:
            return d['col']
    if t in PLAN:
        return C.newcol(PLAN[t]['tech'])
    if t in OTHER:
        return C.newcol(other_tech(t))
    return C.ucol_new(t)


def unit(t, strength, cost, moves=None, prefer=None, scale=1.0, comment=''):
    """Common edits.  strength = iCombat; cost = iCost."""
    p = PLAN[t]
    src = p['clone']
    u = strip_ns(copy.deepcopy(UNITS[src]))
    u.attrib.clear()
    frm = [x for x in p['upgrades_from'].split() if x != '-']
    to = [x for x in p['upgrades_to'].split() if x != '-']
    d = dict(type=t, src=src, comment=comment, el=u, frm=frm, to=to, tech=p['tech'], prefer=prefer, scale=scale,
             donor=p['art_donor'], strength=strength, cost=cost, slot=p['slot'], name=p['name'])
    d['col'] = C.newcol(p['tech'])      # round-11 grid
    d['livecol'] = TCOL[p['tech']]      # live grid (for the median cost of live units)
    SPECS.append(d)
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    for tag in ('Help', 'Strategy', 'CivilizationNames', 'ExtraHoverText', 'UniqueNames', 'SupersedingUnits'):
        if child(u, tag) is not None:
            LOG.append('%s: dropped clone tag %s' % (t, tag))
            drop(u, tag)
    if leaf(u, 'Capture') == src:
        put(u, 'Capture', t)
    put(u, 'MapCategoryTypes', lst('MapCategoryTypes', 'MapCategoryType', p['map_categories'].split()))
    if to:
        put(u, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', to))
    else:
        drop(u, 'UnitUpgrades')
    old_s = int(leaf(u, 'iCombat') or 0)
    if strength or child(u, 'iCombat') is not None:
        put(u, 'iCombat', strength)
    put(u, 'iCost', cost)
    if moves is not None:
        put(u, 'iMoves', moves)
    pw = leaf(u, 'iPower')
    if pw and old_s > 1 and strength > 1:
        put(u, 'iPower', max(1, int(round(int(pw) * float(strength) / old_s))))
    return u


def tech_of(t):
    for e in SPECS:
        if e['type'] == t:
            return e['tech']
    if t in OTHER:
        return other_tech(t)
    return PL.U[t]['_tech']


def resolve_techs():
    """DECISIONS_R11 7.2, then PrereqTech / TechTypes / ObsoleteTech of every unit."""
    for d in SPECS:
        if d['prefer'] and d['prefer'] in PLAN11:
            pc = PLAN11[d['prefer']]
            lo = max([ucol(x) for x in d['frm']] or [0])
            hi = min([ucol(x) for x in d['to']] or [999])
            if lo < pc < hi:
                d['tech'], d['col'] = d['prefer'], pc
                LOG.append('%s: preferred %s (x%d) adopted (sources up to x%d, targets from x%d)' % (d['type'], d['prefer'], pc, lo, hi))
            else:
                LOG.append('%s: preferred %s at x%d not strictly between x%d and x%d - live %s kept'
                           % (d['type'], d['prefer'], pc, lo, hi, d['tech']))
        elif d['prefer']:
            LOG.append('%s: preferred %s not in TECH_PLAN_R11 - live %s kept (%s)' % (d['type'], d['prefer'], d['tech'],   # integration r11: the label
                       'final plan: the technology was dropped (DECISIONS_R11 18) - fallback' if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'TECH_PLAN_R11.final')) else 'PROVISIONAL'))
    for d in SPECS:
        u = d['el']
        put(u, 'PrereqTech', d['tech'])
        tt = child(u, 'TechTypes')
        if tt is not None:
            keep = [(c.text or '').strip() for c in tt if ln(c) and C.newcol((c.text or '').strip()) < d['col']]
            gone = [(c.text or '').strip() for c in tt if ln(c) and (c.text or '').strip() not in keep]
            if gone:
                LOG.append('%s: TechTypes %s dropped (not earlier than the main technology)' % (d['type'], ' '.join(gone)))
            if keep:
                put(u, 'TechTypes', lst('TechTypes', 'PrereqTech', keep))
            else:
                drop(u, 'TechTypes')
        if d['to']:
            put(u, 'ObsoleteTech', tech_of(d['to'][0]))
        else:
            drop(u, 'ObsoleteTech')


# ================================================================== THE TABLE (14 units)
# --- UC01 Renaissance x57 - Petardiers (demolition: Ancient Flamethrower x48 / Siege Miners x47 => Sappers x65 + Flame Pioneers x74)
u = unit('UNIT_HZ_PETARDIERS', 17, 400,   # plan s18 c420: s18 would equal its first target, the Sappers
         scale=1.0, comment='clone of UNIT_ANCIENT_FLAMETHROWER with the Siege Miners model; the Siege Miners bombard (role union); gunpowder, so sulphur')
union_ais(u, 'UNIT_HZ_SIEGE_MINERS')
put(u, 'iBombardRate', 18)
put(u, 'iCityAttack', 50)
put(u, 'BonusType', 'BONUS_SULPHUR')
put(u, 'iPower', 40)   # the Flamethrower's 105 scaled would give 149, far above the Sappers' 30 and the Flame Pioneers' 80

# --- UC02 Renaissance x62 - Sea Soldiers (marines: Epibatai x35 (batch UB) => Naval Brigade x72)
u = unit('UNIT_HZ_SEA_SOLDIERS', 21, 420,   # plan c400: 0.0525 per hammer, above 1.05 x the Naval Brigade's 0.0483
         scale=1.0, comment='clone of UNIT_MUSKETMAN; the Marine\'s amphibious free promotion; roles of the Epibatai (role union)')
union_ais(u, 'UNIT_HZ_EPIBATAI')
put(u, 'FreePromotions', free_promos('PROMOTION_AMPHIBIOUS'))

# --- UC03 Industrial x72 - Naval Brigade (marines: Sea Soldiers x62 => Marine x89)
u = unit('UNIT_HZ_NAVAL_BRIGADE', 29, 600, scale=1.0,
         comment='clone of UNIT_RIFLEMAN; the Marine\'s amphibious free promotion and default attack role; roles of the Sea Soldiers (role union)')
put(u, 'DefaultUnitAI', 'UNITAI_ATTACK')
add_ais(u, *ais_of([d for d in SPECS if d['type'] == 'UNIT_HZ_SEA_SOLDIERS'][0]['el']))
put(u, 'FreePromotions', free_promos('PROMOTION_AMPHIBIOUS'))

# --- UC04 Renaissance x64 - Veterinary Surgeons (veterinary: Field Veterinarian x59 =[17]=> Medical Veterinarian x76)
u = unit('UNIT_HZ_VETERINARY_SURGEONS', 8, 450, prefer='TECH_HZ_VETERINARY_SCHOOLS', scale=1.0,
         comment='clone of UNIT_FIELD_VET; heal and disease values between its neighbours; also trained beside a Veterinarian')
put(u, 'HealUnitCombatTypes', heal_block([('UNITCOMBAT_HEALS_AS_ANIMALS', 15, 2), ('UNITCOMBAT_HEALS_AS_PEOPLE', 7, 0)]))
put(u, 'PropertyManipulators', prop_block('PROPERTY_DISEASE', -7, -3))
put(u, 'PrereqOrBuildings', lst('PrereqOrBuildings', 'BuildingType',
                                ['BUILDING_FIELD_HOSPITAL', 'BUILDING_VETERINARIAN', 'BUILDING_HEALTHCARE_MEGACOMPLEX']))

# --- UC05 Renaissance x66 - Millwrights (repair: Gear Mechanic x52 =[21]=> Machinist x73)
u = unit('UNIT_HZ_MILLWRIGHTS', 8, 400, scale=1.05, comment='clone of UNIT_GEAR_MECHANIC; repair values between its neighbours')
put(u, 'HealUnitCombatTypes', heal_block([('UNITCOMBAT_HEALS_AS_MECHANICAL', 15, 2), ('UNITCOMBAT_HEALS_AS_AIRCRAFT', 4, 0)]))

# --- UC06 Industrial x77 - Palace Guard (imperial guard: Renaissance Imperial Guard x61 =[26]=> Modern Imperial Guard x87)
u = unit('UNIT_HZ_PALACE_GUARD', 42, 900, scale=1.0, comment='clone of UNIT_REN_IMP_GUARD; ammunition of its target, the Modern Imperial Guard')
put(u, 'PrereqBonuses', lst('PrereqBonuses', 'BonusType', ['BONUS_AMMUNITION']))

# --- UC07 Industrial x80 - Secret Service Agents (spies: Agent x71 =[18]=> Special Agent x89)
u = unit('UNIT_HZ_SECRET_SERVICE_AGENTS', 0, 640, scale=1.0, comment='clone of UNIT_AGENT; human-only like its clone (UNITAI_SPY)')
put(u, 'Help', 'TXT_KEY_UNIT_HZ_SECRET_SERVICE_AGENTS_HELP')

# --- UC08 Bootleggers: DROPPED in review (r11-rev-u1, per the coordinator's review task: keep only with a real window AND a role
# the Mobster Car lacks). On the new grid they come at Motorsports
# (x88), one column after the live Mobster Car (Motorized Transportation x87), and are its copy: the same gates
# (automobiles, Mob Storefront, ammunition / firearms / tires / petroleum), the same four free promotions, the same AI
# role (INFILTRATOR), the same cargo and the same target (the Robber), with 5 less strength and one more move.  A move is
# not a role the Mobster Car lacks, so the slot has no reason to exist.  The Thug keeps its live target alone.

# --- UC09 Industrial x81 - Safari Outfit (hunters: Market Hunters x72 =[23]=> Wildlife Capture Team x95)
u = unit('UNIT_HZ_SAFARI_OUTFIT', 21, 700, scale=1.0, comment='clone of UNIT_HZ_MARKET_HUNTERS')

# --- UC10 Industrial x75 - Rifle Grenadiers (grenades: Grenadier x64 =[23]=> Modern Grenadier x87)
u = unit('UNIT_HZ_RIFLE_GRENADIERS', 30, 600, scale=1.0, comment='clone of UNIT_GRENADIER; ammunition of its target, the Modern Grenadier')
put(u, 'BonusType', 'BONUS_AMMUNITION')
put(u, 'iPower', 48)

# --- UC11 Industrial x71 - Rocket Troop (rocket class empty from Ancient Hand Cannon x48 to Bazooka x89; -> Light Artillery x79)
u = unit('UNIT_HZ_ROCKET_TROOP', 24, 650,   # plan s26 c600: 0.0433 per hammer, above 1.05 x the Light Artillery's 0.0361
         prefer='TECH_HZ_WAR_ROCKETS', moves=2, scale=1.0,
         comment='clone of UNIT_CANNON with the Ancient Rocketeer model; horse artillery, so 2 moves like its target the Light Artillery')

# --- UC12 Industrial x83 - Steam Shovel Crew (workers: Industrial Era Worker x75 =[15]=> Modern Era Worker x90)
u = unit('UNIT_HZ_STEAM_SHOVEL_CREW', 0, 720, scale=1.1, comment='clone of UNIT_WORKER_INDUSTRIAL; work rate between its neighbours')
put(u, 'iWorkRate', 325)
# integration r11 (DECISIONS_R11 15): batch WN's land builds that the unit's era can reach - trainable x91 until its
# target (Modern Era Worker) hides it at x101: Village Tank, Summer Pasture, Tuntian, Saltpetre Beds and Cattle Ranch
# (Ranching x94); not Polder (Coastal Engineering x116).
_bl = child(u, 'Builds')
for _b in ('BUILD_HZ_VILLAGE_TANK', 'BUILD_HZ_SUMMER_PASTURE', 'BUILD_HZ_TUNTIAN', 'BUILD_HZ_SALTPETRE_BEDS',
           'BUILD_HZ_CATTLE_RANCH'):
    if _b not in [(c.text or '').strip() for c in _bl]:
        etree.SubElement(_bl, 'BuildType').text = _b

# --- UC13 Renaissance x58 - Opera Company (performers: Entertainer / Kuba Mask Dancers x49 => Vaudeville Troupe x81)
u = unit('UNIT_HZ_OPERA_COMPANY', 0, 330, scale=1.05,
         comment='clone of UNIT_ENTERTAINER (keeps its Entertain action); education between the Entertainer and the Kuba Mask Dancers')
put(u, 'PropertyManipulators', X('<PropertyManipulators><PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>'
                                 '<PropertyType>PROPERTY_EDUCATION</PropertyType><GameObjectType>GAMEOBJECT_CITY</GameObjectType>'
                                 '<RelationType>RELATION_SAME_PLOT</RelationType><iAmountPerTurn>4</iAmountPerTurn></PropertySource>'
                                 '</PropertyManipulators>'))
put(u, 'Help', 'TXT_KEY_UNIT_HZ_OPERA_COMPANY_HELP')

# --- UC14 Industrial x77 - Maxim Gun Section (machine guns: Gatling Gun x76 =[10]=> Trench Machine Gun x86)
u = unit('UNIT_HZ_MAXIM_GUN_SECTION', 30, 800, scale=1.0, comment='clone of UNIT_GATLING_GUN')

resolve_techs()


# ------------------------------------------------------------------ texts: name, Civilopedia; Help only where noted
TEXT = {
 'UNIT_HZ_PETARDIERS': ("Petardiers",
  "The petard, invented in France in 1579 during the wars of religion, was a small bomb for breaching gates and walls: a bell-shaped or box-shaped case of brass or iron holding two or three kilograms of gunpowder, fixed to a heavy base of wood or iron called the madrier. Hung on a gate by hooks and rings and fired by a slow match, it blew a hole through which the assault troops could pour. The petardier had to reach the gate under fire and light the fuse within arm's length, which made the work exceedingly dangerous. Shakespeare's Hamlet speaks of the enginer hoist with his own petard; an enginer was a military engineer or sapper, a man who worked with mines, grenades and siege engines. The name outlived the weapon: in the Second World War a spigot mortar that threw a heavy demolition charge against bunkers was called the petard."),
 'UNIT_HZ_SEA_SOLDIERS': ("Sea Soldiers",
  "The first permanent corps of soldiers raised to serve at sea date from the sixteenth and seventeenth centuries, when navies began to need trained infantry for boarding, for landing parties and for keeping order aboard. In 1537 the emperor Charles V permanently assigned the Old Sea Companies of Naples to the Spanish galley squadrons of the Mediterranean, the beginning of the Spanish marines and the oldest marine unit still in existence. In England the Duke of York and Albany's Maritime Regiment of Foot, soon known as the Admiral's Regiment, was formed on 28 October 1664 with twelve hundred men from the trained bands of London, the founding date of the Royal Marines. The Dutch Republic raised its Regiment de Marine on 10 December 1665, and in June 1667 it played a prominent part in the raid on the Medway. With musket and sword such men fought from the decks in close action and went ashore with the ships' boats."),
 'UNIT_HZ_NAVAL_BRIGADE': ("Naval Brigade",
  "A naval brigade was a body of sailors and marines landed from a fleet to fight ashore, often dragging their ships' guns with them. Between 1850 and 1914 the Royal Navy fought only one action at sea, so much of its war service was ashore, and its seamen were trained for land fighting at the gunnery school in Portsmouth. In the Crimean War a naval brigade served in the siege of Sevastopol, where Captain William Peel threw a burning shell back over the parapet. During the Indian rebellion of 1857 Peel led the men and guns of HMS Shannon inland, and his brigade fought at the relief of Lucknow, where he was wounded. In October 1899 sailors of HMS Terrible and HMS Powerful dragged naval guns across the rough country of Natal for the relief of Ladysmith, and naval brigades fought the Boxers in China in 1900; the field gun competition of the Royal Navy kept the memory alive."),
 'UNIT_HZ_VETERINARY_SURGEONS': ("Veterinary Surgeons",
  "Veterinary medicine became a profession in the eighteenth century, when cattle plagues swept Europe and armies depended on vast numbers of horses. Claude Bourgelat, head of the academy of horsemanship at Lyon, founded the first veterinary school in the world there in the early 1760s, above all to fight the cattle plague, rinderpest; a second school followed at Alfort near Paris in 1765. Other countries copied them. In London a group led by Granville Penn founded the Veterinary College in 1791, with a principal brought from the Lyon school, and in 1796 John Shipp became the first qualified veterinary surgeon to join the British Army. The new schools brought dissection, anatomy and clinical teaching to the treatment of animals, replaced the farrier's lore with diagnosis, and trained the men who led the long fight against the cattle plague."),
 'UNIT_HZ_MILLWRIGHTS': ("Millwrights",
  "Before engineering was a profession, the millwright was the all-round mechanic of the countryside: he designed, built and repaired water mills, windmills and pumps and the gearing that connected them, working in timber, stone and iron. John Smeaton, the first to call himself a civil engineer, tested model water wheels and windmill sails for years, and his paper of 1759 on the powers of water and wind to turn mills won the Copley Medal and explained why an overshot wheel served better than an undershot one. James Brindley of Derbyshire, apprenticed to a millwright at seventeen, built the Bridgewater Canal, opened in 1761, for the Duke of Bridgewater's coal. From the millwrights' trade came a generation of mechanical engineers, among them William Fairbairn, who served as an apprentice millwright at Newcastle upon Tyne. Their skills spread with the mills and factories of the Industrial Revolution."),
 'UNIT_HZ_PALACE_GUARD': ("Palace Guard",
  "The monarchies of the nineteenth century kept guard regiments that were both elite troops and a display of the dynasty. In Russia the Imperial Guard grew from the Preobrazhensky and Semyonovsky regiments raised by Peter the Great into an elite corps of every arm, most of it stationed in and around the capital, Saint Petersburg, and still linked closely to the imperial family. The Prussian Guards Corps, headquartered in Berlin with its regiments in the city, Potsdam and nearby towns, fought at Koniggratz in 1866, and on 18 August 1870 it stormed the French position at Saint-Privat in the largest battle of the war with France. Such regiments mounted the guard at the palace in full dress, escorted the sovereign on state occasions and stood as the last reserve in war. The Russian Guard was disbanded after the revolution of 1917, the Prussian Guards Corps with the demobilisation that followed the First World War."),
 'UNIT_HZ_SECRET_SERVICE_AGENTS': ("Secret Service Agents",
  "Permanent civilian intelligence services were a creation of the decades before the First World War. The Russian secret police, the Okhrana, kept a Foreign Agency to watch revolutionary exiles abroad, with its centre in Paris, where its chief agent Pyotr Rachkovsky was based from 1884 to 1902. In Britain the War Office and the Admiralty founded the Secret Service Bureau on 1 October 1909 and chose two officers, Vernon Kell and Mansfield Cumming, to head it; its work soon split into two departments that grew into the services later known as MI5 and MI6. Cumming signed his letters with his initial, C, in green ink, and the chief of the foreign service is still called C. Officers of such services recruited informants, ran networks of agents in foreign ports and capitals, opened mail and broke codes, and their files became a lasting instrument of the state."),
 'UNIT_HZ_SAFARI_OUTFIT': ("Safari Outfit",
  "Safari, the Swahili word for a journey, from the Arabic safar, came to mean an overland journey to hunt or watch wild animals, above all in East Africa. A safari was a moving camp, whose porters, gun-bearers, tent men, guides and askari guards carried the loads and kept the camp, and outfitters equipped the parties and created the clothing that still bears the name. The most famous expedition of its age set out in 1909, when the former American president Theodore Roosevelt landed at Mombasa with a party sponsored by the Smithsonian Institution; by its end in 1910 it had collected more than eleven thousand animal specimens for museums, which took the Smithsonian's naturalists eight years to catalogue. In time the camera replaced the rifle, and most safaris now travel to watch and photograph wildlife."),
 'UNIT_HZ_RIFLE_GRENADIERS': ("Rifle Grenadiers",
  "A rifle grenade is fired from an infantry rifle, which lets a soldier send a bomb much farther than he could throw it. Cup-shaped dischargers on flintlock muskets had been tried in the eighteenth century, but the modern weapon began in 1908, when the British engineer Frederick Marten Hale patented the rod grenade: a rod fixed to the grenade went down the barrel of a service rifle and was driven out by a blank cartridge. The trench warfare of the First World War brought rifle grenades into wide use. The French V-B grenade, named after its inventors Viven and Bessieres, was fired from a launcher on the muzzle by an ordinary cartridge: the bullet passed through a channel in the grenade and struck a plate that lit its fuse, while the muzzle blast threw it some two hundred yards. Grenade launchers and light rockets have since largely taken their place."),
 'UNIT_HZ_ROCKET_TROOP': ("Rocket Troop",
  "Britain met iron-cased war rockets in India, where the armies of Mysore used them against the East India Company, and several were sent home after 1799. From 1804 William Congreve developed his own at the laboratory of the Woolwich Arsenal: iron cases on long guiding sticks, from six-pounders for the field to great rockets for bombardment. In 1807 about three hundred of them were fired into Copenhagen with some fourteen thousand bombs and shells, to set the city on fire. Light and quick to set up, rockets needed no heavy guns, and every third horse artilleryman could carry a launching trough. In June 1813 Captain Richard Bogue's detachment became the Rocket Brigade, and at the Battle of Leipzig on 18 October it attacked the French-held village of Paunsdorf; Bogue was killed in the action. Its salvos made horses bolt and infantry scatter, and from 1 January 1814 the unit was the 2nd Rocket Troop of the Royal Horse Artillery."),
 'UNIT_HZ_STEAM_SHOVEL_CREW': ("Steam Shovel Crew",
  "The steam shovel, a bucket on an arm swung by a steam engine, was invented by William Otis, who patented it in the United States in 1839, and it was first used to dig cuttings for the expanding railways. It did the work of dozens of men with picks and barrows, but it needed a crew of at least three, an engineer, a fireman and a ground man, and workers to lay the temporary rails on which it moved. At the Panama Canal one hundred and two steam shovels worked through the decade-long dig; in the Culebra Cut through the continental divide they loaded spoil trains that at the busiest times ran almost every minute, and shovel crews raced each other to move the most earth. The open-pit mines that began at Bingham Canyon in Utah made the shovel a tool of mining on a giant scale; that pit is now one of the largest man-made excavations in the world."),
 'UNIT_HZ_OPERA_COMPANY': ("Opera Company",
  "Opera was born in Italy at the end of the sixteenth century among the humanists of Florence and at the courts of princes: Peri's Euridice of 1600 is the first opera score to survive, and Monteverdi composed his Orfeo for the court of Mantua in 1607. Opera did not stay a court entertainment for long. In 1637 the Teatro San Cassiano in Venice opened as the first public opera house, with a season, often in carnival time, paid for by the sale of tickets, and companies of singers, players and stage painters began to travel from city to city. The heroes were sung by castrati, and singers such as Farinelli, Senesino and Faustina Bordoni were in demand throughout Europe as Italian opera ruled every stage except the French. Handel's Rinaldo, first performed in London in 1711 by an all-Italian company, was the first Italian opera written for the London stage."),
 'UNIT_HZ_MAXIM_GUN_SECTION': ("Maxim Gun Section",
  "The Maxim gun, invented by Hiram Maxim in 1884 in his workshop in Hatton Garden, London, was the first fully automatic machine gun: the recoil of each shot ejected the spent case and loaded the next round, so that one water-cooled barrel could fire about six hundred rounds a minute, as much as sixty riflemen of the day, and keep it up far longer than an air-cooled gun. Besides the gunner it needed a crew to carry ammunition and water, spot targets and reload. A German expedition to East Africa received the first guns in 1888, and in colonial wars a few of them could stop massed attacks: at Omdurman on 2 September 1898 the Anglo-Egyptian army, with Maxims and artillery, killed about twelve thousand men of the Mahdist army for a few dozen dead of its own. That machine guns had changed war was only fully learned, at terrible cost, in the First World War."),
}

HELP = {
 'UNIT_HZ_SECRET_SERVICE_AGENTS': "Spy of the Industrial era; upgrades to the Special Agent. Human players only: the AI never trains spies.",
 'UNIT_HZ_OPERA_COMPANY': "Keep it in a city for a steady gain in education, or stage a performance (Entertain) for culture in the city and a shorter anarchy. Most performances end the company's tour and the unit is used up; about one in five is so acclaimed that the company stays together and gains experience. Upgrades to the Vaudeville Troupe.",
}

# ------------------------------------------------------------------ art requests (one icon each; the painter never reads the pedia)
ART_REQ = {
 'UNIT_HZ_PETARDIERS': "A soldier in a steel breastplate pressing a black bell-shaped petard on a plank against a studded wooden town gate, a smoking slow match in his hand. Iron black, oak brown, orange spark.",
 'UNIT_HZ_SEA_SOLDIERS': "A seventeenth-century marine in a yellow coat and broad hat with a musket, standing at the rail of a wooden warship with sails and rigging behind him. Yellow coat, dark wood, grey sea.",
 'UNIT_HZ_NAVAL_BRIGADE': "Sailors in straw hats and blue jackets hauling a large naval gun on a wooden field carriage by ropes across dusty ground. Navy blue, white straw, sandy brown.",
 'UNIT_HZ_VETERINARY_SURGEONS': "An eighteenth-century veterinary surgeon in a long coat and tricorne listening at the flank of a cavalry horse, an anatomy chart of a horse on an easel behind. Bay horse, dark green coat, parchment.",
 'UNIT_HZ_MILLWRIGHTS': "A millwright with a mallet fitting a large wooden cogwheel inside a mill, the spokes of a water wheel turning behind him. Timber brown, iron grey, blue-green water.",
 'UNIT_HZ_PALACE_GUARD': "A nineteenth-century guardsman in a tall bearskin or spiked helmet and a dark green coat with gold braid, rifle at the shoulder, in front of a palace gate. Dark green, gold, white.",
 'UNIT_HZ_SECRET_SERVICE_AGENTS': "A man in a bowler hat and overcoat in a foggy gas-lit street holding a sealed envelope, a single letter C in green ink on it. Fog grey, gas-lamp yellow, green ink.",
 'UNIT_HZ_SAFARI_OUTFIT': "A safari column on the savanna: a hunter in a pith helmet with a rifle leading a line of porters carrying loads on their heads, an acacia tree and a distant giraffe. Khaki, golden grass, acacia green.",
 'UNIT_HZ_RIFLE_GRENADIERS': "A First World War soldier in a steel helmet kneeling in a trench and firing a rifle at a steep angle, a grenade in a cup on its muzzle leaving a smoke trail. Horizon blue, mud brown, grey smoke.",
 'UNIT_HZ_ROCKET_TROOP': "A Napoleonic-era horse artilleryman setting a long-sticked iron rocket on a tripod frame, another rocket streaking away with a fiery trail. Dark blue uniform, orange flame, grey sky.",
 'UNIT_HZ_STEAM_SHOVEL_CREW': "A big steam shovel on rails with a tall smokestack biting a toothed bucket into a terraced rock cutting, a worker on its platform. Black iron, white steam, red-brown rock.",
 'UNIT_HZ_OPERA_COMPANY': "A baroque stage with painted clouds and columns, a singer in an elaborate costume with arms raised, candle footlights in front. Gold, crimson curtains, warm candlelight.",
 'UNIT_HZ_MAXIM_GUN_SECTION': "A water-jacketed machine gun on a wheeled carriage with a belt of cartridges, two soldiers in khaki and pith helmets crouching beside it on a desert ridge. Khaki, brass, sandy ochre.",
}


# ------------------------------------------------------------------ writers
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


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines))


HZM = os.path.join(BB, 'Modules', 'Horizons')


def art_type(d):
    return 'ART_DEF_UNIT_' + d['type'][len('UNIT_'):]


def remesh(d):
    """Mesh groups of the art donor; group 0's early art define becomes the unit's own (the button)."""
    donor_mg = strip_ns(copy.deepcopy(child(UNITS[d['donor']], 'UnitMeshGroups')))
    first = True
    for g in donor_mg:
        if ln(g) != 'UnitMeshGroup':
            continue
        if first:
            for tag in ('MiddleArtDefineTag', 'LateArtDefineTag'):
                drop(g, tag)
            e = child(g, 'EarlyArtDefineTag')
            d['donor_art'] = (e.text or '').strip()
            e.text = art_type(d)
            first = False
    put(d['el'], 'UnitMeshGroups', donor_mg)


def write_units():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11 "Grandeur", batch UC: unit lines, Renaissance to Industrial. Every unit is a copy of a live unit of the same role with a short list of edits (staging/UC/notes_UC.md) and reuses a live model; generated by _work/gen_uc.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for d in SPECS:
        out.append('\t\t<!-- %s: %s -->' % (TEXT[d['type']][0].replace("'", ''), d['comment'].replace("'", '')))
        ser(d['el'], 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(HZM, 'Horizons_UC_CIV4UnitInfos.xml'), out)


MERGE_RESTATE = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')


def write_merges():
    targets = {}
    new = set(d['type'] for d in SPECS)
    for d in SPECS:
        for live in d['frm']:
            if live not in new and live in UNITS:     # a source in the other batch carries the edge itself
                targets.setdefault(live, []).append(d['type'])
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch UC: upgrade edges from live units INTO the new UC units. -->',
           '<!-- Sparse merge entries: Type + UnitUpgrades (lists are united, CvUnitInfo::copyNonDefaults) + FormationType restated as -->',
           '<!-- FORMATION_TYPE_DEFAULT (the engine then keeps the live value) + any of CivilizationNames / ExtraHoverText / -->',
           '<!-- iAttackCombatModifier / iDefenseCombatModifier the live unit has, verbatim (PRIMER_R11 4.0). Generated by _work/gen_uc.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for live in sorted(targets):
        src = UNITS[live]
        e = etree.Element('UnitInfo')
        etree.SubElement(e, 'Type').text = live
        for tag in MERGE_RESTATE:
            c = child(src, tag)
            if c is not None:
                e.append(strip_ns(copy.deepcopy(c)))
        e.append(lst('UnitUpgrades', 'UnitType', targets[live]))
        etree.SubElement(e, 'FormationType').text = 'FORMATION_TYPE_DEFAULT'
        ser(e, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(HZM, 'zDepend_Horizons_UC_CIV4UnitInfos.xml'), out)
    return targets


def write_arts():
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch UC: unit art defines. Every model, animation and shadow is a live one; new are the Type, the Button and fScale (a re-scale of the donor) -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for d in SPECS:
        a = strip_ns(copy.deepcopy(ARTS[d['donor_art']]))
        a.attrib.clear()
        put_art = lambda tag, val: (child(a, tag).__setattr__('text', val) if child(a, tag) is not None
                                    else etree.SubElement(a, tag).__setattr__('text', val))
        put_art('Type', art_type(d))
        put_art('Button', 'Art/Interface/Buttons/Horizons/%s.dds' % d['type'][len('UNIT_'):].lower())
        old = float(leaf(a, 'fScale') or 1.0)
        d['fscale'] = ('%.3f' % (old * d['scale'])).rstrip('0').rstrip('.')
        put_art('fScale', d['fscale'])
        out.append('\t\t<!-- %s: clone of %s (model %s), fScale %.2f x %.2f -->' % (
            TEXT[d['type']][0].replace("'", ''), d['donor_art'], leaf(a, 'NIF'), old, d['scale']))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(HZM, 'Horizons_UC_CIV4ArtDefines_Unit.xml'), out)


def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s.replace('"', '&quot;')


def write_text():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for d in SPECS:
        t = d['type']
        name, pedia = TEXT[t]
        keys = [('TXT_KEY_%s' % t, name), ('TXT_KEY_%s_PEDIA' % t, pedia)]
        if t in HELP:
            keys.append(('TXT_KEY_%s_HELP' % t, HELP[t]))
        for key, val in keys:
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    write(os.path.join(BB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UC_CIV4GameText.xml'), out)


def write_art_requests():
    rows = ['id\tkind\tsubject\tbrief']
    for d in SPECS:
        t = d['type']
        rows.append('\t'.join([t[len('UNIT_'):].lower(), 'icon', '%s (unit)' % TEXT[t][0],
                               esc(ART_REQ[t] + ' Unit button: one clear silhouette that reads at small size.')]))
    write(os.path.join(BB, 'art_UC.tsv'), rows + [''])


def median_cost(domain, col):
    v = [PL.num(r.get('iCost')) for r in PL.U.values() if PL.generic(r) and r.get('Domain') == domain
         and r['_col'] is not None and abs(r['_col'] - col) <= 2]
    if not v:
        v = [PL.num(r.get('iCost')) for r in PL.U.values() if PL.generic(r) and r.get('Domain') == domain
             and r['_col'] is not None and abs(r['_col'] - col) <= 5]
    return (statistics.median(v), len(v)) if v else (None, 0)


def write_summary(targets):
    rows = ['slot\ttype\tname\tclone\ttech\tcol\tobsolete\tcombat\tdomain\tcost\tstrength\tmoves\tupgrades\tfrom\tmerged_from\tart\tdonor_art\tfscale\tmedian_cost']
    for d in SPECS:
        u = d['el']
        ups = [c.text for c in child(u, 'UnitUpgrades') if ln(c)] if child(u, 'UnitUpgrades') is not None else []
        mc, n = median_cost(leaf(u, 'Domain'), d['livecol'])
        d['median'] = mc
        rows.append('\t'.join(str(x) for x in [d['slot'], d['type'], TEXT[d['type']][0], d['src'], d['tech'], d['col'],
                                                leaf(u, 'ObsoleteTech'), leaf(u, 'Combat'), leaf(u, 'Domain'), leaf(u, 'iCost'),
                                                d['strength'], leaf(u, 'iMoves'), ','.join(ups), ','.join(d['frm']),
                                                ','.join(x for x in d['frm'] if x in targets), art_type(d), d['donor_art'],
                                                d['fscale'], '%s' % (mc if mc is not None else '-')]))
    write(os.path.join(HERE, 'units_UC.tsv'), rows + [''])


if __name__ == '__main__':
    for d in SPECS:
        remesh(d)
    write_units()
    targets = write_merges()
    write_arts()
    write_text()
    write_art_requests()
    write_summary(targets)
    for x in LOG:
        print('NOTE ' + x)
    for x in sorted(C.MISSING):
        print('NOTE %s not in the round-11 grid (weave\\grid_after.tsv): live column used' % x)
    for d in SPECS:
        print('%s %-36s %-28s x%-3d c%-4d s%-3d median %-6s pedia %3d words' % (
            d['slot'], d['type'], d['tech'], d['col'], d['cost'], d['strength'], d['median'], len(TEXT[d['type']][1].split())))
    print('units:', len(SPECS), ' art defines:', len(SPECS), ' merge entries:', len(targets))
