# -*- coding: ascii -*-
"""Generator for Horizons batch LQ (round 11 "Grandeur"): the thread "the Quantum" - physics as a line of thought.

    python gen_lq.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_LQ_CIV4BuildingInfos.xml        9 ordinary buildings (2 orbital), 4 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_LQ_CIV4GameText.xml   buildings and the four texts of the 7 technologies
  techs_LQ.tsv, art_LQ.tsv, rehome_LQ.tsv, gp_names_LQ.tsv, hints_LQ.json
No units (notes_LQ.md section 2 says why). Prices come from content\\r11\\TECH_PLAN_R11.tsv (cost_col) at every run
(ROUND11_GUIDE 4.2); a technology that is not in the plan yet gets a PROVISIONAL cost_col = the median cost_col of the
live technologies of its draft era, and a line "PROVISIONAL: <type>" is printed. Edit here and re-run; never hand-edit
the generated files. notes_LQ.md is by hand. Pattern: round-11 batch RZ (gen_rz.py), itself after round 8's CL.
"""
import io, json, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LQ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(LQ))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND3_GUIDE, ROUND9_GUIDE 2)
RULE = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
THREAD = 'LQ'

USE_TRADITION = True          # the capstone's free promotion (batch NA writes PROMOTION_HZ_TRADITION_QUANTUM)
TRADITION = 'PROMOTION_HZ_TRADITION_QUANTUM'


def tradition_known():
    """the block is written only once the promotion exists (live, or staged by batch NA)"""
    if TRADITION in set(R['types']):
        return True
    na = os.path.join(HZ, 'staging', 'NA', 'Modules', 'Horizons')
    if os.path.isdir(na):
        for f in os.listdir(na):
            if f.endswith('PromotionInfos.xml') and ('<Type>%s</Type>' % TRADITION) in io.open(
                    os.path.join(na, f), encoding='utf-8', errors='replace').read():
                return True
    return False


TRADITION_ON = USE_TRADITION and tradition_known()


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ROWS = read_tsv(PLAN)
PLAN_LQ = dict((d['type'], d) for d in PLAN_ROWS if d.get('round') == '11' and d.get('thread') == THREAD)
PLAN_ALL = dict((d['type'], d) for d in PLAN_ROWS)
DRAFT_LQ = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == THREAD and d.get('priority') == 'must')
DRAFT_ALL = dict((d['type'], d) for d in read_tsv(DRAFT))

LIVE_COLS = {}
for _d in read_tsv(COLS):
    if _d.get('cost_col', '').strip():
        LIVE_COLS[_d['type']] = float(_d['cost_col'])

LEVEL = {}
for _d in read_tsv(LEVELS):
    if not _d.get('cost_col', '').strip() or not _d.get('rule_REG', '').strip():
        continue
    c = int(float(_d['cost_col']))
    cur = LEVEL.setdefault(c, dict(_d))
    if not cur.get('median_unit') and _d.get('median_unit'):
        cur['median_unit'] = _d['median_unit']

ERA_MAP = {'STELLAR': 'C2C_ERA_GALACTIC'}


def era_type(name):
    name = name.strip().upper()
    if name.startswith('C2C_ERA_'):
        return name
    return ERA_MAP.get(name, 'C2C_ERA_' + name)


def era_median_cost_col(era):
    vals = []
    for t, i in R['techs'].items():
        if not i.get('enabled') or i.get('era') != era:
            continue
        if t in PLAN_ALL and PLAN_ALL[t].get('cost_col', '').strip():
            vals.append(float(PLAN_ALL[t]['cost_col']))
        elif t in LIVE_COLS:
            vals.append(LIVE_COLS[t])
    return int(round(statistics.median(vals)))


PROVISIONAL = []


def cost_col(tech):
    if tech in PLAN_ALL and PLAN_ALL[tech].get('cost_col', '').strip():
        return int(float(PLAN_ALL[tech]['cost_col']))
    if tech in LIVE_COLS:
        return int(LIVE_COLS[tech])
    if tech in DRAFT_ALL:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_median_cost_col(era_type(DRAFT_ALL[tech]['era']))
    raise KeyError('no cost column for %s' % tech)


def cost(e):
    """House rule at the most advanced cost column of PrereqTech + and_techs: rule_REG / rule_NW / rule_WW."""
    c = max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])
    return int(float(LEVEL[c][RULE[e['kind']]]))


def tech_era(tech):
    if tech in PLAN_LQ:
        return era_type(PLAN_LQ[tech]['era'])
    return era_type(DRAFT_LQ[tech]['era'])


def tech_name(t):
    if t in PLAN_ALL and PLAN_ALL[t].get('name'):
        return PLAN_ALL[t]['name']
    if t in DRAFT_ALL:
        return DRAFT_ALL[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


# ------------------------------------------------------------------ XML value helpers (CL / RZ pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def terrain_or(terrains):
    """the city's vicinity (CvCity::isValidTerrainForBuildings; HILL / PEAK special-cased to isHills / isAsPeak)"""
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in terrains])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


SCI = 'SPECIALIST_SCIENTIST'
AIR, STM, FLD, SSP, PPH, QEN, DMS = (
    'TECH_HZ_AIR_PRESSURE', 'TECH_HZ_STATISTICAL_MECHANICS', 'TECH_HZ_FIELD_THEORY', 'TECH_HZ_SOLID_STATE_PHYSICS',
    'TECH_HZ_PARTICLE_PHYSICS', 'TECH_HZ_QUANTUM_ENTANGLEMENT', 'TECH_HZ_DARK_MATTER_SEARCHES')
