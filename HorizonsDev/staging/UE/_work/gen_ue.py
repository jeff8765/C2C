# -*- coding: utf-8 -*-
"""Generator for batch UE of round 11 "Grandeur": unit lines of the Nanotech, Transhuman and Stellar eras (18 units,
Earth and space) plus the plan's merge-only upgrade edges into live armour.

Method of batches UA / MB / MC / UR: every unit is a deep copy of a LIVE UnitInfo (the plan's `clone`, as the game
merges it - livexml_ue.py) with a short list of edits; every art define is a deep copy of the live art define of the
plan's `art_donor` (mesh group 0) with a new Type, Button and fScale (a re-scale; PRIMER 4.4).  Upgrade edges INTO the
new units from live units, and the merge-only edges between live units (MERGE_ONLY), are sparse merge entries in
zDepend_Horizons_UE_CIV4UnitInfos.xml (Type + UnitUpgrades + FormationType DEFAULT + any CivilizationNames /
ExtraHoverText / iAttackCombatModifier / iDefenseCombatModifier the live unit has, verbatim - PRIMER 4.0).

ONE table (the SPEC blocks below + TEXT + HELP + ART_REQ + MERGE_ONLY) holds every name, number and text.  Re-run:
    python gen_ue.py
Technologies are resolved at RUN time (DECISIONS_R11 7.2): a slot with `prefer` takes that round-11 technology only
if content\\r11\\TECH_PLAN_R11.tsv holds it (round 11) AND its column lies strictly between the columns of the unit's
upgrade neighbours; otherwise the live technology of the plan.  Columns are compared on the round-11 grid
(cols_ue.py, weave\\grid_after.tsv).  Costs are the plan's numbers except where notes_UE.md 3 says why.

Writes: Modules/Horizons/Horizons_UE_CIV4UnitInfos.xml, Horizons_UE_CIV4ArtDefines_Unit.xml,
zDepend_Horizons_UE_CIV4UnitInfos.xml, XML/GameText/Modules/Horizons/Horizons_UE_CIV4GameText.xml, art_UE.tsv,
_work/units_UE.tsv (summary read by verify_ue.py)."""
import copy, csv, io, os, re, statistics, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
UE = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(UE, '..', '..'))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(R11, 'units', '_work'))
from livexml_ue import load, child, ln, strip_ns  # noqa: E402
import common as PL  # noqa: E402  (planner's live_units.pkl: tech columns, unit columns, generic test)
import cols_ue as C  # noqa: E402  (one grid: round-11 columns)

UNITS, ARTS, ORIGIN = load()
TCOL = dict((t, r['col']) for t, r in PL.T.items() if r['live'])
PLAN11 = C.PLAN11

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


def heal_block(pairs):
    return X('<HealUnitCombatTypes>%s</HealUnitCombatTypes>' % ''.join(
        '<HealUnitCombatType><UnitCombatType>%s</UnitCombatType><iHeal>%d</iHeal><iAdjacentHeal>%d</iAdjacentHeal></HealUnitCombatType>'
        % p for p in pairs))


def between_manipulators(el, a, b):
    """Every iAmountPerTurn of el's PropertyManipulators = the mean of the same entry in live units a and b (same shape)."""
    va = [int(x.text) for x in child(UNITS[a], 'PropertyManipulators').iter() if ln(x) == 'iAmountPerTurn']
    vb = [int(x.text) for x in child(UNITS[b], 'PropertyManipulators').iter() if ln(x) == 'iAmountPerTurn']
    mine = [x for x in child(el, 'PropertyManipulators').iter() if ln(x) == 'iAmountPerTurn']
    assert len(va) == len(vb) == len(mine), (a, b)
    for x, p, q in zip(mine, va, vb):
        x.text = str(int(round((p + q) / 2.0)))


# ------------------------------------------------------------------ the plan rows
PLAN = dict((r['type'], r) for r in csv.DictReader(io.open(os.path.join(R11, 'units', 'UNITS_PLAN_R11.tsv'), encoding='utf-8'),
                                                     delimiter='\t') if r['batch'] == 'UE')
SPECS = []
LOG = []


def ucol(t):
    for d in SPECS:
        if d['type'] == t:
            return d['col']
    if t in PLAN:
        return C.newcol(PLAN[t]['tech'])
    return C.ucol_new(t)


MIN_WINDOW = 8   # DECISIONS_R11 10 (last ruling): trainable for at least 8 columns before all upgrade targets exist


