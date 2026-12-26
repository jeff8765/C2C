# -*- coding: ascii -*-
"""Generator for Horizons batch RZ (round 11 "Grandeur"): the thread "the Dome" - astronomy and cosmology.

    python gen_rz.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RZ_CIV4BuildingInfos.xml        9 ordinary buildings (2 orbital), 4 World Wonders, capstone
  Modules\\Horizons\\Horizons_RZ_CIV4UnitInfos.xml            2 recon units (clones of the live Survey Party)
  Modules\\Horizons\\Horizons_RZ_CIV4ArtDefines_Unit.xml      their art defines (live model, own button)
  XML\\GameText\\Modules\\Horizons\\Horizons_RZ_CIV4GameText.xml   buildings, units, the four texts of the 8 technologies
  techs_RZ.tsv, art_RZ.tsv, rehome_RZ.tsv, gp_names_RZ.tsv, hints_RZ.json
Prices come from content\\r11\\TECH_PLAN_R11.tsv (cost_col) at every run (ROUND11_GUIDE 4.2); a technology that is not
in the plan yet gets a PROVISIONAL cost_col = the median cost_col of the live technologies of its draft era, and a line
"PROVISIONAL: <type>" is printed. Edit here and re-run; never hand-edit the generated files. notes_RZ.md is by hand.
Pattern: round 8 batch CL (gen_cl.py) for buildings, batch MB (gen_mb.py) for units.
"""
import copy, io, json, os, re, statistics, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RZ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RZ))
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
THREAD = 'RZ'

USE_TRADITION = True          # the capstone's free promotion (batch NA writes PROMOTION_HZ_TRADITION_DOME)
TRADITION = 'PROMOTION_HZ_TRADITION_DOME'


def tradition_known():
    """the block is written only once the promotion exists (live, or staged by batch NA): validate_r11 refuses an
    unknown identifier, and a FreePromoType naming a missing promotion fails at load"""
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
PLAN_RZ = dict((d['type'], d) for d in PLAN_ROWS if d.get('round') == '11' and d.get('thread') == THREAD)
PLAN_ALL = dict((d['type'], d) for d in PLAN_ROWS)
DRAFT_RZ = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == THREAD and d.get('priority') == 'must')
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


def unit_cost(tech, override=None):
    """the column's median unit cost; an override is used where that median is skewed (notes section 3)"""
    if override:
        return override
    return int(float(LEVEL[cost_col(tech)]['median_unit']))


def tech_era(tech):
    if tech in PLAN_RZ:
        return era_type(PLAN_RZ[tech]['era'])
    return era_type(DRAFT_RZ[tech]['era'])


def tech_name(t):
    if t in PLAN_ALL and PLAN_ALL[t].get('name'):
        return PLAN_ALL[t]['name']
    if t in DRAFT_ALL:
        return DRAFT_ALL[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    """display names of the technologies that require t: the plan's required_by, else the draft's 'to' column"""
    if t in PLAN_RZ:
        return [tech_name(x.split(':')[0]) for x in PLAN_RZ[t]['required_by'].split()]
    return [re.sub(r'\s*\(.*\)$', '', x).strip() for x in DRAFT_RZ[t]['to'].split(';') if x.strip()]


def strategy_text(t):
    names = leads_to(t)
    if not names:
        return TECHS[t][6] + '.'
    # review r11-rev-t4: no "it leads to <technology>" (THREAD_NOTES 3, REVIEW_BRIEF 5; half the arrows are layout arrows)
    return TECHS[t][6] + '.'


# ------------------------------------------------------------------ XML value helpers (CL pattern)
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


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


SCI = 'SPECIALIST_SCIENTIST'
CAT, NEO, CEL, APH, HEL, SPT, MMA, HYP = (
    'TECH_HZ_STAR_CATALOGUES', 'TECH_HZ_NAKED_EYE_OBSERVATORIES', 'TECH_HZ_CELESTIAL_MECHANICS',
    'TECH_HZ_ASTROPHOTOGRAPHY', 'TECH_HZ_HELIOPHYSICS', 'TECH_HZ_SPACE_TELESCOPES',
    'TECH_HZ_MULTI_MESSENGER_ASTRONOMY', 'TECH_HZ_HYPERTELESCOPES')
ORDER = [CAT, NEO, CEL, APH, HEL, SPT, MMA, HYP]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[CAT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_CULTURE:2', 'bGoodyTech:1',
    'Pliny the Elder, Natural History II.24 (II.95 in modern numbering), trans. John Bostock and H. T. Riley, The '
    'Natural History of Pliny, vol. I (London: Bohn, 1855) (Perseus / archive.org plinysnaturalhis00plinrich)',
    "A star catalogue lists the fixed stars with their places in the sky, so that anyone can find them again and see "
    "whether the heavens change. In China, Shi Shen and Gan De of the Warring States period, in the fourth century BC, "
    "drew up lists of constellations and star positions that survive in later compilations, the oldest such tradition "
    "in the world. In the Greek world Hipparchus, working on Rhodes in the second century BC, recorded the positions of "
    "some 850 stars, ranked them by brightness and, comparing his figures with older ones, found that the whole starry "
    "sphere slowly shifts against the equinoxes. Ptolemy's Almagest, written in Alexandria around AD 150, listed 1,022 "
    "stars in 48 constellations, and the Persian astronomer al-Sufi revised it in his Book of Fixed Stars of about "
    "964. Star lists became the fixed frame against which planets, comets and calendars were measured.",
    '"...the same individual attempted, what might seem presumptuous even in a deity, viz. to number the stars for '
    'posterity..." - Pliny the Elder',
    "Star Catalogues brings the Astronomers' Terrace and the Lingtai of Luoyang",
    'A dark blue night sky disc with a few bright gold stars joined by thin lines into a constellation, and a rolled '
    'parchment list below it. Night blue, gold and parchment.')
TECHS[NEO] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_CULTURE:3', '',
    'Psalm 19:1, King James Version (1611)',
    "Before the telescope, astronomers could only sharpen their eyes with bigger instruments: the larger the scale, "
    "the finer the angle it could read. From the thirteenth century rulers founded observatories as institutions, "
    "with staffs, libraries and great instruments built into the ground. Hulagu Khan gave Nasir al-Din al-Tusi an "
    "observatory at Maragheh in north-western Iran in 1259. In China the astronomer Guo Shoujing raised a great gnomon "
    "tower at Gaocheng in 1276 for the Shoushi calendar of the Yuan dynasty, adopted in 1281. Ulugh Beg, the ruler of "
    "Samarkand, built a three-storey observatory there in the 1420s around a meridian arc some forty metres in radius, "
    "and his star catalogue was the first wholly new one since Ptolemy's. In 1576 Tycho Brahe began Uraniborg on the "
    "Danish island of Hven, and its measurements, good to a minute or two of arc, let Johannes Kepler find the true "
    "orbits of the planets. Their tables and instruments passed on to the age of Astronomy and the telescope.",
    '"The heavens declare the glory of God; and the firmament sheweth his handywork." - Psalm 19',
    "Naked-Eye Observatories brings the Mural Quadrant and the Maragheh Observatory, and Uraniborg is founded on it",
    'A tall curved stone meridian arc rising from a trench toward a starry sky, a small figure sighting along it. '
    'Sandstone ochre, night blue and white stars.')