ORDER = [AIR, STM, FLD, SSP, PPH, QEN, DMS]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[AIR] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:2', '',
    'Evangelista Torricelli, letter to Michelangelo Ricci, Florence, 11 June 1644 (English as quoted in Wikipedia, '
    '"Evangelista Torricelli")',
    "Followers of Aristotle taught that nature abhors a vacuum, and pump makers knew only that a suction pump could not "
    "lift water much more than ten metres. In 1643 Evangelista Torricelli, who had served Galileo in his last months, "
    "filled a glass tube with mercury in Florence and turned it upside down in a dish: the mercury sank to about 76 "
    "centimetres and left an empty space above it, held up, he argued, by the weight of the air pressing on the dish. "
    "On 19 September 1648 Florin Perier, at the request of his brother-in-law Blaise Pascal, carried such a tube up the "
    "Puy de Dome and found the column shorter on the summit than in the town below. Otto von Guericke built an air pump "
    "in Magdeburg around 1650, Robert Boyle and Robert Hooke a better one at Oxford in 1659, and in 1662 Boyle showed "
    "that a gas shrinks as the pressure on it rises. The barometer, the air pump and the first engines that worked "
    "against a vacuum all grew out of the discovery that air has weight.",
    '"We live submerged at the bottom of an ocean of air." - Evangelista Torricelli',
    "Air Pressure brings the Barometer Maker and the Magdeburg Hemispheres, a spectacle that draws scholars and "
    "visitors alike.",
    'A tall glass tube of silver mercury standing upside down in a small dish, an empty gap at the top of the tube. '
    'Glass, mercury silver and warm brown.')
TECHS[STM] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_PRODUCTION:2', '',
    'James Clerk Maxwell, letter to Lewis Campbell, 1850, in Lewis Campbell and William Garnett, The Life of James '
    'Clerk Maxwell (London: Macmillan, 1882) - wording checked by review r11-rev-t6 in the archive.org text of the book '
    '(lifeofjamesclerk00camp): "Therefore the true Logic for this world is the Calculus of Probabilities"; page number '
    'not checked',
    "Heat had long been explained as a fluid; by the 1850s physicists saw it as the motion of countless molecules, far "
    "too many to follow one by one. James Clerk Maxwell worked out in 1860 how the speeds of gas molecules are spread "
    "around their average, and in the 1870s Ludwig Boltzmann in Graz and Vienna showed that entropy, the measure of "
    "disorder, counts the number of ways in which the molecules can be arranged; his formula is carved on his "
    "gravestone in Vienna. Josiah Willard Gibbs of Yale, who had coined the name, gave the method its general form in "
    "his Elementary Principles in Statistical Mechanics of 1902. The idea was that the laws of heat are laws of large "
    "numbers: a gas behaves predictably because its molecules behave by chance. In December 1900 Max Planck used "
    "Boltzmann's way of counting to explain the colours of glowing bodies and had to assume that energy comes in small "
    "packets, the first step to quantum physics. In 1905 Albert Einstein explained the jiggling of tiny particles "
    "suspended in water as the blows of molecules, and Jean Perrin's measurements of that motion in 1908 convinced the "
    "last doubters that atoms are real.",
    '"The true Logic for this world is the Calculus of Probabilities." - James Clerk Maxwell',
    "Statistical Mechanics brings the Theoretical Physics Seminar, where theorists work with chalk and journals rather "
    "than workshops.",
    'A closed glass box full of many small bouncing balls with short motion trails, a smooth bell curve drawn above it. '
    'Pale blue, white and gold.')
TECHS[FLD] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_PRODUCTION:1', '',
    'James Clerk Maxwell, "A Dynamical Theory of the Electromagnetic Field", Philosophical Transactions of the Royal '
    'Society 155 (1865), p. 499',
    "Michael Faraday pictured the space around magnets and electric currents as filled with lines of force, and James "
    "Clerk Maxwell turned that picture into mathematics. In A Dynamical Theory of the Electromagnetic Field, read to the "
    "Royal Society in December 1864 and printed in 1865, he showed that electric and magnetic effects spread through "
    "space as waves, and that their speed equals the measured speed of light: light itself is an electromagnetic wave. "
    "His Treatise on Electricity and Magnetism followed in 1873. Between 1886 and 1888 Heinrich Hertz, at the technical "
    "college in Karlsruhe, made such waves with a spark between two metal balls and caught them with a loop of wire "
    "across his laboratory, measuring their length and showing that they are reflected and refracted like light. The "
    "field became a thing in its own right, carrying energy and momentum through empty space, not merely a way of "
    "describing forces. Within a decade Guglielmo Marconi was sending messages with Hertz's waves, and in 1905 Albert "
    "Einstein began his theory of relativity from the electrodynamics of moving bodies.",
    '"...light itself (including radiant heat, and other radiations if any) is an electromagnetic disturbance in the '
    'form of waves propagated through the electromagnetic field..." - James Clerk Maxwell',
    "Field Theory brings the Spark-Gap Laboratory, the Cavendish Laboratory and the Physikalisch-Technische "
    "Reichsanstalt, the capstone of the Quantum.",
    'Curved field lines looping between the two poles of a bar magnet, with a ripple of waves spreading from it. '
    'Iron grey, red, blue and white.')
TECHS[SSP] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:3', '',
    'Wolfgang Pauli, letter to Rudolf Peierls, 29 September 1931 (German: "Uber Halbleiter soll man nicht arbeiten, das '
    'ist eine Schweinerei"), English as printed in en.wikiquote "Wolfgang Pauli" (checked by review r11-rev-t6)',
    "Why does copper carry a current while glass does not, and why do a few materials sit in between? Quantum mechanics "
    "answered by treating a crystal as a regular lattice through which electrons move as waves. Felix Bloch worked out "
    "those electron waves in 1928, and in 1931 Alan Wilson showed that the energies allowed to them form bands: in a "
    "metal a band is only partly filled and electrons move freely, in an insulator a wide gap stops them, and in a "
    "semiconductor the gap is small enough for heat, light or a trace of impurity to let a few across. Frederick "
    "Seitz gathered the field into The Modern Theory of Solids in 1940. After the Second World War a solid-state group "
    "at Bell Telephone Laboratories in New Jersey, led by William Shockley, set out to replace the vacuum tube; John "
    "Bardeen and Walter Brattain made the first transistor there in December 1947, and the three shared the Nobel Prize "
    "in 1956. In 1957 Bardeen, Leon Cooper and Robert Schrieffer explained superconductivity. Chips, lasers, solar "
    "cells and magnetic memories all rest on this physics.",
    '"One shouldn\'t work on semiconductors, that is a filthy mess; who knows whether any semiconductors exist." - '
    'Wolfgang Pauli',
    "Solid-State Physics brings the Crystal Growth Laboratory, which adds research and some production to a powered "
    "city.",
    'A glowing cube lattice of small spheres joined by lines, one sphere bright, with a tiny three-legged transistor '
    'in front. Silicon grey, blue and gold.')