def unit(t, strength, cost, moves=None, prefer=None, scale=1.1, comment='', help_=False, tech=None, drop_from=()):
    """Common edits.  strength = iCombat; cost = iCost.
    tech = reviewer's re-timing (a live technology in place of the plan's `tech`, 8-column rule);
    drop_from = plan `upgrades_from` sources whose merge edge the reviewer withdrew (8-column rule)."""
    p = PLAN[t]
    src = p['clone']
    u = strip_ns(copy.deepcopy(UNITS[src]))
    u.attrib.clear()
    frm = [x for x in p['upgrades_from'].split() if x != '-' and x not in drop_from]
    to = [x for x in p['upgrades_to'].split() if x != '-']
    tech = tech or p['tech']
    d = dict(type=t, src=src, comment=comment, el=u, frm=frm, to=to, tech=tech, prefer=prefer, scale=scale,
             donor=p['art_donor'], strength=strength, cost=cost, slot=p['slot'], name=p['name'], help=help_)
    d['col'] = C.newcol(tech)      # round-11 grid
    d['livecol'] = TCOL[tech]      # live grid (for the median cost of live units)
    SPECS.append(d)
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    for tag in ('Help', 'Strategy', 'CivilizationNames', 'ExtraHoverText', 'UniqueNames', 'SupersedingUnits'):
        if child(u, tag) is not None:
            LOG.append('%s: dropped clone tag %s' % (t, tag))
            drop(u, tag)
    if help_:
        put(u, 'Help', 'TXT_KEY_%s_HELP' % t)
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


def resolve_techs():
    """DECISIONS_R11 7.2, then PrereqTech / TechTypes / ObsoleteTech of every unit."""
    for d in SPECS:
        if d['prefer'] and d['prefer'] in PLAN11:
            pc = C.newcol(d['prefer'])
            lo = max([ucol(x) for x in d['frm']] or [0])
            hi = min([ucol(x) for x in d['to']] or [999])
            hide = max([ucol(x) for x in d['to']] or [999])
            if lo < pc < hi and hide - pc >= MIN_WINDOW:
                d['tech'], d['col'] = d['prefer'], pc
                LOG.append('%s: preferred %s (x%d) adopted' % (d['type'], d['prefer'], pc))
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
            first = d['to'][0]
            ot = None
            for e in SPECS:
                if e['type'] == first:
                    ot = e['tech']
            put(u, 'ObsoleteTech', ot or PL.U[first]['_tech'])
        else:
            drop(u, 'ObsoleteTech')


# ================================================================== THE TABLE (18 units)
# --- UE01 Nanotech - Nanomedic Team (medics: Medical Lab Technician =>  Suspended Animation Team)
u = unit('UNIT_HZ_NANOMEDIC_TEAM', 85, 3600, scale=1.0, comment='clone of UNIT_MEDICAL_LAB_TECH; healing and disease control between its two line neighbours')
put(u, 'HealUnitCombatTypes', heal_block([('UNITCOMBAT_HEALS_AS_PEOPLE', 38, 21), ('UNITCOMBAT_HEALS_AS_ANIMALS', 33, 15)]))
put(u, 'iNumHealSupport', 15)
between_manipulators(u, 'UNIT_MEDICAL_LAB_TECH', 'UNIT_HZ_SUSPENDED_ANIMATION_TEAM')

# --- UE02 Transhuman - Coilgun Battery (siege: Walker / Levitation Artillery => Free-Electron Laser Battery)
u = unit('UNIT_HZ_COILGUN_BATTERY', 190, 5700, scale=1.1,   # review: c5600 -> 5700, per hammer 1.06 x the Walker once the Levitation edge went
         comment='clone of UNIT_LEVITATION_ARTILLERY',
         drop_from=('UNIT_LEVITATION_ARTILLERY',))   # review r11-rev-u2: the live Levitation Artillery x148 would be hidden at x154 (6 columns); it stays a line end
put(u, 'iBombardRate', 25)

# --- UE03 Stellar - Free-Electron Laser Battery (siege line end)
u = unit('UNIT_HZ_FREE_ELECTRON_LASER_BATTERY', 240, 9000, scale=1.25, comment='clone of UNIT_LEVITATION_ARTILLERY')
put(u, 'iBombardRate', 30)

# --- UE04 Transhuman - Laser Point-Defence Battery (ground air defence: EMP SAM Infantry => -)
u = unit('UNIT_HZ_LASER_POINT_DEFENCE', 190, 5800, scale=1.1, comment='clone of UNIT_SPACE_SAM_INFANTRY')
put(u, 'iInterceptionProbability', 80)

# --- UE05 Transhuman - Assault Drone Swarm (rotary wing: Droid Helicopter => -)
u = unit('UNIT_HZ_ASSAULT_DRONE_SWARM', 190, 6000, moves=7, scale=0.85, comment='clone of UNIT_DROID_HELICOPTER')

# --- UE06 Transhuman - Smart Dust Sensor Cloud (land recon: Quadruped Scout => -)
u = unit('UNIT_HZ_SMART_DUST_CLOUD', 100, 4500, moves=5, scale=0.8, comment='clone of UNIT_HZ_QUADRUPED_SCOUT; microchips instead of service robots')
put(u, 'BonusType', 'BONUS_MICROCHIPS')

# --- UE07 Nanotech - Swarm Builders (workers: Robotic Work Crew => Android Servitor)
u = unit('UNIT_HZ_SWARM_BUILDERS', 0, 2800, prefer='TECH_HZ_SWARM_ROBOTICS', scale=0.9, comment='clone of UNIT_HZ_ROBOTIC_WORK_CREW')
put(u, 'iWorkRate', 460)