TECHS[CEL] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_GOLD:2', '',
    'Isaac Newton, Principia, Book III, General Scholium (2nd edition 1713), trans. Andrew Motte, The Mathematical '
    'Principles of Natural Philosophy (London, 1729), vol. II, p. 388 (Wikisource)',
    "Celestial mechanics computes the motions of the heavenly bodies from the forces that act on them. Johannes Kepler "
    "had found from Tycho Brahe's observations that the planets move in ellipses, and in 1687 Isaac Newton's Principia "
    "derived Kepler's laws from the laws of motion and one law of universal gravitation. Edmond Halley, who paid for the printing, applied it to comets and predicted that the comet of 1682 "
    "would return; Alexis Clairaut and his helpers computed the pull of Jupiter and Saturn on it, and the comet was "
    "seen again on Christmas night 1758. Pierre-Simon Laplace gathered the theory in his Traite de mecanique celeste "
    "(1799-1825). Its greatest triumph came in 1846, when Urbain Le Verrier calculated where an unseen planet must be "
    "to disturb the orbit of Uranus, and on 23 September Johann Galle found Neptune within a degree of that place. The "
    "same mathematics gave navigators their lunar tables and surveyors the true figure of the Earth.",
    '"This most beautiful system of the sun, planets, and comets, could only proceed from the counsel and dominion of '
    'an intelligent and powerful Being." - Isaac Newton',
    "Celestial Mechanics brings the Orrery Workshop, the Principia and the Geodesic Mission",
    'A brass orrery: a golden sun in the centre and small planets on curved arms, one ellipse orbit drawn in a thin '
    'white line. Brass gold, white and dark green.')
TECHS[APH] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_CULTURE:3', '',
    'Henrietta S. Leavitt, "Periods of 25 Variable Stars in the Small Magellanic Cloud", communicated by Edward C. '
    'Pickering, Harvard College Observatory Circular 173 (3 March 1912), p. 3; wording as en.wikiquote prints it with '
    'the surrounding sentences of the Circular ("can readily be drawn ... corresponding to the maxima and minima"), '
    'checked by the reviewer 2026-11-28 (Wikipedia\'s two articles print a variant: "can be readily drawn ... to '
    'maxima and minima ... the Cepheid variables")',
    "The photographic plate became the astronomer's second eye: it does not forget, and in a long exposure it gathers "
    "light that the eye can never see. In March 1840 John William Draper of New York made a daguerreotype of the Moon, "
    "and in 1850 William Cranch Bond and John Adams Whipple at Harvard photographed the star Vega. Sensitive dry "
    "gelatine plates arrived in the 1870s, and in 1880 Henry Draper photographed the Orion Nebula. In 1887 an "
    "international congress in Paris launched the Carte du Ciel, in which some twenty observatories photographed the "
    "whole sky with telescopes of one design. At Harvard College Observatory women employed as computers measured and "
    "classified the stars on hundreds of thousands of plates, and in 1912 one of them, Henrietta Swan Leavitt, "
    "published the relation between the periods and the brightness of the Cepheid variable stars of the Small "
    "Magellanic Cloud. It became a measuring rod for distances beyond the Milky Way, which Edwin Hubble used in the "
    "1920s to show that the spiral nebulae are galaxies far outside our own.",
    '"A straight line can readily be drawn among each of the two series of points corresponding to the maxima and '
    'minima, thus showing that there is a simple relation..." - Henrietta Swan Leavitt',
    "Astrophotography brings the Plate Measuring Bureau, the Yerkes Observatory and the Eclipse Expedition, and the "
    "Astronomical Society of London, the capstone of the Dome, is founded on it",
    'A square glass photographic plate held up against the light, showing black dots of stars on a pale grey ground '
    'with a faint spiral smudge. Grey glass, black and silver.')
TECHS[HEL] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_GROWTH:2', '',
    'Richard C. Carrington, "Description of a Singular Appearance seen in the Sun on September 1, 1859", Monthly '
    'Notices of the Royal Astronomical Society 20 (1859-1860), pp. 13-15 (ADS 1859MNRAS..20...13C)',
    "Heliophysics studies the Sun as a star and the space it fills. For centuries the corona could be seen only during "
    "a total eclipse, until Bernard Lyot built a coronagraph at the Pic du Midi observatory in the Pyrenees in 1930 "
    "that blotted out the bright disc inside the telescope. On 1 September 1859 Richard Carrington watched a flare of "
    "white light on the Sun, and the next night aurorae were seen far south of their usual places while telegraph "
    "lines failed. Ludwig Biermann argued from the tails of comets in 1951 that the Sun blows a constant stream of "
    "particles, Eugene Parker worked out the theory of this solar wind in 1958, and the Mariner 2 probe measured it on "
    "its way to Venus in 1962. Radio telescopes and Satellites now watch the Sun without pause: SOHO, launched in "
    "1995, has watched it from a point between the Sun and the Earth, and in December 2024 the Parker Solar Probe "
    "passed closer to it than any craft before. Forecasting its storms became a service of its own.",
    '"...two patches of intensely bright and white light broke out..." - Richard Carrington',
    "Heliophysics brings the Solar Tower Telescope",
    'A blazing orange sun disc with a looping red prominence arching from its edge and faint streamers of the corona. '
    'Orange, red and black.')
TECHS[SPT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:8;FLAVOR_CULTURE:2', '',
    'Lyman Spitzer Jr., "Astronomical Advantages of an Extra-Terrestrial Observatory", Appendix V of a report for '
    'Project RAND, Douglas Aircraft Company, 1 September 1946; reprinted in Astronomy Quarterly 7 (1990), p. 131',
    "The air that lets us breathe blurs starlight and swallows most of the spectrum: ultraviolet light, X-rays and "
    "much of the infrared never reach the ground. In 1946 the astronomer Lyman Spitzer, in a report for Project RAND "
    "of the Douglas Aircraft Company, set out the advantages of a large telescope in orbit, and once satellites and "
    "the rockets of Astronautics existed, the instruments followed. Uhuru, launched from Kenya in December 1970, made "
    "the first survey of the whole sky in X-rays. The Hubble Space Telescope, launched on 24 April 1990 and repaired "
    "and improved in orbit by five crews of astronauts, measured the expansion of the universe more precisely than "
    "ever before. Chandra followed in 1999 for X-rays, Spitzer in 2003 for the infrared, Kepler in 2009 to watch "
    "150,000 stars for the shadows of passing planets, and the James Webb Space Telescope, launched on 25 December "
    "2021 to a point 1.5 million kilometres from the Earth, sees the first galaxies in infrared light. Space "
    "telescopes turned the planets of other stars from a guess into a census.",
    '"...to uncover new phenomena not yet imagined, and perhaps to modify profoundly our basic concepts of space and '
    'time." - Lyman Spitzer',
    "Space Telescopes brings the Space Telescope Operations Centre, and the James Webb Space Telescope is built on it",
    'A cylindrical space telescope with an open aperture door and two solar panel wings, floating above the blue curve '
    'of the Earth. Silver, gold foil and deep blue.')