TECHS[PPH] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:8;FLAVOR_PRODUCTION:2', '',
    'James Joyce, Finnegans Wake (London: Faber and Faber, 1939), book II, chapter 4; the source of the name quark '
    '(M. Gell-Mann, The Quark and the Jaguar, 1994)',
    "By the 1950s accelerators and cosmic rays had turned up so many new particles that physicists spoke of a particle "
    "zoo. In 1964 Murray Gell-Mann and George Zweig proposed independently that protons, neutrons and their many "
    "relatives are built from a few smaller parts, which Gell-Mann named quarks, and experiments at Stanford from 1968 "
    "found hard grains inside the proton. In the 1960s Sheldon Glashow, Steven Weinberg and Abdus Salam joined the "
    "electromagnetic and the weak force into one electroweak theory, and from 1973 quantum chromodynamics described "
    "the strong force that binds the quarks. Together these became the Standard Model, which accounts for every known "
    "particle and three of the four forces of nature. Its predictions were found one by one in colliders: the W and Z "
    "particles at CERN in 1983, the top quark at Fermilab in 1995, and the Higgs boson, announced at CERN on 4 July "
    "2012 after a long search at the Large Hadron Collider. Gravity, dark matter and the masses of the neutrinos still "
    "lie outside it.",
    '"Three quarks for Muster Mark!" - James Joyce',
    "Particle Physics brings the Bubble Chamber Hall, where the tracks of short-lived particles are photographed and "
    "measured.",
    'A burst of thin curling and spiralling particle tracks spraying from one bright point. White and cyan lines on '
    'deep blue.')
TECHS[QEN] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:8;FLAVOR_ESPIONAGE:2', '',
    'Erwin Schrodinger, "Discussion of Probability Relations between Separated Systems", Mathematical Proceedings of '
    'the Cambridge Philosophical Society 31 (1935), p. 555',
    "In 1935 Albert Einstein, Boris Podolsky and Nathan Rosen argued that quantum mechanics must be incomplete, because "
    "it allowed two particles that had once met to stay linked, so that measuring one seemed to settle the other at "
    "once, however far apart they were. Erwin Schrodinger named the link entanglement the same year. For three decades "
    "it remained a question for philosophers, until John Bell, a physicist at CERN, showed in 1964 that experiments "
    "could decide it: if properties carried by each particle explained the link, the agreement between measurements "
    "could not pass a certain limit. John Clauser and Stuart Freedman at Berkeley in 1972 and Alain Aspect's team at "
    "Orsay in 1982 measured pairs of light particles that broke the limit, and in 2015 groups at Delft, Vienna and "
    "Boulder closed the last loopholes. Entanglement cannot carry a message faster than light, but it can share secret "
    "keys and pass on quantum states: a team in Innsbruck teleported the state of a photon in 1997. Aspect, Clauser "
    "and Anton Zeilinger shared the Nobel Prize in 2022.",
    '"I would not call that one but rather the characteristic trait of quantum mechanics, the one that enforces its '
    'entire departure from classical lines of thought." - Erwin Schrodinger',
    "Quantum Entanglement brings the Quantum Optics Laboratory and the Micius Satellite, the first quantum link "
    "between ground and orbit.",
    'Two small glowing spheres far apart, joined by a thin wavy line of light, one red and one blue. Black, red, blue '
    'and white.')
TECHS[DMS] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:8;FLAVOR_CULTURE:2', '',
    'Fritz Zwicky, "Die Rotverschiebung von extragalaktischen Nebeln", Helvetica Physica Acta 6 (1933), p. 110-127, '
    'trans. Heinz Andernach, arXiv:1711.01693 (2017); the sentence as quoted in en.wikipedia "Fritz Zwicky" (checked by '
    'review r11-rev-t6)',
    "In 1933 Fritz Zwicky, a Swiss astronomer at the California Institute of Technology, measured how fast the galaxies "
    "of the Coma Cluster move and found far too little visible matter to hold them together; he called the missing "
    "mass dark matter. In the 1970s Vera Rubin and Kent Ford found that the outer parts of spiral galaxies turn as "
    "fast as their inner parts, as if each galaxy sat inside a much larger unseen halo. The Bullet Cluster, two "
    "colliding clusters of galaxies mapped in 2006, showed the unseen mass apart from the hot gas, and the afterglow of "
    "the Big Bang implies about five times as much dark matter as ordinary matter. What it is remains unknown. "
    "Physicists hunt it in three ways: by making it in colliders, by looking for its traces in the sky, and by waiting "
    "for one of its particles to strike an atomic nucleus in a very quiet detector. Such detectors, tanks of liquid "
    "xenon or argon and crystals cooled close to absolute zero, are buried in mines and mountain tunnels, where the "
    "rock stops the cosmic rays.",
    '"If this would be confirmed, we would get the surprising result that dark matter is present in much greater '
    'amount than luminous matter." - Fritz Zwicky',
    "Dark Matter Searches brings the Underground Physics Laboratory and Gran Sasso on Earth, and the Atom "
    "Interferometer Baseline and the Dark Matter Clock Network for space cities.",
    'A spiral galaxy with a faint dark violet halo glowing around it, and a small round detector tank in the '
    'foreground. Violet, black and silver.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
# space = the ROUND9_GUIDE 5 cap the building sits under (notes section 4)
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    SPEC.append(k)


BAROMETER, SEMINAR, SPARK, CRYSTAL, BUBBLE, QOPTICS, UNDERGROUND, BASELINE = (
    'BUILDING_HZ_BAROMETER_MAKER', 'BUILDING_HZ_THEORETICAL_PHYSICS_SEMINAR', 'BUILDING_HZ_SPARK_GAP_LABORATORY',
    'BUILDING_HZ_CRYSTAL_GROWTH_LABORATORY', 'BUILDING_HZ_BUBBLE_CHAMBER_HALL', 'BUILDING_HZ_QUANTUM_OPTICS_LABORATORY',
    'BUILDING_HZ_UNDERGROUND_PHYSICS_LABORATORY', 'BUILDING_HZ_ATOM_INTERFEROMETER_BASELINE')