# --- UE08 Transhuman - Utility Fog Crew (workers: Android Servitor => Nanofactory Crew)
u = unit('UNIT_HZ_UTILITY_FOG_CREW', 0, 4500, scale=1.0, comment='clone of UNIT_WORKER_ANDROID',
         tech='TECH_ANIMAMATERIALS')   # review r11-rev-u2: on Programmable Matter x156 the Android Servitor x149 (a line end today) kept 7 columns
put(u, 'iWorkRate', 600)

# --- UE09 Stellar - Nanofactory Crew (workers, line end)
u = unit('UNIT_HZ_NANOFACTORY_CREW', 0, 7000, scale=1.15, comment='clone of UNIT_WORKER_ANDROID')
put(u, 'iWorkRate', 750)

# --- UE10 Stellar - Planetary Constabulary (law: Sentinel => -)
u = unit('UNIT_HZ_PLANETARY_CONSTABULARY', 260, 9000, scale=1.1, comment='clone of UNIT_SENTINEL, without its bFliesToMove')
# bFliesToMove (CvUnitInfo.cpp 4534) is used by the Sentinel alone, and the validator accepts only tag paths that live
# content uses at least twice (hz_validate.py MINCOUNT 2): the constabulary moves as ordinary ground police.
drop(u, 'bFliesToMove')

# --- UE11 Stellar - Verification Inspectors (spies: Nanite Spy => -), Earth and every space category
u = unit('UNIT_HZ_VERIFICATION_INSPECTORS', 0, 6000, scale=1.2, help_=True, comment='clone of UNIT_NANITE_SPY')

# --- UE12 Transhuman - Autonomous Infantry Carrier (APC: Shockwave APC => -)
u = unit('UNIT_HZ_AUTONOMOUS_INFANTRY_CARRIER', 180, 6000, scale=1.1, comment='clone of UNIT_SHOCKWAVE_APC')
put(u, 'iCargo', 6)

# --- UE13 Transhuman - Coilgun Marksmen (snipers: High Tech Sniper => -)
u = unit('UNIT_HZ_COILGUN_MARKSMEN', 185, 5700,   # plan c5500: 1.064 x the High Tech Sniper's strength per hammer
         scale=1.05, comment='clone of UNIT_HTSNIPER')

# --- UE14 Nanotech - Space Guard Cutter (space warships: Cislunar Invasion Force => Patrol Corvette)
u = unit('UNIT_HZ_SPACE_GUARD_CUTTER', 135, 4800, moves=10, prefer='TECH_HZ_SPACEPOWER_DOCTRINE', scale=0.85,
         comment='clone of UNIT_HZ_PATROL_CORVETTE')

# --- UE15 Transhuman - Station Defence Troops (orbital garrison: Cislunar Infantry => Swarm Guardian)
u = unit('UNIT_HZ_STATION_DEFENCE_TROOPS', 140, 5000, scale=1.1, help_=True,
         comment='clone of UNIT_CISLUNAR_INFANTRY; deep-space gate of the Deep Space Infantry added (plan: CISLUNAR + SOLAR_SYSTEM)')
drop(u, 'PrereqAndBuildings')
put(u, 'PrereqOrBuildings', lst('PrereqOrBuildings', 'BuildingType', ['BUILDING_CISLUNAR_FACTORY', 'BUILDING_DEEP_SPACE_MAGLEV']))

# --- UE16 Stellar - Habitat Defence Corps (the five body garrisons => -)
u = unit('UNIT_HZ_HABITAT_DEFENCE_CORPS', 180, 6000, scale=1.2, help_=True, comment='clone of UNIT_PLANETARY_INFANTRY')

# --- UE17 Nanotech - Vacuum Assault Infantry (space marines: - => Boarding Marines)
u = unit('UNIT_HZ_VACUUM_ASSAULT_INFANTRY', 130, 5000,   # plan c4500: 1.16 x the Boarding Marines' strength per hammer
         moves=5, scale=0.85, help_=True, comment='clone of UNIT_HZ_BOARDING_MARINES')

# --- UE18 Transhuman - Outer-Planet Expedition Ship (space recon: Orbital Surveyor => Recon Probe)
u = unit('UNIT_HZ_OUTER_PLANET_EXPEDITION_SHIP', 45, 3800, moves=22, prefer='TECH_HZ_CREWED_OUTER_PLANET_EXPEDITIONS', scale=1.15,
         comment='clone of UNIT_HZ_ORBITAL_SURVEYOR')

resolve_techs()

# review r11-rev-u2: batch WN (staging\WN\notes_WN.md, "Request to other batches' reviewers") merges its six land builds
# onto every live carrier of BUILD_FARM; the UE workers are full copies that carry BUILD_FARM and get them here.
WN_LAND_BUILDS = ['BUILD_HZ_SUMMER_PASTURE', 'BUILD_HZ_CATTLE_RANCH', 'BUILD_HZ_TUNTIAN', 'BUILD_HZ_POLDER',
                  'BUILD_HZ_VILLAGE_TANK', 'BUILD_HZ_SALTPETRE_BEDS']
for d in SPECS:
    bl = child(d['el'], 'Builds')
    if bl is not None and 'BUILD_FARM' in [(c.text or '').strip() for c in bl]:
        have = set((c.text or '').strip() for c in bl)
        for b in WN_LAND_BUILDS:
            if b not in have:
                etree.SubElement(bl, 'BuildType').text = b
        LOG.append('%s: WN land builds added' % d['type'])