TECHS[MMA] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:8;FLAVOR_PRODUCTION:1', '',
    'Wolfgang Pauli, open letter to the physicists meeting at Tubingen, Zurich, 4 December 1930 ("Dear radioactive '
    'ladies and gentlemen"), English translation as printed by L. M. Brown, "The idea of the neutrino", Physics '
    'Today 31 (9), September 1978, p. 27',
    "For most of history every message from the sky came as light. In 1930 Wolfgang Pauli proposed the neutrino, a "
    "particle so aloof that it passes through the Earth; Clyde Cowan and Frederick Reines detected it at a nuclear "
    "reactor in 1956, and from 1968 Raymond Davis counted the few neutrinos of the Sun caught in a tank of cleaning "
    "fluid deep in the Homestake gold mine in South Dakota. On 23 February 1987 detectors in Japan, the United States "
    "and the Soviet Union recorded two dozen neutrinos from a supernova in the Large Magellanic Cloud, hours before "
    "its light was seen. IceCube, a cubic kilometre of Antarctic ice threaded with sensors, was finished in 2010. On "
    "14 September 2015 the two detectors of LIGO recorded gravitational waves from two merging black holes, and on 17 "
    "August 2017 the merger of two neutron stars was caught in gravitational waves, gamma rays and light by some "
    "seventy observatories. A space interferometer, LISA, is planned for the 2030s. Such signals test physics where "
    "no laboratory can reach.",
    '"I have hit upon a desperate remedy to save the exchange theorem of statistics and the energy theorem." '
    '- Wolfgang Pauli',
    "Multi-Messenger Astronomy brings the Cosmic Ray Observatory, and the Neutrino Observatory is built on it",
    'Three converging arrows of different colours, a wavy line, a dotted line and a straight ray, meeting at one '
    'bright point in a dark sky. Violet, green, gold on black.')
TECHS[HYP] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:8;FLAVOR_CULTURE:2', '',
    'William Herschel, remark to the poet Thomas Campbell at Slough, September 1813, in Campbell\'s letter quoted by '
    'William Beattie, Life and Letters of Thomas Campbell (London, 1849), vol. II, p. 234 (archive.org)',
    "A telescope's sharpness is set by its width, and no single mirror can be made kilometres across. Interferometers "
    "combine the light of separate telescopes instead. Hippolyte Fizeau suggested it in 1868; Albert Michelson and "
    "Francis Pease measured the width of the star Betelgeuse with a twenty-foot beam on the great Mount Wilson "
    "telescope in 1920; and in 1975 Antoine Labeyrie, at Nice, combined the visible light of two separate telescopes "
    "for the first time. In 1996 Labeyrie proposed the hypertelescope: many small mirrors spread over a huge, "
    "diluted aperture, their beams concentrated so that the combined image keeps nearly all the light. In space, "
    "flotillas of mirrors flying in formation, assembled and tended by crews and robots in orbit, could spread over "
    "hundreds of kilometres, and studies of the 2000s, among them NASA's Stellar Imager and Labeyrie's Exo-Earth "
    "Imager, described arrays that would map the spots on other stars and show the continents of planets around "
    "the nearest ones. A still larger step would use the gravity of the Sun itself as a lens.",
    '"I have looked further into space than ever human being did before me." - William Herschel',
    "Hypertelescopes brings the Formation-Flying Mirror Array and the Stellar Imager for space cities, and The "
    "Hypertelescope is built on it",
    'A wide shallow bowl of many small round mirrors floating in black space, thin light beams from each converging '
    'on one small craft above them. Silver, white and black.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
# space = the ROUND9_GUIDE 5 cap the building sits under (notes section 4)
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    SPEC.append(k)


TERRACE, QUADRANT, ORRERY, PLATES = ('BUILDING_HZ_ASTRONOMERS_TERRACE', 'BUILDING_HZ_MURAL_QUADRANT',
                                     'BUILDING_HZ_ORRERY_WORKSHOP', 'BUILDING_HZ_PLATE_MEASURING_BUREAU')

# ------------------------------------------------------------------ Star Catalogues (Classical)
B(key='HZ_ASTRONOMERS_TERRACE', kind='REG', name="Astronomers' Terrace", tech=CAT, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_ASTROLOGY_SCHOOL', 'BUILDING_OBSERVATORY']))],
  eff=[('CommerceChanges', commerce(0, 2, 1))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('CULTURE', 2)],
  summary='+2 research, +1 culture, education 3; needs an Astrology School or an Observatory',
  pedia="Long before telescopes the sky was watched from raised platforms where the horizon lay open on every side. "
        "The Babylonian astronomical diaries, kept night after night from the seventh century BC, recorded the Moon, "
        "the planets and the weather; Chinese courts built observation terraces for the officials who kept the "
        "calendar and read the omens of the state; and Hipparchus worked on the island of Rhodes. On a terrace the "
        "watchers set up a gnomon, sighting tubes and rings marked in degrees, and noted where each star rose and set "
        "and when it crossed the meridian. The lists they made there became the first star catalogues, and the men "
        "who kept them were trusted with the calendar on which sowing, festivals and taxes depended.",
  strategy="A platform for watching the sky adds research and a little culture where astrologers already work. Two of "
           "them are needed for the Astronomical Society of London.",
  icon='A square stone platform with steps, a tall bronze gnomon and a ring instrument on top, under a starry sky. '
       'Stone grey, bronze and night blue.',
  splash=None)