# ------------------------------------------------------------------ Air Pressure (Renaissance)
B(key='HZ_BAROMETER_MAKER', kind='REG', name='Barometer Maker', tech=AIR, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_GLASSWARE')],
  eff=[('CommerceChanges', commerce(1, 2))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('GOLD', 2)],
  summary='+1 gold, +2 research, education 3; needs Glassware',
  pedia="Once Torricelli's tube had shown that the height of a column of mercury follows the weight of the air, "
        "instrument makers turned it into a scientific and household tool. The column fell before storms and rose in "
        "fair weather; Robert Boyle and Robert Hooke were among the first to keep weather records with one, and the "
        "word barometer, a measure of weight, entered English in the 1660s. Makers in London, Paris and Florence filled "
        "glass tubes with cleaned mercury, mounted them in carved wooden cases with brass scales and sold them to "
        "physicians, farmers, ship captains and gentlemen. Surveyors carried portable barometers up mountains to "
        "measure heights, since the column falls as one climbs, and in the nineteenth century weather services "
        "gathered the readings of many towns by telegraph to draw maps of high and low pressure and warn of storms.",
  strategy="Weather glasses for sale add gold and research where Glassware is traded. Two of them are needed for the "
           "Physikalisch-Technische Reichsanstalt.",
  icon='A tall wooden barometer case with a round brass dial and a thin glass mercury tube. Polished wood brown, '
       'brass and silver.',
  splash=None)

B(key='HZ_MAGDEBURG_HEMISPHERES', kind='WW', name='Magdeburg Hemispheres', tech=AIR, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist([BAROMETER]))],
  # review r11-rev-t6: the player-wide "+1 research on every Barometer Maker" removed - 7.74 per 1,000 was 1.90 x the
  # Renaissance median (ceiling about 1.6 x); now about 1.39 x
  eff=[('CommerceChanges', commerce(0, 7, 4))] + culture_doubling(1),
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 8), ('TOURISM', 4)], flav=[('SCIENCE', 6), ('CULTURE', 3)], nuke=True,
  summary='+7 research, +4 culture (doubles), Great Scientist points, education 8, '
          'tourism 4; needs pop 6 and a Barometer Maker',
  pedia="Otto von Guericke, mayor of Magdeburg, built one of the first air pumps around 1650 and used it to stage the "
        "most famous demonstration of the age. He fitted together two copper hemispheres about half a metre across, "
        "sealed only by a greased leather ring, and pumped out the air between them. Before the Imperial Diet at "
        "Regensburg in 1654 teams of horses were harnessed to the two halves and could not pull them apart; when a "
        "valve let the air back in, the halves fell open by hand. In 1663 he showed it again before the Elector of "
        "Brandenburg in Berlin. The Jesuit Gaspar Schott described the experiments in print in 1657, "
        "and Guericke's own book, Experimenta Nova, appeared in 1672. The hemispheres made the weight of the air "
        "visible to princes and crowds alike, and a pair of them is kept in the Deutsches Museum in Munich.",
  strategy="The great show of the vacuum brings research, lasting culture, visitors and Great Scientists. It needs a "
           "Barometer Maker in the city.",
  icon='Two large copper hemispheres pressed together into one ball with an iron ring on each side, chains pulling '
       'away left and right. Copper, iron and warm brown.',
  splash='A town square in 1654 under a pale sky: two teams of heavy horses strain on chains in opposite directions, '
         'pulling at a copper ball made of two hemispheres, while a man in a black coat and broad hat watches beside an '
         'air pump on a wooden stand and princes in rich robes look on from a tribune. Copper, chestnut brown, black and '
         'pale gold.')

# ------------------------------------------------------------------ Statistical Mechanics (Industrial)
B(key='HZ_THEORETICAL_PHYSICS_SEMINAR', kind='REG', name='Theoretical Physics Seminar', tech=STM,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 4)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 6)],
  summary='+4 research, 1 Scientist slot, education 6; needs a University',
  pedia="Until the late nineteenth century a professor of physics was expected to teach, demonstrate and experiment "
        "all at once. As the mathematics of heat, light and electricity grew, universities created separate chairs of "
        "theoretical physics: Gustav Kirchhoff took one in Berlin in 1875, and Ludwig Boltzmann held chairs in Graz, "
        "Munich and Vienna, where students crowded his lectures on the theory of gases. A seminar of this kind had a "
        "professor, a few assistants, a library of journals and blackboards instead of a workshop; its members "
        "calculated, read the newest papers aloud and argued over them. Arnold Sommerfeld's Institute for Theoretical "
        "Physics in Munich, from 1906, trained a generation of quantum physicists, among them Peter Debye, Wolfgang "
        "Pauli and Werner Heisenberg. Such small rooms of chalk and paper were where atoms and quanta were first "
        "worked out.",
  strategy="A room of chalk and journals for theorists adds research and a place for a scientist in a city with a "
           "University.",
  icon='A dark green blackboard covered with chalk curves and symbols, a wooden lectern and a stack of journals in '
       'front. Slate green, white chalk and wood brown.',
  splash=None)

# ------------------------------------------------------------------ Field Theory (Industrial)
B(key='HZ_SPARK_GAP_LABORATORY', kind='REG', name='Spark-Gap Laboratory', tech=FLD, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_ELECTRICAL_LABORATORY']))],
  eff=[('CommerceChanges', commerce(0, 4))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5)],
  summary='+4 research, education 4; needs an Electrical Laboratory',
  pedia="Heinrich Hertz's apparatus at Karlsruhe was simple enough to copy in any physics department: an induction "
        "coil drove sparks across a small gap between two brass balls on rods, and a second gap in a ring of wire on "
        "the far side of the room sparked faintly when the waves arrived. Between 1886 and 1888 he showed with it that "
        "electromagnetic waves exist, travel at the speed of light and can be reflected by a metal sheet, focused by a "
        "curved mirror and bent by a large prism of pitch. Laboratories everywhere repeated the experiments, and "
        "experimenters improved the receivers: Edouard Branly's coherer, a glass tube of metal filings, Oliver Lodge's "
        "demonstration at Oxford in 1894, and Jagadish Chandra Bose's very short waves in Calcutta in the mid-1890s. "
        "Within a few years the same apparatus, scaled up and joined to aerials, carried messages across the sea.",
  strategy="Sparks and wire loops for repeating Hertz's experiments add research in a city with an Electrical "
           "Laboratory. Two of them are needed for the Physikalisch-Technische Reichsanstalt.",
  icon='Two brass balls on rods with a bright blue spark jumping the gap between them, a small wire ring beside. '
       'Brass, electric blue and dark wood.',
  splash=None)