# Merge-only upgrade edges between LIVE units (plan_rows.MERGE_ONLY, batch UE).  The plan's Plasma Armor -> Stealth Armor is
# replaced by Plasma Armor -> Dreadnought Armor: Stealth Armor (s140) is WEAKER than Plasma Armor (s170) - notes_UE 2.
MERGE_ONLY = [
    ('UNIT_PLASMA_ARMOR', 'UNIT_DREADNOUGHT'),
    ('UNIT_STEALTH_ARMOR', 'UNIT_DREADNOUGHT'),
    ('UNIT_DROID_TANK', 'UNIT_DREADNOUGHT'),
    ('UNIT_FUTURE_ARMOR', 'UNIT_DREADNOUGHT'),
]


# ------------------------------------------------------------------ texts (name, Civilopedia); Help where play needs it
TEXT = {
 'UNIT_HZ_NANOMEDIC_TEAM': ("Nanomedic Team",
  "Nanomedicine applies engineering at the scale of molecules to the body. In a lecture at the California Institute of Technology on 29 December 1959, Richard Feynman passed on a friend's suggestion that a patient might one day swallow the surgeon: a tiny machine that travels through the blood and repairs the heart from inside. The first medicines built as nanoparticles were simpler. Doxil, a cancer drug sealed in fatty spheres about a ten-thousandth of a millimetre across, was approved in the United States in 1995, and lipid nanoparticles later carried the messenger RNA vaccines of 2020. In 1998 Robert Freitas published a design for the respirocyte, a mechanical red blood cell, and in 1999 the first volume of Nanomedicine, a survey of what medical nanorobots could do. A nanomedic team brings such tools to the wounded and the sick where they are."),
 'UNIT_HZ_COILGUN_BATTERY': ("Coilgun Battery",
  "A coilgun throws its projectile with magnetism alone. A row of wire coils along the barrel is switched on one after another, each pulling the shot forward as it arrives, so that no propellant burns. The Norwegian physicist Kristian Birkeland patented an electromagnetic gun of this kind at the start of the twentieth century, but at a demonstration one of its coils shorted and set off a roaring electric arc. Birkeland turned the arc to another use, and with the industrialist Sam Eyde made it the basis of a process for fixing nitrogen from the air for fertiliser. In the second half of the 1970s Henry Kolm and Gerard O'Neill built a working model of a mass driver at the Massachusetts Institute of Technology, a coilgun meant to launch lunar ore into space. A coilgun battery turns the principle against targets on Earth: field guns that fire guided shot at very high speed from stored electric power."),
 'UNIT_HZ_FREE_ELECTRON_LASER_BATTERY': ("Free-Electron Laser Battery",
  "A free-electron laser makes light from a beam of electrons rather than from atoms in a crystal or a gas. Electrons from an accelerator pass through an undulator, a long row of magnets of alternating polarity, which makes them wiggle and radiate in step. The wavelength is set by the energy of the electrons and the spacing of the magnets, so one machine can be tuned across a wide band. John Madey of Stanford University described the idea in 1971, and his group made the first such laser oscillate in 1977. Because the beam can be tuned to pass through damp sea air, the United States Navy funded work toward a megawatt-class free-electron laser for ship defence, and a test machine at the Jefferson Laboratory in Virginia delivered more than 14 kilowatts. A free-electron laser battery is the heavy weapon of an age with power to spare."),
 'UNIT_HZ_LASER_POINT_DEFENCE': ("Laser Point-Defence Battery",
  "High-energy lasers promised a defence against rockets, shells and small drones that costs little more than the electricity for each shot. The Tactical High Energy Laser, built by the United States and Israel around a deuterium fluoride chemical laser, shot down twenty-eight Katyusha rockets and five artillery shells in tests at White Sands in New Mexico in 2000 and 2001. Its chemical fuel was bulky and hazardous, and the project ended in the mid-2000s. Electrically powered solid-state lasers took its place. In 2022 Israel announced that Iron Beam, a laser of the 100-kilowatt class, had intercepted drones, rockets and mortar bombs in trials. A laser must hold its beam on one spot for seconds and loses power in rain, dust and smoke, so such batteries work beside interceptor missiles and guns rather than in their place."),
 'UNIT_HZ_ASSAULT_DRONE_SWARM': ("Assault Drone Swarm",
  "A swarm is a group of small uncrewed aircraft that act together, sharing what they sense and dividing tasks among themselves, so that no single machine is essential. In October 2016, over China Lake in California, three F/A-18 Super Hornet fighters released 103 Perdix micro-drones, each small enough to be launched from a flare dispenser. The drones gathered, made collective decisions and flew their assigned patterns without a pilot for each machine; the United States Department of Defense announced the test in January 2017. In the same year the research agency DARPA began its OFFSET programme, which studied swarms of hundreds of air and ground robots working with infantry in cities. An assault drone swarm sends such a cloud of small armed machines against a target, saturating defences that were built to stop a few large aircraft."),
 'UNIT_HZ_SMART_DUST_CLOUD': ("Smart Dust Sensor Cloud",
  "Smart dust was the idea of computers so small that they could be scattered like grains of sand. In 1997 Kristofer Pister of the University of California, Berkeley, began a project funded by the research agency DARPA to build motes of about one cubic millimetre, each with sensors, a tiny processor, a power supply and an optical or radio link that passes readings from mote to mote. The project did not reach that size, but it led to wireless sensor networks of small battery-powered motes running TinyOS, an operating system written at Berkeley for devices with almost no memory. From 2002 such motes watched the nesting burrows of seabirds on Great Duck Island off the coast of Maine, and later bridges, buildings and farms. A smart dust sensor cloud spread over a frontier reports the movement of people and vehicles within it."),
 'UNIT_HZ_SWARM_BUILDERS': ("Swarm Builders",
  "Termites build mounds many times their own height without plans or foremen: each insect follows simple rules, responding to the structure it finds in front of it. In February 2014 Justin Werfel, Kirstin Petersen and Radhika Nagpal of Harvard University reported in the journal Science on TERMES, a team of small climbing robots that carried special bricks and built towers, castles and pyramids by following local rules of the same kind. No robot knew what the others were doing; the finished shape was set only by the rules each one obeyed, and the work went on if any robot failed. Swarm construction promised building sites that need no central control and can carry on where it is too dangerous for people to work. Swarm builders bring the method to roads, farms, mines and dams."),
 'UNIT_HZ_UTILITY_FOG_CREW': ("Utility Fog Crew",
  "Utility fog was proposed in 1993 by the computer scientist J. Storrs Hall: a mass of microscopic robots, or foglets, each about a tenth of the width of a human hair, with twelve telescoping arms that grip the arms of its neighbours. Linked together they would form a lattice that could flow like a fluid or lock solid, and so take the shape of a tool, a wall or a chair on command. Hall's foglets belong to a wider idea that the physicists Tommaso Toffoli and Norman Margolus named programmable matter in 1991: material whose form and properties are set by software. Laboratories built modules a few centimetres across that rearrange themselves, as in the claytronics project of Carnegie Mellon University in the 2000s. A utility fog crew brings a cloud of such machines to a work site and lets it become whatever the job requires."),
 'UNIT_HZ_NANOFACTORY_CREW': ("Nanofactory Crew",
  "In Engines of Creation, published in 1986, K. Eric Drexler argued that machines built to atomic precision, which he called assemblers, could one day make almost anything from simple raw materials. His technical book Nanosystems, of 1992, worked out the engineering of molecular machinery in detail, including a factory the size of a desktop in which vast numbers of tiny production lines join parts into ever larger assemblies. In 2003 Chris Phoenix published a design study of such a nanofactory, and in 2004 Robert Freitas and Ralph Merkle surveyed the long history of designs for self-replicating machines. Whether such structures can really be built atom by atom remained disputed among chemists. A nanofactory crew carries the fruit of that research into the field: a portable factory that grows roads, dams and buildings from feedstock on the spot."),
 'UNIT_HZ_PLANETARY_CONSTABULARY': ("Planetary Constabulary",
  "A federation needs a police that can follow a case from one member's territory into another's. Federal constabularies grew up for that purpose: the North-West Mounted Police, raised by Canada in 1873 to keep order on the western plains, became the Royal Canadian Mounted Police in 1920, a national force that also serves several provinces as their police under contract. Between states, cooperation came through bodies such as the International Criminal Police Commission, founded in Vienna in 1923 and later known as Interpol, which passes requests between national forces but has no officers of its own who make arrests. The Outer Space Treaty of 1967 made every state answerable for the activities of its citizens and companies in space. A planetary constabulary is the police of a federation of worlds on its home planet, enforcing federal law across the old borders of Earth."),
 'UNIT_HZ_VERIFICATION_INSPECTORS': ("Verification Inspectors",
  "Arms-control agreements are only as good as the means of checking them. The International Atomic Energy Agency, whose statute entered into force in 1957, sends inspectors to nuclear plants to keep account of nuclear material, and the Treaty on the Non-Proliferation of Nuclear Weapons of 1970 obliged states without nuclear weapons to accept its safeguards. The Intermediate-Range Nuclear Forces Treaty, signed by the United States and the Soviet Union in December 1987, let each side's inspectors watch the other destroy its missiles. The Chemical Weapons Convention, in force from 29 April 1997, set up an organisation in The Hague whose inspectors oversee the destruction of declared stockpiles and may be sent at short notice to examine suspected sites; the organisation received the Nobel Peace Prize in 2013. Verification inspectors carry the right to look into the worlds of a federation."),
 'UNIT_HZ_AUTONOMOUS_INFANTRY_CARRIER': ("Autonomous Infantry Carrier",
  "An infantry fighting vehicle carries a squad into battle under armour and fights beside it with its own gun. The Soviet BMP-1, which entered service in the 1960s, was the first to be built in large numbers, and the American M2 Bradley followed in 1981. In the late 2010s the United States Army began a programme for an Optionally Manned Fighting Vehicle to replace the Bradley: a vehicle that could fight with a crew aboard or be driven and fought by remote control and its own software, leaving room for more soldiers or for none. The programme, later designated the XM30, also asked for armour and electronics that could be replaced in modules as threats changed. An autonomous infantry carrier completes the step, crossing open ground under its own control while the troops inside prepare to dismount."),
 'UNIT_HZ_COILGUN_MARKSMEN': ("Coilgun Marksmen",
  "Sharpshooters were recruited as soldiers of a special kind long before the word sniper was common: in 1861 Hiram Berdan raised two regiments of United States Sharpshooters for the Union army, whose recruits had to pass a shooting test before they were accepted. Twentieth-century snipers fought with rifles of ever greater range and with optical sights. In 2015 the research agency DARPA reported tests of EXACTO, a .50-calibre bullet that steered itself in flight onto a moving target, so that even a novice could hit it. A coilgun rifle drives its projectile with pulses of current through a row of coils, with no cartridge, no burning powder and little flash to betray the firer, and its muzzle speed can be set for each shot. Coilgun marksmen pair such rifles with guided rounds."),
 'UNIT_HZ_SPACE_GUARD_CUTTER': ("Space Guard Cutter",
  "The United States Coast Guard began on 4 August 1790 as a fleet of ten revenue cutters, small armed ships that enforced customs law at sea for the Treasury. Earth orbit came to need a similar service. In 1978 Donald Kessler and Burton Cour-Palais of NASA warned that collisions between satellites and debris could multiply until some orbits became unusable. In 2007 the United Nations endorsed guidelines asking operators to limit debris and to clear spent spacecraft from crowded orbits, and on 10 February 2009 the working satellite Iridium 33 and the derelict Kosmos 2251 collided over Siberia, scattering thousands of fragments. No state had craft to enforce such rules in orbit. A space guard cutter is the patrol craft of that service: it inspects, warns, rescues and, when it must, removes."),
 'UNIT_HZ_STATION_DEFENCE_TROOPS': ("Station Defence Troops",
  "In the summer of 1975 NASA's Ames Research Center and Stanford University held a ten-week study of a space settlement for about ten thousand people. Its report, Space Settlements: A Design Study, published by NASA in 1977, chose a wheel-shaped station about 1.8 kilometres across, the Stanford torus, spun to give the pull of Earth's gravity, and described its farms, shielding and homes in detail. The study followed Gerard O'Neill's proposals for large habitats near the Moon, published in 1974 and in his book The High Frontier. A station is a city whose walls hold its air: a breach, a fire or a seized control room can kill everyone aboard. Station defence troops are its garrison, trained to fight in pressure suits and to guard airlocks, power plants and life support."),
 'UNIT_HZ_HABITAT_DEFENCE_CORPS': ("Habitat Defence Corps",
  "The Outer Space Treaty of 1967 forbids military bases, fortifications and weapons tests on the Moon and other celestial bodies, but allows military personnel to serve there for science and other peaceful purposes. Its model was the Antarctic Treaty of 1959, under which armed forces run the supply of research stations without fortifying the continent; the United States Navy's Operation Deep Freeze began supplying American bases there in the southern summer of 1955 to 1956. When the settled bodies of the Solar System hold cities of their own, on the Moon, on Mars, in the clouds of Venus and on the moons of the giant planets, they will need protection against accident, disorder and attack. A habitat defence corps is one force for every settled world, trained for low gravity, poisonous or absent air and deep cold, and equipped to hold a dome or a buried habitat for its people."),
 'UNIT_HZ_VACUUM_ASSAULT_INFANTRY': ("Vacuum Assault Infantry",
  "On 20 July 1969 Neil Armstrong and Buzz Aldrin stepped onto the Moon in A7L pressure suits, each a small spacecraft of many layers with a backpack that supplied oxygen, removed carbon dioxide and cooled the wearer with water pumped through tubes in a garment worn next to the skin. On the last three Apollo missions, from 1971, astronauts drove an electric Lunar Roving Vehicle several kilometres from their landers. For longer journeys NASA tested a pressurized rover in the Arizona desert from 2008: a small cabin on wheels in which two crew could live for days and step outside through suit ports in its rear wall without an airlock. Vacuum assault infantry are soldiers for the Moon, Mars and the stations of cislunar space, where no one can breathe the air: suited troops carried in pressurized rovers."),
 'UNIT_HZ_OUTER_PLANET_EXPEDITION_SHIP': ("Outer-Planet Expedition Ship",
  "No crew has travelled beyond the Moon, but engineers have studied how one could reach the giant planets. In 2003 NASA's study of Revolutionary Concepts for Human Outer Planet Exploration, known as HOPE, examined a crewed mission to Callisto, the outermost of Jupiter's large moons, chosen because it lies outside the worst of Jupiter's radiation belts. Ships with nuclear electric or fusion propulsion would carry the crew there, set up a surface base and steer robots on the ice of Europa without the long delay of signals from Earth. The robotic explorers that went first, Pioneer 10 at Jupiter in 1973, the two Voyagers and the Galileo orbiter from 1995, showed what such a crew would find. An outer-planet expedition ship carries surveyors and their instruments to the moons of the giants and back."),
}