B(key='HZ_LINGTAI_OF_LUOYANG', kind='WW', name='Lingtai of Luoyang', tech=CAT, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist([TERRACE]))],
  eff=[('CommerceChanges', commerce(0, 5, 3))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([(TERRACE, (0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 8), ('TOURISM', 2)], flav=[('SCIENCE', 6), ('CULTURE', 3)], nuke=True,
  summary="+5 research, +3 culture (doubles), every Astronomers' Terrace +1 research, Great Scientist points, "
          "education 8, tourism 2; needs pop 5 and an Astronomers' Terrace",
  pedia="The Lingtai, the Spirit Terrace, was the imperial observatory of the Eastern Han dynasty, built in AD 56 under "
        "Emperor Guangwu on the southern outskirts of the capital, Luoyang. A tall platform of rammed earth stood in "
        "a walled precinct with instruments on its top, and the officials of the Grand Astrologer's bureau watched the "
        "sky there for the calendar and for omens. Zhang Heng, chief astronomer from 115 to 120 and again from 126 to "
        "133, built a water-driven armillary sphere and wrote the Ling Xian, which counted some 2,500 stars besides "
        "thousands of faint ones. The remains of the platform still stand south of the old city of Luoyang in Henan.",
  strategy="The Han observatory adds research, lasting culture and Great Scientists, and every Astronomers' Terrace "
           "you own sees a little more. It needs an Astronomers' Terrace in the city.",
  icon='A high square rammed-earth terrace with a small pavilion and a bronze armillary sphere on top. Ochre earth, '
       'red lacquer and bronze.',
  splash='Night over Han-dynasty Luoyang: a broad, high terrace of rammed earth with stairs on its sides rises inside a '
         'walled precinct; on top, robed officials stand beside a bronze armillary sphere and a water clock, one '
         'pointing to a bright star while a clerk writes on bamboo strips by lamplight. Ochre, red lacquer, bronze and '
         'deep night blue.')

# ------------------------------------------------------------------ Naked-Eye Observatories (Medieval)
B(key='HZ_MURAL_QUADRANT', kind='REG', name='Mural Quadrant', tech=NEO, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist([TERRACE]))],
  eff=[('CommerceChanges', commerce(0, 3))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5)],
  summary="+3 research, education 4; needs an Astronomers' Terrace",
  pedia="A mural quadrant is a quarter circle of brass or stone fixed to a wall that runs exactly north and south, so "
        "that the height of a star can be read at the moment it crosses the meridian. The bigger the arc, the finer "
        "its scale. At Maragheh the instrument maker Mu'ayyad al-Din al-Urdi built one of more than four metres "
        "radius; Ulugh Beg's meridian arc at Samarkand, sunk into a trench cut in the hill, reached about forty "
        "metres; Tycho Brahe had his own portrait painted inside the arc of his quadrant at Uraniborg; and John "
        "Flamsteed's mural arc at Greenwich, from 1689, fixed the stars of the first Greenwich catalogue. Observers "
        "read the scale while a clock or an assistant marked the time of the crossing.",
  strategy="A great meridian instrument adds research to a city that already watches the sky. Two of them are needed "
           "for the Astronomical Society of London.",
  icon='A quarter-circle brass arc fixed to a stone wall, with a sighting arm and a degree scale. Brass gold and stone '
       'grey.',
  splash=None)

B(key='HZ_MARAGHEH_OBSERVATORY', kind='WW', name='Maragheh Observatory', tech=NEO, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist([QUADRANT]))],
  eff=[('CommerceChanges', commerce(0, 6, 2)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([(QUADRANT, (0, 1))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 10), ('TOURISM', 2)], flav=[('SCIENCE', 7), ('CULTURE', 2)],
  nuke=True,
  summary='+6 research, +2 culture, +10 percent research, every Mural Quadrant +1 research, Great Scientist points, '
          'education 10, tourism 2; needs pop 6 and a Mural Quadrant',
  pedia="In 1259 the Mongol ruler Hulagu Khan, conqueror of Baghdad, gave the scholar Nasir al-Din al-Tusi the means to "
        "build an observatory on a hill west of Maragheh, his capital in north-western Iran. It was the largest of its "
        "age: a central tower with a great mural quadrant, an armillary sphere and other instruments designed by "
        "Mu'ayyad al-Din al-Urdi, a library and a school, and astronomers came to it from as far away as China. After some twelve years of observation al-Tusi completed the Zij-i Ilkhani, tables of the "
        "planets and stars for the Ilkhanid court. His Tusi couple, which makes straight motion out of two circles, "
        "appears again in the planetary models of Copernicus. The observatory fell into ruin in the fourteenth "
        "century, and its foundations were excavated in the 1970s.",
  strategy="The great observatory of the Ilkhans brings research, a research bonus and Great Scientists, and every "
           "Mural Quadrant you own reads the sky more finely. It needs a Mural Quadrant in the city.",
  icon='A round tower on a rocky hill with a long curved quadrant wall beside it, under stars. Sandstone, turquoise '
       'tile and night blue.',
  splash='A rocky hilltop above the town of Maragheh in the thirteenth century: a round domed tower with turquoise tiles, '
         'a long curved stone quadrant wall and a ring-shaped armillary sphere stand in the evening light, while '
         'scholars in turbans and robes compare a manuscript of tables with the first stars. Sandstone gold, turquoise, '
         'violet dusk sky.')

# ------------------------------------------------------------------ Celestial Mechanics (Renaissance)
B(key='HZ_ORRERY_WORKSHOP', kind='REG', name='Orrery Workshop', tech=CEL, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_BRASS_WARES')],
  eff=[('CommerceChanges', commerce(2, 1, 1))],
  props=[('EDUCATION', 2)], flav=[('GOLD', 3), ('SCIENCE', 2), ('CULTURE', 2)],
  summary='+2 gold, +1 research, +1 culture, education 2; needs Brass Wares',
  pedia="An orrery is a clockwork model of the solar system in which the planets turn round the Sun at their true "
        "relative speeds. About 1704 the London clockmakers George Graham and Thomas Tompion built one, and John Rowley "
        "made a copy for Charles Boyle, fourth Earl of Orrery, whose title gave the machines their name. Instrument "
        "makers built orreries for universities, lecturers and wealthy homes, and travelling lecturers drew paying "
        "crowds to watch the planets move by candlelight, as Joseph Wright of Derby painted in A Philosopher Lecturing "
        "on the Orrery around 1766. In the Frisian town of Franeker the wool carder Eise Eisinga built a planetarium "
        "into the ceiling of his living room between 1774 and 1781, and it still runs.",
  strategy="Brass planetary machines sell well and teach the new astronomy, adding gold, research and culture. The "
           "workshop needs Brass Wares.",
  icon='A brass orrery on a round wooden base, a golden sun in the middle and small planet balls on curved arms. '
       'Brass, wood brown and gold.',
  splash=None)

B(key='HZ_PRINCIPIA', kind='WW', name='Principia', tech=CEL, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('Bonus', 'BONUS_BOOKS'), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 8, 4))] + culture_doubling(1) + [('CommerceModifiers', commerce(0, 10))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 10)], flav=[('SCIENCE', 7), ('CULTURE', 3)], nuke=True,
  summary='+8 research, +4 culture (doubles), +10 percent research, Great Scientist points, education 10; needs Books '
          'and a University',
  pedia="Philosophiae Naturalis Principia Mathematica, the Mathematical Principles of Natural Philosophy, was published "
        "in London in 1687 with the imprimatur of the Royal Society, signed in 1686 by its president Samuel Pepys. "
        "Isaac Newton wrote it in about eighteen months after Edmond Halley visited him in Cambridge in 1684 and asked "
        "what curve a planet would follow under a force that weakens with the square of the distance. Halley saw the "
        "book through the press and paid for its printing himself. In three books Newton set out his laws of motion "
        "and of universal gravitation and derived from them the orbits of the planets, the paths of comets and the "
        "tides, and he showed that the Earth must be flattened at the poles. A few hundred copies of the first "
        "edition were printed; revised editions followed in 1713 and 1726.",
  strategy="The book that explained the heavens brings research, a research bonus, lasting culture and Great "
           "Scientists. It needs Books and a University in the city.",
  icon='A thick leather-bound book lying open, its pages showing a geometric diagram of an ellipse with the Sun at one '
       'focus. Brown leather, cream paper, black ink.',
  splash='A wood-panelled study in Cambridge in 1686: by the light of a window and a candle, a man in a long wig and '
         'dark gown bends over a table covered with handwritten sheets and geometric diagrams of orbits, a brass '
         'telescope and a prism beside him, the printed title page of a large book propped against a stack of papers. '
         'Warm brown wood, candle gold, cream paper.')