B(key='HZ_CAVENDISH_LABORATORY', kind='WW', name='Cavendish Laboratory', tech=FLD, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 14, 3)), ('SpecialistCounts', specialists([(SCI, 2)])),
       ('GlobalBuildingExtraCommerces', gbec([(SPARK, (0, 1)), (SEMINAR, (0, 1))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 12), ('TOURISM', 3)], flav=[('SCIENCE', 8), ('CULTURE', 2)],
  nuke=True,
  summary='+14 research, +3 culture, 2 Scientist slots, every Spark-Gap Laboratory and Theoretical Physics Seminar +1 '
          'research, Great Scientist points, education 12, tourism 3; needs pop 8 and a University',
  pedia="The University of Cambridge founded a chair of experimental physics in 1871 and chose James Clerk Maxwell as "
        "its first professor. William Cavendish, seventh Duke of Devonshire, paid for the building, which opened in "
        "Free School Lane in 1874 and bore the name of his family, among them the chemist and physicist Henry "
        "Cavendish. Maxwell planned it as a place where students made precise measurements with their own hands. His "
        "successors made it the most productive physics laboratory in the world: Lord Rayleigh fixed the electrical "
        "units, J. J. Thomson discovered the electron there in 1897, and in 1932, under Ernest Rutherford, John "
        "Cockcroft and Ernest Walton split the atom with an accelerator while James Chadwick found the neutron. In 1953 "
        "Francis Crick and James Watson worked out the structure of DNA there. Some thirty people who worked in the "
        "laboratory have won Nobel Prizes.",
  strategy="Maxwell's laboratory brings much research, scientists and Great Scientists, and every Spark-Gap Laboratory "
           "and Theoretical Physics Seminar you own does more. It needs a University in the city.",
  icon='A Victorian stone college building with a tall arched gateway and a carved coat of arms above the door. '
       'Pale stone, slate grey and dark green.',
  splash='A narrow Cambridge lane in the 1870s: a grey stone Victorian Gothic building with tall windows and an arched '
         'gateway, a carved shield above it; inside, through a lit window, a bearded man in a dark coat bends over brass '
         'electrical instruments on a long wooden bench while students watch. Grey stone, warm lamp gold, dark green.')

B(key='HZ_CAPSTONE_QUANTUM', kind='NW', name='Physikalisch-Technische Reichsanstalt', tech=FLD,
  adv='ADVISOR_SCIENCE', capstone='QUANTUM', sizes=(1, 0, 0, 2),
  # review r11-rev-t6: bForceNoPrereqScaling as round 8's CAPSTONE_BELL (CU) - the count stays 2 + 2 on the Giant map;
  # trimmed to the capstone rule EXACTLY (tools/capstone_plan.py: 1.5 x own iCost 1740 x Industrial median 5.63 / 1000
  # = 14.7; it was 43.3): the lines on its two prerequisite buildings, +2 research, +1 production = 15.1. No coastal
  # requirement (DECISIONS_R11 19: the QUANTUM tradition is re-targeted to land and air units).
  gates=[('PrereqAmountBuildings', amount([(BAROMETER, 2), (SPARK, 2)])), ('bForceNoPrereqScaling', 1)],
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 2 x 475 + 2 x 870 = 4430; target 1.5 x 4430 x 5.63 /
  # 1000 = 37.4; both strengthening lines +1 -> +3 research, own research 2 -> 1: value 38.1
  eff=[('CommerceChanges', commerce(0, 1)), ('YieldChanges', yields(0, 1)),
       ('GlobalBuildingExtraCommerces', gbec([(BAROMETER, (0, 3)), (SPARK, (0, 3))]))],
  props=[], flav=[('SCIENCE', 7), ('PRODUCTION', 2)],
  summary='capstone: every Barometer Maker and Spark-Gap Laboratory +3 research; +1 research, +1 production, '
          'Tradition of the Quantum for units trained here; needs 2 Barometer '
          'Makers and 2 Spark-Gap Laboratories',
  pedia="The Physikalisch-Technische Reichsanstalt, the Imperial Physical and Technical Institute, was founded in "
        "Berlin-Charlottenburg in 1887 as the first national laboratory for physics and precise measurement. The "
        "industrialist Werner von Siemens gave the land, and Hermann von Helmholtz became its "
        "first president. Its scientific division did pure research, while its technical division tested "
        "thermometers, electric meters and lamps for industry and kept the units by which they were made and sold. "
        "There, in 1899 and 1900, Otto Lummer, Ernst Pringsheim, Heinrich Rubens and Ferdinand Kurlbaum measured the "
        "light given off by a heated cavity with new precision, and their curves were the data from which Max Planck "
        "found his radiation law at the end of 1900. Britain followed with a National Physical Laboratory in 1900 and "
        "the United States with a National Bureau of Standards in 1901.",
  strategy="The national institute of measurement strengthens every Barometer Maker and Spark-Gap Laboratory you "
           "own and gives units trained here the Tradition of the Quantum. It needs two Barometer Makers and two Spark-Gap Laboratories in your empire.",
  icon='A broad red-brick institute building with a central tower, and a small brass standard weight in front. '
       'Red brick, brass and grey.',
  splash='Berlin-Charlottenburg around 1900: a large red-brick institute with a tower stands among trees; in a '
         'darkened laboratory inside, men in dark suits and high collars read a galvanometer beside a glowing furnace '
         'with a small opening, its red light falling on notebooks full of curves. Red brick, ember orange, brass and '
         'deep shadow.')