HELP = {
 'UNIT_HZ_VERIFICATION_INSPECTORS': "Spy for human players: the computer players never train spies of this kind. Can be trained on Earth and in every space city that has nanobots.",
 'UNIT_HZ_STATION_DEFENCE_TROOPS': "Immobile garrison of cislunar stations (needs a Cislunar Factory) and deep-space habitats (needs a Deep Space Maglev). Cislunar Infantry upgrade into it; it upgrades into the Swarm Guardian.",
 'UNIT_HZ_HABITAT_DEFENCE_CORPS': "Garrison of the settled bodies: the Moon, Mars, Venus, the moons of the giant planets, Titan and deep space. Lunar, Martian, Venus, Titan and Planetary Infantry upgrade into it.",
 'UNIT_HZ_VACUUM_ASSAULT_INFANTRY': "Suited infantry for cislunar space, the Moon and Mars, trained where a Cislunar Drydock, Lunar Shipyard or Martian Spaceport stands. Upgrades into Boarding Marines.",
}

# ------------------------------------------------------------------ art requests (one icon each; the painter never reads the pedia)
ART_REQ = {
 'UNIT_HZ_NANOMEDIC_TEAM': "Two medics in white and pale blue field suits kneeling by a stretcher, one holding a glowing injector, a cloud of tiny silver specks drifting over the patient. White, pale blue, silver.",
 'UNIT_HZ_COILGUN_BATTERY': "A low tracked gun carriage with a long square barrel ringed by a row of copper coils, a bright projectile leaving the muzzle with no smoke. Olive grey, copper rings, white streak.",
 'UNIT_HZ_FREE_ELECTRON_LASER_BATTERY': "A long boxy vehicle carrying a tube-shaped accelerator with a turret at one end firing a straight thin violet beam into a dark sky. Dark grey hull, violet beam, night sky.",
 'UNIT_HZ_LASER_POINT_DEFENCE': "A squat armoured vehicle with a round mirror turret on top, a thin red beam striking a small falling rocket that bursts in the air. Sand grey, red beam, pale sky.",
 'UNIT_HZ_ASSAULT_DRONE_SWARM': "A dense flock of dozens of small black four-rotor drones streaming across the sky in a curving ribbon over a hilly landscape. Black drones, grey-blue sky, green hills.",
 'UNIT_HZ_SMART_DUST_CLOUD': "A haze of tiny glinting specks hanging over a dark field, thin pale lines linking the specks into a net, a vehicle's silhouette lit up within it. Dark green, gold specks, pale lines.",
 'UNIT_HZ_SWARM_BUILDERS': "Many small six-legged robots climbing over a half-built stepped wall of interlocking blocks, each carrying one block on its back. Orange robots, grey blocks, blue sky.",
 'UNIT_HZ_UTILITY_FOG_CREW': "A shimmering grey mist pouring out of a canister held by a worker and solidifying into the shape of a bridge span across a gap. Silver grey mist, dark worker, warm sky.",
 'UNIT_HZ_NANOFACTORY_CREW': "A compact white machine on legs extruding a smooth grey road section from its front while two workers in white watch, a dome of glowing blue inside the machine. White, blue glow, grey road.",
 'UNIT_HZ_PLANETARY_CONSTABULARY': "A constable in a dark blue armoured coat with a pale visor standing beside a sleek hovering patrol vehicle with a blue light bar, city lights behind. Dark blue, white visor, blue light.",
 'UNIT_HZ_VERIFICATION_INSPECTORS': "Two figures in pale blue jackets with clipboards and a sensor wand walking past a row of sealed steel canisters in a bare industrial hall. Pale blue, steel grey, white light.",
 'UNIT_HZ_AUTONOMOUS_INFANTRY_CARRIER': "A low angular armoured vehicle on six wheels with no driver's window, a sensor mast on top and its rear ramp lowered. Dark olive, black sensors, dusty ground.",
 'UNIT_HZ_COILGUN_MARKSMEN': "A prone marksman in a grey-green ghillie cover aiming a long rifle whose barrel is wrapped with a row of copper bands, a small scope on top. Grey-green, copper, dry grass.",
 'UNIT_HZ_SPACE_GUARD_CUTTER': "A slim white spacecraft with a broad orange diagonal stripe on its bow and a robotic arm folded underneath, orbiting above the blue curve of the Earth. White, orange stripe, black space.",
 'UNIT_HZ_STATION_DEFENCE_TROOPS': "A soldier in a bulky white pressure suit with a helmet lamp guarding a round airlock hatch inside a curved station corridor. White suit, grey metal, yellow hazard stripes.",
 'UNIT_HZ_HABITAT_DEFENCE_CORPS': "A soldier in a rust-red pressure suit standing on a rocky reddish plain in front of a transparent dome with lights inside. Rust red, dusty pink sky, warm dome light.",
 'UNIT_HZ_VACUUM_ASSAULT_INFANTRY': "Three suited soldiers in grey armour bounding across a grey cratered plain away from a boxy pressurized rover on six wheels, black sky above. Grey, black sky, white suit lights.",
 'UNIT_HZ_OUTER_PLANET_EXPEDITION_SHIP': "A long spindly spacecraft with a crew module at one end, a reactor and wide radiator panels at the other, passing a cratered brown moon with a banded giant planet behind. Gold radiators, brown moon, orange planet.",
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


HZM = os.path.join(UE, 'Modules', 'Horizons')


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
           '<!-- Horizons module, round 11 "Grandeur", batch UE: unit lines of the Nanotech, Transhuman and Stellar eras, Earth and space. Every unit is a copy of a live unit of the same role with a short list of edits (staging/UE/notes_UE.md) and reuses a live model; generated by _work/gen_ue.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for d in SPECS:
        out.append('\t\t<!-- %s: %s -->' % (TEXT[d['type']][0].replace("'", ''), d['comment']))
        ser(d['el'], 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(HZM, 'Horizons_UE_CIV4UnitInfos.xml'), out)


MERGE_RESTATE = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')


def write_merges():
    targets = {}
    new = set(d['type'] for d in SPECS)
    for d in SPECS:
        for live in d['frm']:
            if live not in new:
                targets.setdefault(live, []).append(d['type'])
    for s, t in MERGE_ONLY:
        assert s in UNITS and t in UNITS, (s, t)
        targets.setdefault(s, []).append(t)
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch UE: upgrade edges from live units INTO the new UE units, and four edges between -->',
           '<!-- live armour units (Plasma Armor, Stealth Armor, Droid Tank, Heavy Levitation Tank -> Dreadnought Armor). -->',
           '<!-- Sparse merge entries: Type + UnitUpgrades (lists are united, CvUnitInfo::copyNonDefaults) + FormationType restated as -->',
           '<!-- FORMATION_TYPE_DEFAULT (the engine then keeps the live value) + any of CivilizationNames / ExtraHoverText / -->',
           '<!-- iAttackCombatModifier / iDefenseCombatModifier the live unit has, verbatim (PRIMER_R11 4.0). Generated by _work/gen_ue.py -->',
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
    write(os.path.join(HZM, 'zDepend_Horizons_UE_CIV4UnitInfos.xml'), out)
    return targets


def write_arts():
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch UE: unit art defines. Every model, animation and shadow is a live one; new are the Type, the Button and fScale (a re-scale of the donor) -->',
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
    write(os.path.join(HZM, 'Horizons_UE_CIV4ArtDefines_Unit.xml'), out)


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
        if d['help']:
            keys.append(('TXT_KEY_%s_HELP' % t, HELP[t]))
        for key, val in keys:
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    write(os.path.join(UE, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UE_CIV4GameText.xml'), out)


def write_art_requests():
    rows = ['id\tkind\tsubject\tbrief']
    for d in SPECS:
        t = d['type']
        rows.append('\t'.join([t[len('UNIT_'):].lower(), 'icon', '%s (unit)' % TEXT[t][0],
                               esc(ART_REQ[t] + ' Unit button: one clear silhouette that reads at small size.')]))
    write(os.path.join(UE, 'art_UE.tsv'), rows + [''])


def median_cost(domain, col, space):
    def ok(r):
        cats = PL.L(r, 'MapCategoryTypes')
        is_space = bool(cats) and 'MAPCATEGORY_EARTH' not in cats
        return PL.generic(r) and r.get('Domain') == domain and r['_col'] is not None and is_space == space
    for w in (2, 5, 10):
        v = [PL.num(r.get('iCost')) for r in PL.U.values() if ok(r) and abs(r['_col'] - col) <= w]
        if v:
            return statistics.median(v), len(v)
    return None, 0


def write_summary(targets):
    rows = ['slot\ttype\tname\tclone\ttech\tcol\tobsolete\tcombat\tdomain\tcost\tstrength\tmoves\tcargo\tupgrades\tfrom\tmerged_from\tart\tdonor_art\tfscale\tmedian_cost']
    for d in SPECS:
        u = d['el']
        ups = [c.text for c in child(u, 'UnitUpgrades')] if child(u, 'UnitUpgrades') is not None else []
        space = 'MAPCATEGORY_EARTH' not in PLAN[d['type']]['map_categories'].split()
        mc, n = median_cost(leaf(u, 'Domain'), d['livecol'], space)
        d['median'] = mc
        rows.append('\t'.join(str(x) for x in [d['slot'], d['type'], TEXT[d['type']][0], d['src'], d['tech'], d['col'],
                                                leaf(u, 'ObsoleteTech'), leaf(u, 'Combat'), leaf(u, 'Domain'), leaf(u, 'iCost'),
                                                d['strength'], leaf(u, 'iMoves'), leaf(u, 'iCargo'), ','.join(ups), ','.join(d['frm']),
                                                ','.join(x for x in d['frm'] if x in targets), art_type(d), d['donor_art'],
                                                d['fscale'], '%s' % (mc if mc is not None else '-')]))
    write(os.path.join(HERE, 'units_UE.tsv'), rows + [''])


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
        print('%s %-40s %-36s x%-3d c%-5d s%-4d median %-7s pedia %3d words' % (
            d['slot'], d['type'], d['tech'], d['col'], d['cost'], d['strength'], d['median'], len(TEXT[d['type']][1].split())))
    print('units:', len(SPECS), ' art defines:', len(SPECS), ' merge entries:', len(targets))