# ------------------------------------------------------------------ Astrophotography (Industrial)
B(key='HZ_PLATE_MEASURING_BUREAU', kind='REG', name='Plate Measuring Bureau', tech=APH, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_OBSERVATORY']))],
  eff=[('CommerceChanges', commerce(0, 5)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 5)],
  summary='+5 research, 1 Scientist slot, education 5; needs an Observatory',
  pedia="Photographing the sky produced glass plates faster than astronomers could read them, and reading them became "
        "office work. At Harvard College Observatory the director Edward Pickering employed women from 1881 as "
        "computers to measure and classify the stars on its plates; Williamina Fleming, Annie Jump Cannon and "
        "Henrietta Swan Leavitt were among them, and the collection grew to about half a million plates. The "
        "observatories of the Carte du Ciel set up bureaus with measuring machines, in which a plate lay under a "
        "microscope and the place of every star was read against a fine grid printed on the glass; the work went on "
        "for decades and filled the many volumes of the Astrographic Catalogue. Much of it was done by women who were "
        "paid far less than the astronomers they served.",
  strategy="Teams of computers turn photographic plates into catalogues: research and a place for a scientist in a "
           "city with an Observatory. The Yerkes Observatory makes every bureau stronger.",
  icon='A wooden desk with a glass plate on a lit measuring stage under a brass microscope, a ledger beside it. '
       'Wood brown, brass and pale glass.',
  splash=None)