# ------------------------------------------------------------------ Solid-State Physics (Atomic)
B(key='HZ_CRYSTAL_GROWTH_LABORATORY', kind='REG', name='Crystal Growth Laboratory', tech=SSP, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(['BUILDING_PHYSICS_LAB', 'BUILDING_LABORATORY']))],
  eff=[('CommerceChanges', commerce(0, 6)), ('YieldChanges', yields(0, 2))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 5), ('PRODUCTION', 3)],
  summary='+6 research, +2 production, education 5; needs power and a Physics Lab or a Laboratory',
  pedia="Solid-state devices need crystals far purer and more perfect than nature provides. In 1916 Jan Czochralski "
        "in Berlin found that a crystal of metal could be drawn slowly out of its melt on a seed. At Bell Telephone "
        "Laboratories Gordon Teal and John Little used the method in 1948 to grow single crystals of germanium, and in "
        "the 1950s William Pfann's zone refining swept impurities out of a bar by passing a molten zone along it "
        "again and again. Silicon followed, and with it the transistors and solar cells of the 1950s. A crystal "
        "growth laboratory keeps furnaces under argon or vacuum, seed rods, quartz crucibles and diamond saws; the "
        "cylinders of silicon, sapphire and gallium arsenide it grows are sliced into thin wafers on which every chip "
        "begins.",
  strategy="Furnaces that grow perfect crystals add research and some production in a powered city with a Physics Lab "
           "or a Laboratory.",
  icon='A glowing furnace window with a long shining silicon crystal cylinder being drawn up out of it on a thin rod. '
       'Silver grey, orange glow and steel.',
  splash=None)

# ------------------------------------------------------------------ Particle Physics (Atomic)
B(key='HZ_BUBBLE_CHAMBER_HALL', kind='REG', name='Bubble Chamber Hall', tech=PPH, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(['BUILDING_ACCELERATOR', 'BUILDING_LABORATORY']))],
  eff=[('CommerceChanges', commerce(0, 7)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 6)],
  summary='+7 research, 1 Scientist slot, education 6; needs power and an Accelerator or a Laboratory',
  pedia="The particles from an accelerator are invisible, so physicists built chambers in which they leave a trail. "
        "In 1952 Donald Glaser found that a charged particle passing through a superheated liquid starts a line of "
        "tiny bubbles that a camera can photograph. Luis Alvarez's group at Berkeley built ever larger chambers filled "
        "with liquid hydrogen, and their pictures, measured by teams of trained scanners, revealed dozens of new "
        "short-lived particles in the 1960s. At CERN the heavy-liquid chamber Gargamelle found the weak neutral "
        "current in 1973, the first great confirmation of the electroweak theory, and the Big European Bubble Chamber, "
        "which held some 35 cubic metres of liquid, worked until 1984. Later halls held electronic detectors as tall as houses, but "
        "photographs of curling bubble tracks remain the best-known pictures of particle physics.",
  strategy="A hall of particle tracks adds research and a place for a scientist in a powered city with an Accelerator "
           "or a Laboratory.",
  icon='A big round steel tank with a round glass window, thin white spiral tracks visible inside. Steel grey, black '
       'and white.',
  splash=None)

# ------------------------------------------------------------------ Quantum Entanglement (Information)
B(key='HZ_QUANTUM_OPTICS_LABORATORY', kind='REG', name='Quantum Optics Laboratory', tech=QEN, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 8, 0, 2)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 8)], flav=[('SCIENCE', 6), ('ESPIONAGE', 2)],
  summary='+8 research, +2 espionage, 1 Scientist slot, education 8; needs power and a University',
  pedia="Quantum optics studies light one particle at a time. Its laboratories are darkened rooms with heavy optical "
        "tables floating on air legs, lasers, crystals that split one photon into an entangled pair, and detectors "
        "that count single photons. The field took shape after the first laser of 1960: Roy Glauber's theory of 1963 "
        "explained what makes laser light different from the light of a lamp, and experiments from 1977 on showed light "
        "arriving as single quanta that cannot be divided. In such rooms Alain Aspect tested Bell's inequalities, and "
        "the scheme for sharing secret keys that Charles Bennett and Gilles Brassard published in 1984 was put to its "
        "first tests on the optical bench. Laboratories of this kind built the first links "
        "for quantum key distribution and the first small quantum networks.",
  strategy="Lasers and photon counters add research, a little espionage and a place for a scientist in a powered city "
           "with a University.",
  icon='A black optical table with a green laser beam splitting through small mirrors and a crystal into two beams. '
       'Black, laser green and silver.',
  splash=None)

B(key='HZ_MICIUS_SATELLITE', kind='WW', name='Micius Satellite', tech=QEN, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist([QOPTICS]))],
  eff=[('CommerceChanges', commerce(0, 24, 2, 6)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([(QOPTICS, (0, 2, 0, 1))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 15), ('TOURISM', 3)], flav=[('SCIENCE', 8), ('ESPIONAGE', 3)],
  nuke=True,
  summary='+24 research, +2 culture, +6 espionage, +10 percent research, every Quantum Optics Laboratory +2 research '
          '+1 espionage, Great Scientist points, education 15, tourism 3; needs pop 10 and a Quantum Optics Laboratory',
  pedia="Micius, named after the ancient Chinese philosopher Mozi, who studied light and shadows, was a small "
        "satellite launched from the Jiuquan launch centre in the Gobi Desert in August 2016 for the mission called "
        "Quantum Experiments at Space Scale. Built by physicists of the University of Science and Technology of China "
        "with partners in Vienna, it sent entangled pairs of photons down to two ground stations about 1,200 "
        "kilometres apart, a distance no optical fibre could have bridged. It also shared secret keys with stations on the ground and received the teleported states of photons sent up from "
        "Tibet. Its keys also protected a video call between Beijing and Vienna, and the satellite showed "
        "that quantum links can span continents.",
  strategy="The first quantum satellite brings much research, espionage and Great Scientists, and every Quantum Optics "
           "Laboratory you own does more. It needs a Quantum Optics Laboratory in the city.",
  icon='A small box-shaped satellite with two solar wings and a telescope, sending a thin green beam down to Earth. '
       'Gold foil, dark blue and laser green.',
  splash='Night over a desert mountain ground station: a white telescope dome is open and a thin green laser beam rises '
         'into a starry sky toward a tiny bright satellite with solar wings; a second faint beam joins it to another '
         'station on a far horizon. Deep blue, laser green, white and sand.')

# ------------------------------------------------------------------ Dark Matter Searches (Nanotech)
B(key='HZ_UNDERGROUND_PHYSICS_LABORATORY', kind='REG', name='Underground Physics Laboratory', tech=DMS,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrTerrain', terrain_or(['TERRAIN_HILL', 'TERRAIN_PEAK']))],
  eff=[('CommerceChanges', commerce(0, 14)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 10)], flav=[('SCIENCE', 7)],
  summary='+14 research, 1 Scientist slot, education 10; needs power and hills or a peak near the city',
  pedia="Cosmic rays rain on the surface of the Earth without pause, and a detector waiting for a rare event, a "
        "dark-matter particle or a neutrino from the Sun, would drown in their noise. The answer is to go underground, "
        "where a kilometre or more of rock stops all but a few. In the 1960s Raymond Davis put his tank of cleaning "
        "fluid nearly 1,500 metres down in the Homestake gold mine of South Dakota; later laboratories were dug in salt "
        "and nickel mines, beside road and railway tunnels under the Alps, the Apennines and the Pyrenees, and off a "
        "hydropower tunnel in the mountains of Sichuan. Inside are clean halls with cranes and cryostats, and detectors "
        "kept in ultrapure water or shielded with lead raised from a Roman shipwreck, whose own radioactivity died away "
        "long ago.",
  strategy="A detector hall deep in the rock adds research and a place for a scientist to a powered city with hills "
           "or mountains nearby.",
  icon='A cut-away hillside showing a small lit hall deep inside the rock with a round detector tank. Rock brown, '
       'warm light and steel.',
  splash=None)

B(key='HZ_GRAN_SASSO_UNDERGROUND_LABORATORY', kind='WW', name='Gran Sasso Underground Laboratory', tech=DMS,
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 12), ('PrereqOrTerrain', terrain_or(['TERRAIN_PEAK'])),
         ('PrereqInCityBuildings', blist([UNDERGROUND]))],
  eff=[('CommerceChanges', commerce(0, 45, 5)), ('SpecialistCounts', specialists([(SCI, 2)])),
       ('GlobalBuildingExtraCommerces', gbec([(UNDERGROUND, (0, 4))]))],
  gp=('UNIT_SCIENTIST', 4), props=[('EDUCATION', 20), ('TOURISM', 2)], flav=[('SCIENCE', 9)], nuke=True,
  summary='+45 research, +5 culture, 2 Scientist slots, every Underground Physics Laboratory +4 research, Great '
          'Scientist points, education 20, tourism 2; needs pop 12, a peak near the city and an Underground Physics '
          'Laboratory',
  pedia="The national laboratories of Gran Sasso lie under about 1,400 metres of limestone in the Gran Sasso massif of "
        "the Abruzzo, in central Italy, and are reached from the motorway tunnel that runs beneath the mountain. "
        "Proposed in 1979 and dug beside the tunnel by Italy's institute for nuclear physics, its three great halls, "
        "each about a hundred metres long, were opened to experiments in the late 1980s, making it the largest "
        "underground laboratory in the world. Its gallium detectors caught neutrinos from the Sun's main fusion "
        "reaction in the 1990s, Borexino measured neutrinos from almost every stage of the Sun's burning, and the XENON "
        "series of liquid-xenon detectors set some of the strictest limits on dark-matter particles. CUORE, shielded "
        "with Roman lead, asks whether the neutrino is its own antiparticle.",
  strategy="The world's largest underground laboratory brings much research, scientists and Great Scientists, and "
           "every Underground Physics Laboratory you own does more. It needs an Underground Physics Laboratory in the "
           "city and a peak nearby.",
  icon='A snowy limestone mountain with a small lit tunnel entrance at its foot and a glowing hall drawn inside the '
       'rock. White, grey and warm gold.',
  splash='Inside a mountain: a vast vaulted cavern hall lit by rows of lamps, holding a tall steel water tank with a '
         'staircase around it and a smaller cryostat on scaffolds, a few figures in hard hats tiny beside them; beyond '
         'the rock outline, snowy peaks of the Apennines under a blue sky. Rock grey, steel, white light and blue.')