B(key='HZ_YERKES_OBSERVATORY', kind='WW', name='Yerkes Observatory', tech=APH, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_OBSERVATORY']))],
  eff=[('CommerceChanges', commerce(0, 12, 3)), ('SpecialistCounts', specialists([(SCI, 2)])),
       ('GlobalBuildingExtraCommerces', gbec([(PLATES, (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 3)], flav=[('SCIENCE', 7), ('CULTURE', 2)], nuke=True,
  summary='+12 research, +3 culture, 2 Scientist slots, every Plate Measuring Bureau +2 research, Great Scientist '
          'points, education 10, tourism 3; needs pop 8 and an Observatory',
  pedia="Yerkes Observatory at Williams Bay, Wisconsin, was founded by the University of Chicago with money from the "
        "streetcar magnate Charles Tyson Yerkes and opened in October 1897. Its young director, George Ellery Hale, who "
        "had founded the Astrophysical Journal two years before, wanted a laboratory for the physics of the stars, and "
        "the observatory housed the largest refracting telescope ever used for astronomy: a lens 40 inches, about 102 "
        "centimetres, across, ground by Alvan Clark and Sons, in a tube some nineteen metres long. Edward Emerson "
        "Barnard photographed comets and the dark clouds of the Milky Way there, Frank Schlesinger measured the "
        "distances of stars on photographs, and Edwin Hubble wrote his doctoral thesis on faint nebulae. The "
        "observatory has been called the birthplace of modern astrophysics.",
  strategy="The great refractor of the age of photography brings research, scientists and Great Scientists, and every "
           "Plate Measuring Bureau you own measures faster. It needs an Observatory in the city.",
  icon='A large pale stone observatory with a big central dome and two smaller domes, its slit open to the night. '
       'Cream stone, copper green and night blue.',
  splash='Night at Williams Bay, Wisconsin, in 1900: a long Romanesque building of cream stone with carved columns '
         'and three domes stands on a lawn above a dark lake; the great dome is open and a huge refracting telescope '
         'tube points out of the slit at the Milky Way, while a lamp glows in a window below. Cream stone, dark green '
         'copper, deep blue and silver stars.')

B(key='HZ_CAPSTONE_DOME', kind='NW', name='Astronomical Society of London', tech=APH, adv='ADVISOR_SCIENCE',
  capstone='DOME', sizes=(1, 0, 0, 2),
  # review r11-rev-t4: trimmed to the capstone rule EXACTLY: 1.5 x 1740 x Industrial median 5.63 / 1000 = 14.7; now
  # 15.0 (two GBEC lines of +1 research = 12.0, Great Scientist points 1 = 3.0; was 46); bForceNoPrereqScaling as
  # round 8's CAPSTONE_BELL.
  gates=[('PrereqAmountBuildings', amount([(TERRACE, 2), (QUADRANT, 2)])), ('bForceNoPrereqScaling', 1)],
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 2 x 243 + 2 x 380 = 2986; target 1.5 x 2986 x 5.63 /
  # 1000 = 25.2; Terrace +1 -> +2 research, Quadrant +1 research +1 culture: value 24.6
  eff=[('GlobalBuildingExtraCommerces', gbec([(TERRACE, (0, 2)), (QUADRANT, (0, 1, 1))]))],
  gp=('UNIT_SCIENTIST', 1), props=[], flav=[('SCIENCE', 6), ('CULTURE', 2)],
  summary="capstone: every Astronomers' Terrace +2 research, every Mural Quadrant +1 research +1 culture, Great Scientist points, Tradition of "
          "the Dome for units trained here; needs 2 Astronomers' Terraces and 2 Mural Quadrants (not scaled with the "
          "map)",
  pedia="On 12 January 1820 fourteen gentlemen met at the Freemasons' Tavern in London and founded the Astronomical "
        "Society of London, to encourage astronomy and above all the computing and checking of the tables on which "
        "astronomers and navigators relied. Among its founders were the mathematician Charles Babbage, the astronomer "
        "John Herschel and the stockbroker Francis Baily, and the aged William Herschel became its first president. The "
        "society awarded its first gold medals in 1824, began its Monthly Notices in 1827 and received a royal "
        "charter in 1831 as the Royal Astronomical Society. In 1835 it elected Caroline Herschel and Mary Somerville "
        "its first women members, as honorary members. Its meetings and journals joined amateurs and professionals, "
        "observers at telescopes and calculators at their desks, across Britain and far beyond.",
  strategy="The society of astronomers strengthens every terrace and quadrant you own, trains Great Scientists and "
           "gives units trained here the Tradition of the Dome. It needs two Astronomers' Terraces and two Mural "
           "Quadrants in your empire.",
  icon='A heavy gold medal showing a telescope and stars on a dark red ribbon. Gold, crimson and black.',
  splash='A crowded candlelit tavern room in London in 1820: gentlemen in dark coats and high collars sit and stand '
         'around a long table covered with star charts, printed tables and a small brass telescope, one of them '
         'reading out a resolution from a sheet of paper. Warm candle gold, dark wood, red curtains.')

# ------------------------------------------------------------------ Heliophysics (Atomic)
B(key='HZ_SOLAR_TOWER_TELESCOPE', kind='REG', name='Solar Tower Telescope', tech=HEL, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_OBSERVATORY']))],
  eff=[('CommerceChanges', commerce(0, 7, 1)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 6)],
  summary='+7 research, +1 culture, 1 Scientist slot, education 5; needs an Observatory',
  pedia="The Sun is so bright that the trouble in observing it is not too little light but heat and shimmering air. "
        "In 1907 George Ellery Hale built a tower telescope on Mount Wilson in California: a mirror at the top of a "
        "steel tower sixty feet high sent sunlight straight down to a lens and a spectrograph, well above the turbulent "
        "air near the ground, and in 1908 its spectra showed that sunspots are magnetic. A tower of 150 feet followed in "
        "1912. Erich Mendelsohn's Einstein Tower at Potsdam, finished in the early 1920s, was built to test Einstein's "
        "prediction of a shift in the lines of sunlight, and the McMath-Pierce telescope at Kitt Peak in Arizona, "
        "opened in 1962, was for decades the largest solar telescope in the world.",
  strategy="A tower that feeds sunlight to spectrographs adds research and a place for a scientist in a city with an "
           "Observatory.",
  icon='A tall slender tower with a small dome on top and a shaft of yellow sunlight running down its centre. Grey '
       'steel, white and sun yellow.',
  splash=None)

# ------------------------------------------------------------------ Space Telescopes (Atomic)
B(key='HZ_SPACE_TELESCOPE_OPERATIONS_CENTRE', kind='REG', name='Space Telescope Operations Centre', tech=SPT,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 6, 3)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 6), ('CULTURE', 2)],
  summary='+6 research, +3 culture, 1 Scientist slot, education 6; needs power and a University',
  pedia="A telescope in orbit is run from the ground. Every observation is proposed by astronomers, judged by panels, "
        "scheduled weeks ahead to fit the spacecraft's orbit, the position of the Sun and the limits of its pointing, "
        "and sent up as commands; the data come down through relay satellites and are calibrated, archived and opened "
        "to anyone. The model for such centres was the Space Telescope Science Institute, founded in Baltimore in 1981 "
        "to run the science of the Hubble Space Telescope, which later took on the James Webb Space Telescope as well. "
        "Its archives made old observations the raw material of new research, and the pictures it released made the "
        "space telescopes famous far beyond astronomy.",
  strategy="The centre that schedules and publishes the work of telescopes in orbit adds research, culture and a "
           "scientist. It needs power and a University in the city.",
  icon='A dark control room with a curved wall of screens showing a spiral galaxy, a single operator at a desk. '
       'Dark blue, screen cyan and violet.',
  splash=None)

# ------------------------------------------------------------------ Multi-Messenger Astronomy (Information)
B(key='HZ_COSMIC_RAY_OBSERVATORY', kind='REG', name='Cosmic Ray Observatory', tech=MMA, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_PHYSICS_LAB']))],
  eff=[('CommerceChanges', commerce(0, 9)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 7)],
  summary='+9 research, 1 Scientist slot, education 6; needs a Physics Lab',
  pedia="Cosmic rays are atomic nuclei that strike the Earth from space, a few of them carrying more energy than any "
        "machine on Earth can give a particle. Victor Hess discovered them in 1912 by carrying electrometers up in a "
        "balloon, and in 1938 Pierre Auger found that one cosmic ray can set off a shower of millions of secondary "
        "particles spread over a wide area. A cosmic ray observatory catches these air showers with a grid of "
        "detectors on the ground and with telescopes that see the faint glow they leave in the air on dark nights. "
        "The largest, the Pierre Auger Observatory near Malargue in Argentina, completed in 2008, spreads 1,600 water "
        "tanks over 3,000 square kilometres of the pampa, an area the size of Luxembourg.",
  strategy="A field of particle detectors adds research and a place for a scientist to a city with a Physics Lab.",
  icon='A white plastic water tank with a small solar panel and antenna standing on dry grassland, a faint particle '
       'shower falling from the sky. White, straw yellow and pale blue.',
  splash=None)

# ------------------------------------------------------------------ Hypertelescopes (Transhuman) - space buildings
B(key='HZ_FORMATION_FLYING_MIRROR_ARRAY', kind='REG', name='Formation-Flying Mirror Array', tech=HYP,
  adv='ADVISOR_SCIENCE', cats=SPACE, sizes=(1, 1, 1, 1), space='R9 Transhuman ordinary: commerce 45 of 60, 1 of 2 slots',
  gates=[('PrereqOrBuildings', blist(['BUILDING_CISLUNAR_TELESCOPE', 'BUILDING_DEEP_SPACE_TELESCOPE']))],
  eff=[('CommerceChanges', commerce(0, 40, 5)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[], flav=[('SCIENCE', 7)],
  summary='space: +40 research, +5 culture, 1 Scientist slot; needs a Cislunar or Deep Space Telescope',
  pedia="A hypertelescope cannot be built on one hull: its mirrors are separate spacecraft a few metres across, flying "
        "in a wide, shallow bowl hundreds of kilometres wide while a focal craft gathers their light. A space city can "
        "keep such a flotilla as standing works: a hangar for the mirror craft, the laser metrology that holds each of "
        "them in place to a fraction of a wavelength, and the crews who replace failing units and steer the whole "
        "array from one target to the next. It makes the city the eye at the centre of an instrument wider than a "
        "small country.",
  strategy="A flotilla of mirrors flying in formation adds much research, some culture and a scientist to a space "
           "city with a telescope.",
  icon='Many small round silver mirrors floating in a wide bowl shape against black space, thin beams converging on '
       'a tiny craft. Silver, white and black.',
  splash=None)

B(key='HZ_STELLAR_IMAGER', kind='REG', name='Stellar Imager', tech=HYP, adv='ADVISOR_SCIENCE', cats=SPACE,
  sizes=(1, 1, 1, 1), space='R9 Transhuman ordinary: commerce 35 of 60, one percent modifier of 3',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_FORMATION_FLYING_MIRROR_ARRAY']))],
  eff=[('CommerceChanges', commerce(5, 30)), ('CommerceModifiers', commerce(0, 3))],
  props=[], flav=[('SCIENCE', 6), ('GOLD', 1)],
  summary='space: +30 research, +5 gold, +3 percent research; needs a Formation-Flying Mirror Array',
  pedia="Stellar Imager was a concept studied at NASA's Goddard Space Flight Center in the 2000s: some twenty to "
        "thirty mirrors flying in formation across a few hundred metres, combining their ultraviolet light to picture "
        "the surfaces of other stars, their spots and magnetic cycles, as clearly as early telescopes once showed the "
        "Sun. Its purpose was to learn how stars like the Sun drive their activity and how that activity shapes the "
        "worlds around them. A space city that keeps such an array compares the weather of many suns with the moods "
        "of its own.",
  strategy="Picturing the faces of other suns adds research, a little gold and a small research bonus to a space city "
           "that already flies a mirror array.",
  icon='A large orange star disc covered in dark spots and bright magnetic loops, seen through a ring of small '
       'mirrors. Orange, black and silver.',
  splash=None)

# ---------------------------------------------------------------- units (deep copies of the live Survey Party)
UNITS = [
    # review: cost 420 - the column-median rule gives 2320 at cost_col 60 (a skewed column: median = max); live recon
    # neighbours Adventurer 285, Survey Party 400 (its clone, same strength), Polar Party 450
    dict(t='UNIT_HZ_GEODESIC_MISSION', name='Geodesic Mission', src='UNIT_HZ_SURVEY_PARTY', tech=CEL, combat=12, cost=420,
         upg=['UNIT_HZ_ECLIPSE_EXPEDITION'],
         promos=['PROMOTION_GUERILLA1', 'PROMOTION_GUERILLA2', 'PROMOTION_SENTRY'],
         art_src='ART_DEF_UNIT_HZ_SURVEY_PARTY',
         pedia="Newton's Principia argued that the spinning Earth must bulge at the equator, while the Cassini family "
               "of the Paris Observatory measured an Earth drawn out toward the poles. To settle the question the "
               "French Academy of Sciences sent two expeditions to measure the length of a degree of latitude in "
               "places far apart. Pierre Bouguer, Louis Godin and Charles Marie de La Condamine sailed in 1735 for the "
               "Spanish province of Quito, where they and the Spanish naval officers Jorge Juan and Antonio de Ulloa "
               "spent years triangulating among the volcanoes of the Andes. Pierre Louis Maupertuis led a second party "
               "to the valley of the Torne in Lapland in 1736 and 1737. Their measurements proved Newton right: the "
               "Earth is flattened at the poles.",
         help="A Renaissance survey party that crosses any terrain at the same cost, is at home in the hills (Guerilla I "
              "and II) and keeps a good lookout (Sentry): use it to explore mountains and to reach distant native "
              "villages. It upgrades to the Eclipse Expedition.",
         brief='A small party of eighteenth-century surveyors in tricorne hats and long coats with a brass quadrant on a '
               'tripod and a mule, on a high Andean slope below a snow-capped volcano. Brown, brass and cold blue.'),
    dict(t='UNIT_HZ_ECLIPSE_EXPEDITION', name='Eclipse Expedition', src='UNIT_HZ_SURVEY_PARTY', tech=APH, combat=14, cost=560,
         upg=['UNIT_HZ_LONG_RANGE_PATROL'],
         promos=['PROMOTION_WOODSMAN1', 'PROMOTION_SENTRY', 'PROMOTION_SENTRY2'],
         art_src='ART_DEF_UNIT_HZ_SURVEY_PARTY',
         pedia="A total eclipse of the Sun lasts a few minutes and is seen only along a narrow track, so astronomers "
               "learned to travel to it with telescopes, cameras and spectroscopes. On 18 July 1860 Warren De la Rue "
               "in northern Spain and Angelo Secchi in eastern Spain photographed the red prominences round the "
               "darkened Sun and showed that they belong to the Sun, not to the Moon. On 18 August 1868 Jules Janssen, "
               "observing at Guntur in India, saw in the prominences a bright yellow line of an element then unknown, "
               "later named helium. On 29 May 1919 two British parties photographed the stars beside the eclipsed Sun "
               "from the island of Principe and from Sobral in Brazil, and Arthur Eddington announced that starlight "
               "bends as Einstein's theory of gravity predicted.",
         help="An Industrial expedition party that crosses any terrain at the same cost, sees far (Sentry I and II) and "
              "slips away from most fights: use it to explore and to reach remote native villages. It upgrades to the "
              "Long-Range Patrol.",
         brief='A Victorian expedition camp on a hillside: men in pith helmets and shirtsleeves beside a long telescope '
               'and a box camera on a wooden stand, the Sun overhead a black disc with a white corona. White, khaki and '
               'black.'),
]
# integration r11 (DECISIONS_R11 26): the Geodesic Mission is DROPPED - it and RL's Epigraphic Expedition were both
# copies of the Survey Party at new-grid column 75; RZ keeps its Eclipse Expedition. The entry above stays as a record.
DROPPED_UNITS = [u for u in UNITS if u['t'] == 'UNIT_HZ_GEODESIC_MISSION']
UNITS = [u for u in UNITS if u['t'] != 'UNIT_HZ_GEODESIC_MISSION']

# ---------------------------------------------------------------- re-home proposals (verdicts of tools\rehome_check.py)
# The round-11 techs are not in the plan yet (exit 3), so each row was judged against a LIVE technology at the same
# provisional cost column; rerun with the real techs once TECH_PLAN_R11.tsv has the RZ rows.
# review r11-rev-t4: judged on the FINAL plan with tools/rehome_check_r11.py --table (new-grid columns):
#   ACCEPTED Uraniborg 63 -> 57 (SAFE-EARLIER, d -6), James Webb 123 -> 115 (SAFE-EARLIER, d -8), Neutrino Observatory
#   127 -> 132 (SAFE-LATER, d +5), The Hypertelescope 174 -> 175 (SAFE-LATER, d +1);
#   REFUSED LIGO (RISKY: it would strand the live BUILDING_HZ_LEGACY_PHYSICS, which needs it, by 3 columns) and Kepler
#   (SAFE-EARLIER, but decision 10 lets it stay: Exoplanet Discovery is its true subject - the planet-hunting telescope).
REFUSED_REHOME = ['BUILDING_HZ_LIGO', 'BUILDING_KEPLER_SPACE_TELESCOPE']
REHOME = [
    ('BUILDING_HZ_URANIBORG', 'building', 'TECH_ASTRONOMY', NEO,
     "Tycho Brahe's Uraniborg (round 1, HR) is THE naked-eye observatory. FINAL PLAN: rehome_check_r11.py SAFE-EARLIER; "
     "new grid 63 -> 57 (d -6). Pack Type: staged line in HR. ACCEPTED."),
    ('BUILDING_JAMES_WEBB_SPACE_TELESCOPE', 'building', 'TECH_EXOPLANET_DISCOVERY', SPT,
     "The subject of Space Telescopes (core WW). FINAL PLAN: SAFE-EARLIER; new grid 123 -> 115 (d -8); it keeps its Jet "
     "Propulsion Laboratory requirement. Core Type: merge entry. ACCEPTED."),
    ('BUILDING_NEUTRINO_OBSERVATORY', 'building', 'TECH_IMAGINARY_PHYSICS', MMA,
     "The neutrino messenger (core). FINAL PLAN: SAFE-LATER (nothing stranded); new grid 127 -> 132 (d +5). Core Type: "
     "merge entry. ACCEPTED."),
    ('BUILDING_HZ_HYPERTELESCOPE', 'building', 'TECH_PLANET_SCOUTING', HYP,
     "The Hypertelescope (round 9, BQ, space WW) IS the subject of Hypertelescopes. FINAL PLAN: SAFE-LATER (nothing "
     "stranded); new grid 174 -> 175 (d +1). Pack Type: staged line in BQ; its iCost stays. ACCEPTED."),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Shi Shen', 'Chinese astronomer of the state of Wei, 4th century BC; one of the two oldest star catalogues of China'),
    ('UNIT_SCIENTIST', 'Gan De', 'Chinese astronomer of the state of Qi, 4th century BC; star lists and early records of Jupiter'),
    ('UNIT_SCIENTIST', 'Guo Shoujing', 'Chinese astronomer and engineer, 1231-1316; Gaocheng gnomon tower (1276), Shoushi calendar (1281)'),
    ('UNIT_GREAT_ENGINEER', "Mu'ayyad al-Din al-Urdi", 'Syrian astronomer and instrument maker, died about 1266; built the instruments of the Maragheh observatory'),
    ('UNIT_SCIENTIST', 'Ali Qushji', 'Timurid astronomer and mathematician, 1403-1474; worked at the Samarkand observatory of Ulugh Beg'),
    ('UNIT_SCIENTIST', 'Alexis Clairaut', 'French mathematician, 1713-1765; computed the return of Halley\'s comet (1758-1759)'),
    ('UNIT_SCIENTIST', 'Charles Marie de La Condamine', 'French scientist and explorer, 1701-1774; geodesic mission to Quito (1735-1744)'),
    ('UNIT_SCIENTIST', 'Edward Charles Pickering', 'American astronomer, 1846-1919; director of Harvard College Observatory, the Harvard plate collection'),
    ('UNIT_GREAT_ENGINEER', 'George Ellery Hale', 'American astronomer, 1868-1938; founded Yerkes, Mount Wilson and Palomar; solar tower telescopes'),
    ('UNIT_SCIENTIST', 'Lyman Spitzer', 'American astrophysicist, 1914-1997; proposed the space telescope (1946)'),
    ('UNIT_SCIENTIST', 'Eugene Parker', 'American astrophysicist, 1927-2022; theory of the solar wind (1958)'),
    ('UNIT_SCIENTIST', 'Raymond Davis Jr.', 'American chemist, 1914-2006; Homestake solar neutrino experiment, Nobel Prize 2002'),
]

HINTS = [
    "The Astronomical Society of London, the capstone of the Dome, needs two Astronomers' Terraces and two Mural "
    "Quadrants in your empire, and it strengthens every terrace and quadrant you own.",
    "Space cities with a Cislunar or Deep Space Telescope can fly a Formation-Flying Mirror Array once Hypertelescopes "
    "is known, and the array opens the way to the Stellar Imager.",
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


# ====================================================================================== EMIT: units (MB pattern)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(rel, kind):
    out = {}
    root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    for e in root.iter():
        if ln(e) == kind:
            t = [c for c in e if ln(c) == 'Type']
            if t and t[0].text and t[0].text.strip() not in out:
                out[t[0].text.strip()] = e
    return out


UNIT_SRC = os.path.join('Assets', 'Modules', 'Horizons', 'Horizons_UA_CIV4UnitInfos.xml')
ART_SRC = os.path.join('Assets', 'Modules', 'Horizons', 'Horizons_UA_CIV4ArtDefines_Unit.xml')


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def put(el, tag, value):
    old = child(el, tag)
    if old is None:
        raise KeyError('<%s> not in clone' % tag)
    if isinstance(value, etree._Element):
        el.replace(old, value)
    else:
        old.text = str(value)


def X(s):
    return etree.fromstring(s.strip())


def build_unit(r, live):
    u = strip_ns(copy.deepcopy(live[r['src']]))
    t = r['t']
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t)
    put(u, 'PrereqTech', r['tech'])
    put(u, 'iCost', unit_cost(r['tech'], r.get('cost')))
    put(u, 'iCombat', r['combat'])
    put(u, 'UnitUpgrades', X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % x for x in r['upg'])))
    put(u, 'FreePromotions', X('<FreePromotions>%s</FreePromotions>' % ''.join(
        '<FreePromotion><PromotionType>%s</PromotionType><bFreePromotion>1</bFreePromotion></FreePromotion>' % p
        for p in r['promos'])))
    arts = [e for e in u.iter() if ln(e) == 'EarlyArtDefineTag']
    if len(arts) != 1:
        raise KeyError('expected one EarlyArtDefineTag in %s' % r['src'])
    arts[0].text = 'ART_DEF_' + t
    return u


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
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    for r in UNITS:
        t = 'TXT_KEY_' + r['t']
        out += [(t, r['name']), (t + '_PEDIA', r['pedia']), (t + '_HELP', r['help'])]
    return out


def main():
    want = set(DRAFT_RZ) | set(PLAN_RZ)
    missing = sorted(want - set(TECHS)) + sorted(set(TECHS) - want)
    if missing:
        sys.exit('techs not matching the draft / plan: %s' % missing)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RZ (round 11 "Grandeur", thread "the Dome"): astronomy and cosmology - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder; generated by staging/RZ/_work/gen_rz.py -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
               sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RZ, 'Modules', 'Horizons', 'Horizons_RZ_CIV4BuildingInfos.xml'), '\n'.join(xml))

    live_u = load_live(UNIT_SRC, 'UnitInfo')
    live_a = load_live(ART_SRC, 'UnitArtInfo')
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RZ (round 11, thread "the Dome"): two recon units, clones of the live Survey Party '
           'with a short list of edits; generated by staging/RZ/_work/gen_rz.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r in UNITS:
        out.append('\t\t<!-- %s: clone of %s -->' % (r['name'], r['src']))
        ser(build_unit(r, live_u), 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RZ, 'Modules', 'Horizons', 'Horizons_RZ_CIV4UnitInfos.xml'), '\n'.join(out))

    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch RZ: unit art defines. Model, animation and shadow are the live Survey Party\'s; '
           'only Type and Button are new -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for r in UNITS:
        a = strip_ns(copy.deepcopy(live_a[r['art_src']]))
        put(a, 'Type', 'ART_DEF_' + r['t'])
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % r['t'][len('UNIT_'):].lower())
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (r['name'], r['art_src'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RZ, 'Modules', 'Horizons', 'Horizons_RZ_CIV4ArtDefines_Unit.xml'), '\n'.join(out))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RZ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RZ_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in ORDER:
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RZ, 'techs_RZ.tsv'), '\n'.join(rows) + '\n')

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
    for r in UNITS:
        art.append('\t'.join((r['t'][len('UNIT_'):].lower(), 'icon', r['name'], esc(r['brief'] + ' Unit button, readable at 64 pixels; no text.'))))
    write(os.path.join(RZ, 'art_RZ.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RZ, 'rehome_RZ.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RZ, 'gp_names_RZ.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RZ, 'hints_RZ.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNITS), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-36s %-34s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))
    for r in UNITS:
        print('  UNIT %-34s %-34s %6d' % (r['t'], r['tech'], unit_cost(r['tech'], r.get('cost'))))
    if USE_TRADITION and not TRADITION_ON:
        print('TRADITION PENDING: %s is not staged yet (batch NA) - the capstone block is left out; re-run after NA' % TRADITION)
    for t in ORDER:
        if t in PROVISIONAL:
            print('PROVISIONAL: %s (cost_col %d = median of the live %s technologies)' % (t, cost_col(t), tech_era(t)))


if __name__ == '__main__':
    main()