B(key='HZ_ATOM_INTERFEROMETER_BASELINE', kind='REG', name='Atom Interferometer Baseline', tech=DMS,
  adv='ADVISOR_SCIENCE', cats=SPACE, sizes=(1, 1, 1, 1), space='R9 Nanotech ordinary: commerce 30 of 40, 1 of 2 slots',
  gates=[],
  eff=[('CommerceChanges', commerce(0, 30)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[], flav=[('SCIENCE', 7)],
  summary='space: +30 research, 1 Scientist slot',
  pedia="An atom interferometer splits a cloud of ultracold atoms with pulses of laser light and joins it again, so "
        "that the smallest change in gravity or in the constants of nature shows as a shift in the atoms' waves. On "
        "Earth such instruments are limited by vibration and by the short time an atom can fall; in orbit atoms float "
        "for many seconds. The AEDGE proposal of 2019 called for atom interferometers on two satellites far "
        "apart, linked by laser beams, to listen for very light dark matter and for gravitational waves. A space city that "
        "keeps such a baseline tends the cold-atom sources and the lasers between its stations.",
  strategy="Clouds of cold atoms floating far apart in orbit add much research and a scientist to a space city.",
  icon='Two small satellites far apart joined by a thin red laser line, a tiny glowing cloud of atoms inside each. '
       'Black, red and pale blue.',
  splash=None)

B(key='HZ_DARK_MATTER_CLOCK_NETWORK', kind='REG', name='Dark Matter Clock Network', tech=DMS, adv='ADVISOR_SCIENCE',
  cats=SPACE, sizes=(1, 1, 1, 1), space='R9 Nanotech ordinary: commerce 25 of 40, one percent modifier of 3',
  gates=[('PrereqInCityBuildings', blist([BASELINE]))],
  eff=[('CommerceChanges', commerce(5, 20)), ('CommerceModifiers', commerce(0, 3))],
  props=[], flav=[('SCIENCE', 6), ('GOLD', 1)],
  summary='space: +20 research, +5 gold, +3 percent research; needs an Atom Interferometer Baseline',
  pedia="Some theories hold that dark matter might be not particles but vast thin walls or clumps of a field through "
        "which the Earth sweeps. Andrei Derevianko and Maxim Pospelov proposed in 2014 that a network of atomic clocks "
        "would notice such a wall as a brief glitch in their ticking, travelling from clock to clock, and in 2017 a "
        "team searched sixteen years of data from the clocks aboard navigation satellites for one. A space city that "
        "compares optical clocks across many habitats spreads a far wider and finer net, and the same timing serves "
        "its navigation and its trade.",
  strategy="Comparing the ticking of clocks across many habitats adds research, some gold and a small research bonus "
           "to a space city that keeps an Atom Interferometer Baseline.",
  icon='A ring of small glowing clock faces in black space joined by thin lines, with a faint violet wave passing '
       'through them. Black, gold and violet.',
  splash=None)

# ---------------------------------------------------------------- units: none (notes_LQ.md section 2)
UNITS = []

# ---------------------------------------------------------------- re-home proposals (manual verdicts; rehome_check_r11
# cannot answer draft-only technologies - exit 3 - so each row was run against a live technology at a nearby column)
# review r11-rev-t6: both re-homes WITHDRAWN on the final plan.
# - BUILDING_STANDARD_MODEL (a live World Wonder) Modern Physics (new 101) -> Particle Physics (new 113): 12 new-grid
#   columns later (rehome_check_r11.py: 9.5 cost columns later, SAFE-LATER) - over the round's limit "no re-home moves a
#   live wonder more than 9 columns later" (DECISIONS_R11 10, RT / RK rulings).
# - BUILDING_QUANTUM_LAB Quantum Teleportation (new 128) -> Quantum Entanglement (new 136): the plan put Quantum
#   Entanglement AFTER Quantum Teleportation, so the move is 8 columns LATER, and rehome_check_r11.py says RISKY
#   (BUILDING_EXPERIMENTAL_QUANTUM_COMPUTER would wait 6.5 more columns).
REHOME = []

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Evangelista Torricelli', 'Italian physicist and mathematician, 1608-1647; the mercury barometer (1643)'),
    ('UNIT_GREAT_ENGINEER', 'Otto von Guericke', 'German engineer and mayor of Magdeburg, 1602-1686; air pump, Magdeburg hemispheres (1654)'),
    ('UNIT_SCIENTIST', 'Ludwig Boltzmann', 'Austrian physicist, 1844-1906; statistical meaning of entropy (1877)'),
    ('UNIT_SCIENTIST', 'Josiah Willard Gibbs', 'American physicist, 1839-1903; Elementary Principles in Statistical Mechanics (1902)'),
    ('UNIT_SCIENTIST', 'Arnold Sommerfeld', 'German physicist, 1868-1951; Munich institute for theoretical physics (1906)'),
    ('UNIT_SCIENTIST', 'Felix Bloch', 'Swiss-American physicist, 1905-1983; electrons in crystal lattices (1928), Nobel Prize 1952'),
    ('UNIT_GREAT_ENGINEER', 'Walter Brattain', 'American physicist, 1902-1987; the point-contact transistor (1947), Nobel Prize 1956'),
    ('UNIT_SCIENTIST', 'Donald Glaser', 'American physicist, 1926-2013; the bubble chamber (1952), Nobel Prize 1960'),
    ('UNIT_SCIENTIST', 'Abdus Salam', 'Pakistani physicist, 1926-1996; electroweak theory, Nobel Prize 1979; founded the ICTP at Trieste'),
    ('UNIT_SCIENTIST', 'Chien-Shiung Wu', 'Chinese-American physicist, 1912-1997; parity violation experiment (1956-57)'),
    ('UNIT_SCIENTIST', 'Satyendra Nath Bose', 'Indian physicist, 1894-1974; Bose statistics (1924)'),
    ('UNIT_SCIENTIST', 'Vera Rubin', 'American astronomer, 1928-2016; galaxy rotation curves, evidence for dark matter'),
]

HINTS = [
    "The Physikalisch-Technische Reichsanstalt, the capstone of the Quantum, needs two Barometer Makers and two "
    "Spark-Gap Laboratories in your empire, and it strengthens every one of them you own.",
    "Space cities can keep an Atom Interferometer Baseline once Dark Matter Searches is known, and the baseline opens "
    "the way to the Dark Matter Clock Network.",
]


# ====================================================================================== EMIT: buildings
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child_, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child_, x, child_))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('capstone') and TRADITION_ON:        # schema order: immediately before MapCategoryTypes
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + e['capstone'])])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    if is_space(e) and e['kind'] == 'NW':
        s = (s[0], 0, 0, s[3])
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 20 if (is_space(e) and e['kind'] == 'WW') else {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


# ====================================================================================== WRITE
def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def text_entries():
    out = []
    for t in ORDER:
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    want = set(DRAFT_LQ) | set(PLAN_LQ)
    missing = sorted(want - set(TECHS)) + sorted(set(TECHS) - want)
    if missing:
        sys.exit('techs not matching the draft / plan: %s' % missing)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch LQ (round 11 "Grandeur", thread "the Quantum"): physics - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder; generated by staging/LQ/_work/gen_lq.py -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
               sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(LQ, 'Modules', 'Horizons', 'Horizons_LQ_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(LQ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LQ_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in ORDER:
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(LQ, 'techs_LQ.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in ORDER:
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              esc(TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.'))))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], esc(e['splash'] + ' %s splash; no readable text.' % label))))
    write(os.path.join(LQ, 'art_LQ.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(LQ, 'rehome_LQ.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(LQ, 'gp_names_LQ.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(LQ, 'hints_LQ.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNITS), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-40s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))
    if USE_TRADITION and not TRADITION_ON:
        print('TRADITION PENDING: %s is not staged yet (batch NA) - the capstone block is left out; re-run after NA' % TRADITION)
    for t in ORDER:
        if t in PROVISIONAL:
            print('PROVISIONAL: %s (cost_col %d = median of the live %s technologies)' % (t, cost_col(t), tech_era(t)))


if __name__ == '__main__':
    main()
