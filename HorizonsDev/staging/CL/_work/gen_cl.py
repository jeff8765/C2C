# -*- coding: ascii -*-
"""Generator for Horizons batch CL (round 8 "Crescendo"): the thread "the Lens" - optics and the sciences of seeing.

    python gen_cl.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CL_CIV4BuildingInfos.xml     9 ordinary buildings, 4 World Wonders, 1 National Wonder
  XML\\GameText\\Modules\\Horizons\\Horizons_CL_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CL.tsv, art_CL.tsv, rehome_CL.tsv, gp_names_CL.tsv, hints_CL.json
Edit here and re-run; never hand-edit the generated files. notes_CL.md is written by hand.
Pattern: round 7 batch TK (gen_tk.py).
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CL))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND3_GUIDE)
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

USE_TRADITION = True          # the capstone's free promotion (batch NT writes PROMOTION_HZ_TRADITION_LENS)


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CL' and d.get('round') == '8':
            rows[d['type']] = d
    return rows


PLAN_CL = plan_rows()


def all_plan_names():
    out = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('	')
    for ln in lines[1:]:
        d = dict(zip(head, ln.split('	')))
        if d.get('type'):
            out[d['type']] = d.get('name', '')
    return out


PLAN_NAMES = all_plan_names()


def tech_name(t):
    return PLAN_NAMES.get(t) or R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    """display names of the technologies that require t, read from the plan (so a moved arrow needs only a re-run)"""
    return [tech_name(x.split(':')[0]) for x in PLAN_CL[t]['required_by'].split()]


def strategy_text(t):
    names = leads_to(t)
    if not names:
        return TECHS[t][6] + '.'
    lst = names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]
    return TECHS[t][6] + '; it leads to ' + lst + '.'


def live_cost_cols():
    out = {}
    lines = io.open(COLS, encoding='utf-8').read().splitlines()
    for ln in lines[1:]:
        p = ln.split('\t')
        if len(p) > 1 and p[1].strip():
            out[p[0]] = int(float(p[1]))
    return out


LIVE_COLS = live_cost_cols()


def cost_col(tech):
    if tech in PLAN_CL:
        return int(PLAN_CL[tech]['cost_col'])
    return LIVE_COLS[tech]


def cost(e):
    """The mod's cost table at the most advanced cost column of PrereqTech + TechTypes, x1 / x2 / x6."""
    cols = [cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])]
    return COST_BASE[max(cols)] * MULT[e['kind']]


# ------------------------------------------------------------------ XML value helpers (TK pattern)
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


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def techs(items):
    return ('raw', [('PrereqTech', t) for t in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bonus_happy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', h)]) for b, h in pairs])


def tech_commerce(pairs):                     # flat commerce in hundredths once the team knows the technology
    return ('raw', [('TechCommerceChange', [('TechType', t), ('CommercePercents', ('list', 'iCommercePercent', trim(c)))])
                    for t, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_specialists(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)]) for s, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


CAT, ACH, SPE, ELM, PHL, ADO, EXO = ('TECH_HZ_CATOPTRICS', 'TECH_HZ_ACHROMATIC_LENSES', 'TECH_HZ_SPECTROSCOPY',
                                     'TECH_HZ_ELECTRON_MICROSCOPY', 'TECH_HZ_PHOTOLITHOGRAPHY',
                                     'TECH_HZ_ADAPTIVE_OPTICS', 'TECH_HZ_EXO_EARTH_IMAGING')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[CAT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_CULTURE:3;FLAVOR_GOLD:2', 'bGoodyTech:1',
    'Seneca, Naturales Quaestiones I.6.5, trans. John Clarke, Physical Science in the Time of Nero (1910), pp. 29-30 '
    '(archive.org physicalsciencei00seneiala)',
    "Catoptrics, from the Greek word for a mirror, is the science of reflected light, and it was one of the first parts "
    "of nature that Greek mathematicians turned into geometry. Euclid's Optics, written in Alexandria around 300 BC, "
    "treated sight as straight rays and explained perspective by angles. Diocles, in his book On Burning Mirrors of "
    "around 200 BC, was probably the first to prove that a parabolic mirror gathers the rays of the Sun to a single "
    "point, and Hero of Alexandria held that light reflected from a mirror always takes the shortest path. In the 160s "
    "AD Claudius Ptolemy, whose astronomy kept the Earth at the centre of the heavens, studied how light bends as it "
    "passes from air into water and left the oldest surviving table of refraction. Glassmakers, meanwhile, learned to "
    "back blown glass with metal, and Pliny the Elder wrote of glass mirrors from the workshops of Sidon. "
    "These books passed into Arabic and became the ground on which Ibn al-Haytham built his Book of Optics and the "
    "medieval science of Optics.",
    '"Letters, however small and dim, are comparatively large and distinct when seen through a glass globe filled with '
    'water." - Seneca',
    "Catoptrics brings the Mirror Maker's Workshop, which earns gold and culture wherever bronze, silver or glass is "
    "worked",
    'A round bronze hand mirror seen at an angle, its polished face catching a single bright ray of sunlight and '
    'throwing it back as a beam. Warm bronze gold, white light, deep blue ground.')
TECHS[ACH] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GOLD:2;FLAVOR_MILITARY:2', '',
    'Isaac Newton, Opticks, Book I, Part I, Prop. VIII (4th edition 1730; first edition 1704), Project Gutenberg '
    'ebook 33504',
    "A single glass lens bends blue light more strongly than red, so every image it forms is fringed with colour. Isaac "
    "Newton thought the fault could not be cured and built a telescope with a mirror instead. Around 1730 the English "
    "lawyer Chester Moore Hall found that a convex lens of crown glass paired with a concave lens of flint glass, the "
    "heavy lead glass of the English glasshouses, cancelled most of the colour while still bringing the light to a "
    "focus. The London optician John Dollond worked out the combination by experiment, won the Copley Medal of the "
    "Royal Society and patented the doublet in 1758. Large blanks of flawless flint glass "
    "stayed rare until the Swiss craftsman Pierre-Louis Guinand learned to make them; he taught the young Joseph von "
    "Fraunhofer, whose lenses made Bavaria the centre of the optical trade. Achromatic telescopes served astronomers, "
    "navigators and surveyors, achromatic microscopes showed the cells of plants and animals in new detail, and field "
    "glasses and gun sights became tools of Military Science.",
    '"Seeing therefore the Improvement of Telescopes of given lengths by Refractions is desperate; I contrived '
    'heretofore a Perspective by Reflexion..." - Isaac Newton',
    "Achromatic Lenses brings the Optical Instrument Maker, the Camera Works once Photography is known, and the Great "
    "Dorpat Refractor",
    'A cross-section of a lens doublet: a convex lens of pale crown glass cemented to a concave lens of greenish flint '
    'glass, a white beam entering on the left and leaving as one clean point without a rainbow fringe. Glass green, '
    'white and brass.')
TECHS[SPE] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:8;FLAVOR_PRODUCTION:2', '',
    'Auguste Comte, The Positive Philosophy, freely translated and condensed by Harriet Martineau (1853), vol. I, '
    'book II, chapter I (3rd edition 1893, archive.org positivephilosop01comtuoft)',
    "A spectroscope spreads light into its colours so that each can be measured. In 1814 Joseph von Fraunhofer, "
    "testing glass for lenses in Bavaria, found 574 dark lines across the spectrum of the Sun. In Heidelberg in 1859 "
    "and 1860 the physicist Gustav Kirchhoff and the chemist Robert Bunsen explained them. Heating salts in the clean "
    "flame of Bunsen's burner, which burned the coal gas of the city's lamps, they showed that every element glows "
    "with its own bright lines and absorbs the same colours from light passing through it, so that the dark lines of "
    "the Sun revealed the elements of its atmosphere. With the new instrument they found two unknown metals, caesium "
    "and rubidium, and more elements followed, which took their places in the table of Periodic Law. In 1868 a yellow "
    "line at the edge of the Sun led Norman Lockyer to name an element not then known on Earth, helium. Explaining "
    "the pattern of the lines needed the atom of Quantum Physics, and the shifted lines of galaxies, measured by Vesto "
    "Slipher from 1912 and then by Edwin Hubble, gave Cosmology its expanding universe.",
    '"We see how we may determine their forms, their distances, their bulk, and their motions, but we can never know '
    'anything of their chemical or mineralogical structure." - Auguste Comte',
    "Spectroscopy brings the Spectral Analysis Laboratory and the Henry Draper Catalogue",
    'A glass prism splitting a narrow white beam into a rainbow band crossed by thin black vertical lines. Rainbow '
    'colours and black lines on a dark slate ground.')
TECHS[ELM] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_GROWTH:3', '',
    'Richard P. Feynman, "There\'s Plenty of Room at the Bottom", talk at the American Physical Society meeting, '
    'Caltech, 29 December 1959; printed in Engineering and Science, February 1960 (transcript at zyvex.com)',
    "No microscope can show detail much finer than half the wavelength of the light it uses, which kept even the best "
    "glass lenses above about a fifth of a micrometre. Electrons travel as waves far shorter than light, and in 1926 "
    "Hans Busch showed that a magnetic coil focuses a beam of them as a glass lens focuses light. In Berlin in 1931 Max "
    "Knoll and his student Ernst Ruska built the first electron microscope from two such coils, and in 1933 they built "
    "one that saw finer detail than any light microscope. Siemens sold the first commercial models from 1938, in 1939 "
    "the virus of tobacco mosaic disease was seen for the first time, and in the 1950s George Palade found the "
    "ribosome. Metallurgists and the makers of new composite materials read the grains and fibres of their work in it. "
    "In 1981 Gerd Binnig and Heinrich Rohrer at IBM's laboratory in Zurich built the scanning tunnelling microscope, "
    "which feels single atoms with a sharp tip, and in 1989 researchers in California arranged 35 xenon atoms into "
    "letters. Seeing and moving atoms opened the way to Nanotechnology.",
    '"It is very easy to answer many of these fundamental biological questions; you just look at the thing!" '
    '- Richard Feynman',
    "Electron Microscopy brings the Electron Microscope Suite and the Institute of Theoretical and Applied Optics, the "
    "capstone of the Lens",
    'The tall column of an early electron microscope, a vertical stack of round black magnetic lenses on a desk, with a '
    'thin electron beam glowing pale blue down its axis. Black, steel and electric blue.')
TECHS[PHL] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_SCIENCE:4;FLAVOR_GOLD:3', '',
    'Gordon E. Moore, "Cramming More Components onto Integrated Circuits", Electronics 38 (8), 19 April 1965, '
    'pp. 114-117 (reprinted Proceedings of the IEEE 86 (1), 1998)',
    "Photolithography prints a pattern with light. A thin film of light-sensitive resist is spread on a polished "
    "surface, light passes through a mask carrying the pattern, and the exposed or the shaded parts are washed away so "
    "that the surface beneath can be etched or coated. Its oldest ancestor is the bitumen that Nicephore Niepce "
    "hardened in sunlight in the 1820s. In the 1950s Jay Lathrop and James Nall, who needed transistors small enough "
    "for a fuze inside a mortar shell, coated germanium with a photographic resist at a United States Army laboratory "
    "and exposed it through a pattern; the Army rewarded them in 1958. Together with the planar process that Jean Hoerni "
    "patented at Fairchild Semiconductor in 1959, it let whole circuits be printed at once on silicon, and the Intel "
    "4004 of 1971 carried 2,300 transistors. Each generation printed finer lines with shorter light, from the lines of "
    "mercury lamps to ultraviolet lasers, and since 2019 extreme ultraviolet light of 13.5 nanometres, made from "
    "droplets of molten tin, has written the finest features of Nanoelectronics.",
    '"Such a density of components can be achieved by present optical techniques and does not require the more exotic '
    'techniques..." - Gordon Moore',
    "Photolithography brings the Photomask Shop, which makes your chip-making cities more productive",
    'A round silicon wafer seen from above, its surface covered with a shimmering grid of square chips, a cone of '
    'violet light falling on it through a small square mask. Silver, violet and iridescent green.')
TECHS[ADO] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_MILITARY:2;FLAVOR_GROWTH:1', '',
    'Jane Taylor, "The Star", in Ann and Jane Taylor, Rhymes for the Nursery (London, 1806) (Wikisource)',
    "The air above a telescope is never still. Cells of warmer and cooler air bend starlight this way and that many "
    "times a second, which makes the stars twinkle and blurs the image of even the largest mirror; for centuries "
    "astronomers could only climb mountains to escape it. In 1953 the American astronomer Horace Babcock proposed to "
    "measure the distortion as it happened and cancel it with an optical element whose shape could change as fast as "
    "the air moved. The electronics of his day could not keep pace, and some of the first systems were built by the "
    "United States military during the Cold War, to track Soviet satellites. Faster computers made the technique practical "
    "in the 1990s: a sensor reads the light of a bright star, or of an artificial star made by a laser shining on the "
    "layer of sodium atoms high in the atmosphere, and a deformable mirror corrects the image many times a second. In "
    "2008 adaptive optics on the Keck and Gemini telescopes took some of the first pictures of planets of another "
    "star, and in medicine it shows single cells in the living eye. It is the road to Exo-Earth Imaging.",
    '"Twinkle, twinkle, little star, How I wonder what you are!" - Jane Taylor',
    "Adaptive Optics brings the Laser Guide Star Station and the Very Large Telescope",
    'A round telescope mirror seen from behind, a honeycomb of small pistons pushing its thin face into a gentle '
    'ripple, a thin orange laser beam rising past it into a starry sky. Steel grey, laser orange, night blue.')
TECHS[EXO] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:8;FLAVOR_CULTURE:3', '',
    'Epicurus, Letter to Herodotus, in Diogenes Laertius, Lives of Eminent Philosophers X.45, trans. R. D. Hicks '
    '(Loeb, 1925) (Wikisource)',
    "Seen from a star thirty light-years away, the Earth would be a faint dot beside the glare of the Sun, about ten "
    "billion times dimmer and a tenth of a second of arc from it. To photograph such a planet a telescope must block "
    "its star almost perfectly. A coronagraph does it inside the telescope, a descendant of the instrument Bernard Lyot "
    "perfected in the 1930s to watch the corona of the Sun without waiting for an eclipse; a starshade does it from "
    "outside, a screen with petal-shaped edges flying tens of thousands of kilometres in front of the telescope. The "
    "decadal survey of American astronomy for the 2020s recommended a large space telescope for the task, now called "
    "the Habitable Worlds Observatory and aimed at a launch in the 2040s. A study led from Zurich since 2017, the Large "
    "Interferometer For Exoplanets, would fly four infrared telescopes and a combiner in formation to cancel the "
    "starlight. The prize is the spectrum of a living world, with oxygen and methane together in its air. A list of "
    "such worlds would tell a civilization where to send its first ships, the work of Planet Scouting.",
    '"Moreover, there is an infinite number of worlds, some like this world, others unlike it." - Epicurus',
    "Exo-Earth Imaging brings the Nulling Interferometer Array and the Biosignature Laboratory for space cities and the "
    "Habitable Worlds Observatory on Earth, and the Voyage's Institute of Stellar Cartography is founded on it",
    'A small blue-and-white planet glowing beside a black disc that hides a blazing star, with faint petal-shaped '
    'edges around the disc. Pale blue, white and black.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    SPEC.append(k)


# ------------------------------------------------------------------ Catoptrics (Classical, cost column 40)
B(key='HZ_MIRROR_MAKERS_WORKSHOP', kind='REG', name="Mirror Maker's Workshop", tech=CAT, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(['BONUS_BRONZE_WARES', 'BONUS_SILVER_WARES', 'BONUS_GLASSWARE'])),
         ('PrereqOrBuildings', blist(['BUILDING_TRADING_POST', 'BUILDING_SHOPPING_DISTRICT']))],
  obsolete='TECH_RAPID_PROTOTYPING',
  eff=[('CommerceChanges', commerce(1, 0, 1)),
       ('BonusHappinessChanges', bonus_happy([('BONUS_SILVER_WARES', 1)]))],
  props=[], flav=[('CULTURE', 3), ('GOLD', 3)],
  summary='+1 gold, +1 culture, +1 happy with Silver Wares; needs Bronze Wares, Silver Wares or Glassware and a '
          'Trading Post or Shopping District; obsolete with Rapid Prototyping',
  pedia="For most of history a mirror was a disc of polished metal. Bronze mirrors were cast in China from about 2000 "
        "BC, among the earliest those of the Qijia culture, and later Chinese mirrors carried cast patterns and "
        "inscriptions on their backs. Egyptians, Greeks and Romans polished bronze, copper and silver, and speculum, a "
        "bright alloy of copper and tin, was still used for telescope mirrors in the nineteenth century. Pliny the "
        "Elder wrote that the glassmakers of Sidon made mirrors of glass backed with lead or gold leaf, though the "
        "oldest glass mirrors yet found are of the third century AD: small discs cut from a blown glass bubble, "
        "concave or convex, so that they showed a face smaller or larger than life. A mirror was a luxury, a "
        "diplomatic gift and often a treasure laid in a grave.",
  strategy="Polished mirrors are a luxury that earns gold and culture, and silver wares make them a pleasure to own. "
           "The workshop needs bronze, silver or glass and a market, and mass manufacture closes it in the end.",
  icon='A round polished bronze hand mirror with a carved handle, a bright reflection on its face. Bronze gold and '
       'warm brown.',
  splash=None)

# ------------------------------------------------------------------ Achromatic Lenses (Renaissance, cost column 51)
B(key='HZ_OPTICAL_INSTRUMENT_MAKER', kind='REG', name='Optical Instrument Maker', tech=ACH, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_GLASSWARE'), ('PrereqBonuses', bonuses(['BONUS_BRASS_WARES']))],
  eff=[('CommerceChanges', commerce(1, 2)), ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)])),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 2)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('GOLD', 2), ('MILITARY', 1)],
  summary='+1 gold, +2 research, 1 Engineer slot, +2 experience for ships, +3 education; needs Glassware and Brass Wares',
  pedia="Once achromatic lenses could be made, building telescopes and microscopes became a precision trade of its "
        "own. Peter Dollond set up as a maker of optical instruments in London in 1750, and his father John joined "
        "him two years later; John became optician to King George III in 1761. John's son-in-law Jesse Ramsden, who "
        "married Sarah Dollond in 1765 and received a share in the achromatic patent as her dowry, built dividing "
        "engines that cut the scales of sextants and theodolites with new accuracy. Such workshops ground and polished "
        "the glass, turned brass tubes and mounts, and tested every lens against the sky. Navies, observatories and "
        "surveyors were their customers. In Bavaria the optical institute at Benediktbeuern, where Fraunhofer worked, "
        "drew the centre of the trade away from London in the early nineteenth century.",
  strategy="Lens grinders and brass turners add research, gold and an engineer, and their spyglasses give ships built "
           "here a head start. Two of them are needed for the Institute of Theoretical and Applied Optics.",
  icon='A brass telescope on a small wooden tripod beside a polished lens held in a pair of tongs. Brass, glass blue '
       'and dark wood.',
  splash=None)

B(key='HZ_CAMERA_WORKS', kind='REG', name='Camera Works', tech=ACH, and_techs=['TECH_PHOTOGRAPHY'],
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('TechTypes', techs(['TECH_PHOTOGRAPHY'])), ('Bonus', 'BONUS_GLASSWARE'),
         ('PrereqBonuses', bonuses(['BONUS_BRASS_WARES'])),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_OPTICAL_INSTRUMENT_MAKER']))],
  eff=[('CommerceChanges', commerce(3, 0, 2)), ('YieldChanges', yields(0, 1))],
  props=[], flav=[('GOLD', 4), ('CULTURE', 2), ('PRODUCTION', 1)],
  summary="+3 gold, +2 culture, +1 production; needs Photography, an Optical Instrument Maker, Glassware and Brass Wares",
  pedia="The first cameras were wooden boxes with a lens at one end, and the lens decided what a photograph could be. "
        "In Paris the optician Vincent Chevalier made the sliding wooden camera box that Nicephore Niepce used, and "
        "Daguerre's camera of 1839 had a slow lens that needed long exposures. In 1840 the mathematician Joseph "
        "Petzval in Vienna calculated a new portrait lens, the first photographic objective designed by computation, "
        "and the Voigtlander workshop built it. It gathered about twenty-two times as much light as Daguerre's lens and "
        "made portraits possible in less than a minute. Camera works joined the grinding of achromatic glass to "
        "cabinet making and brass work, and later to shutters, film holders and folding bellows, until the camera "
        "became something an ordinary family could own.",
  strategy="Making cameras and their lenses earns gold and spreads pictures that add culture. It needs Photography "
           "and an Optical Instrument Maker in the city.",
  icon='A wooden field camera with folding red leather bellows and a big brass lens on its front. Varnished wood, '
       'red leather and brass.',
  splash=None)

B(key='HZ_DORPAT_REFRACTOR', kind='WW', name='Great Dorpat Refractor', tech=ACH, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_OPTICAL_INSTRUMENT_MAKER']))],
  eff=[('CommerceChanges', commerce(0, 5, 3))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_OBSERVATORY', (0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 8), ('TOURISM', 3)], flav=[('SCIENCE', 6), ('CULTURE', 3)], nuke=True,
  summary='+5 research, +3 culture (doubles), every Observatory +1 research, Great Scientist points, education 8, '
          'tourism 3; needs pop 6 and an Optical Instrument Maker',
  pedia="In 1824 the observatory of the University of Dorpat, now Tartu in Estonia, received a refracting telescope "
        "from the optical institute of Joseph von Fraunhofer in Bavaria. Its achromatic objective, about 24 "
        "centimetres across, made it the largest refracting telescope in the world, and Fraunhofer set the tube on a "
        "new kind of stand, the German equatorial mount, which became the standard for great refractors. It has been "
        "called the first modern achromatic refracting telescope. The observatory's director, Friedrich Georg Wilhelm "
        "von Struve, used it from 1824 to 1837 to measure 2,714 double stars, and he was the first to measure the "
        "parallax of the star Vega, a step toward knowing the distances of the stars. The telescope is still shown in "
        "the old observatory on Toome Hill, the first point of the Struve Geodetic Arc.",
  strategy="The first of the great refractors brings research, lasting culture and Great Scientists, and every "
           "Observatory you own sees a little more. It needs an Optical Instrument Maker.",
  icon='A long pale wooden telescope tube on a German equatorial mount, pointing up through an open dome slit. Pale '
       'wood, brass and night blue.',
  splash='Inside the round dome of the old Dorpat observatory in 1825: a long varnished telescope tube on its iron '
         'equatorial mount points through the opened slit at a starry sky, while an astronomer in a dark frock coat '
         'leans to the eyepiece and an assistant at a desk writes by a shaded lamp. Warm candle gold, pale wood, brass '
         'and deep night blue.')

# ------------------------------------------------------------------ Spectroscopy (Industrial, cost column 65)
B(key='HZ_SPECTRAL_ANALYSIS_LABORATORY', kind='REG', name='Spectral Analysis Laboratory', tech=SPE, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_GLASSWARE'), ('PrereqOrBuildings', blist(['BUILDING_UNIVERSITY', 'BUILDING_OBSERVATORY']))],
  eff=[('CommerceChanges', commerce(-5, 4)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)])),
       ('TechCommerceChanges', tech_commerce([('TECH_QUANTUM_PHYSICS', (0, 400)), ('TECH_COSMOLOGY', (0, 400))]))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 6)],
  summary='-5 gold, +4 research, 1 Scientist slot, +4 research more with Quantum Physics and again with Cosmology, '
          'education 6; needs Glassware and a University or Observatory',
  pedia="The spectral analysis of Kirchhoff and Bunsen spread fast, and within a few years laboratories across "
        "Europe wanted a spectroscope: a slit, a prism, a small telescope and a gas flame. A pinch of a sample in the "
        "flame showed which elements it held, in amounts too small for any balance, and new elements kept appearing in "
        "the eyepiece: thallium in 1861, found by William Crookes and Claude-Auguste Lamy, indium in 1863, and gallium "
        "in 1875, whose two violet lines confirmed a prediction of Mendeleev. Astronomers fitted the same instrument to "
        "their telescopes, and Anders Angstrom published a great map of the solar spectrum in 1868. A spectral "
        "laboratory was a dark room of brass, glass prisms and flames, its walls hung with charts of lines.",
  strategy="A dark room of prisms and flames costs gold to run but adds research and a scientist, and it grows more "
           "useful with Quantum Physics and Cosmology. Two are needed for the Institute of Theoretical and Applied Optics.",
  icon='A brass spectroscope on a stand with a gas flame burning at its slit and a small rainbow band beside it. '
       'Brass, blue flame and rainbow colours.',
  splash=None)

B(key='HZ_HENRY_DRAPER_CATALOGUE', kind='WW', name='Henry Draper Catalogue', tech=SPE, and_techs=['TECH_PHOTOGRAPHY'],
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 3),
  gates=[('TechTypes', techs(['TECH_PHOTOGRAPHY'])), ('iPrereqPopulation', 8),
         ('PrereqOrBuildings', blist(['BUILDING_OBSERVATORY', 'BUILDING_HZ_SPECTRAL_ANALYSIS_LABORATORY']))],
  eff=[('CommerceChanges', commerce(0, 6, 2))] + culture_doubling(1) +
      [('FreeSpecialistCounts', free_specialists([('SPECIALIST_SCIENTIST', 2)]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 2)], flav=[('SCIENCE', 7), ('CULTURE', 2)], nuke=True,
  summary='+6 research, +2 culture (doubles), 2 free Scientists, Great Scientist points, education 10, tourism 2; '
          'needs Photography, pop 8 and an Observatory or a Spectral Analysis Laboratory',
  pedia="Henry Draper, a New York physician and amateur astronomer, took the first photograph of a star's spectrum "
        "that showed distinct lines when he photographed Vega in 1872. After his death in 1882 his widow, Mary Anna "
        "Palmer Draper, agreed in 1886 to fund the Henry Draper Memorial at Harvard College Observatory, where Edward "
        "Pickering photographed the spectra of whole fields of stars at once through a prism set in front of the "
        "telescope. A team of women computers studied the glass plates: Williamina Fleming, Antonia Maury and above "
        "all Annie Jump Cannon, who ordered the stars in the classes O, B, A, F, G, K and M. From 1912 to 1915 Cannon "
        "and her colleagues classified about 5,000 spectra a month. The catalogue, published in nine volumes between "
        "1918 and 1924, gave the spectral classes of 225,300 stars, and astronomers still name stars by their HD "
        "numbers.",
  strategy="A catalogue of the whole sky brings research, lasting culture and two scientists who work for free, and "
           "it trains Great Scientists. It needs Photography and an Observatory or a Spectral Analysis Laboratory.",
  icon='An open ledger of handwritten star classes beside a glass photographic plate covered in tiny streaks of '
       'spectra. Cream paper, ink black and glass grey.',
  splash='A long room at Harvard College Observatory around 1910: women in high-collared blouses sit at wooden '
         'desks by tall windows, holding glass photographic plates up to the light and studying them through '
         'magnifiers, while one writes star classes into a great ledger and shelves of plate boxes rise to the '
         'ceiling. Sepia browns, cream, soft window light.')

# ------------------------------------------------------------------ Electron Microscopy (Atomic, cost column 85)
B(key='HZ_ELECTRON_MICROSCOPE_SUITE', kind='REG', name='Electron Microscope Suite', tech=ELM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 3),
  gates=[('bPrereqPower', 1),
         ('PrereqOrBuildings', blist(['BUILDING_LABORATORY', 'BUILDING_HOSPITAL', 'BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(-8, 4)), ('iHealth', 1),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)])),
       ('TechCommerceChanges', tech_commerce([('TECH_NANOTECHNOLOGY', (0, 400))]))],
  props=[('DISEASE', -10), ('EDUCATION', 5)], flav=[('SCIENCE', 5), ('GROWTH', 3)],
  summary='-8 gold, +4 research (+4 more with Nanotechnology), +1 health, 1 Doctor slot, disease -10, education 5; '
          'needs power and a Laboratory, Hospital or University',
  pedia="In the second half of the twentieth century the electron microscope became standard equipment for "
        "universities, hospitals and industry. A suite held the tall microscope column in a quiet room, a dark room "
        "for the photographic plates, and preparation rooms where specimens were fixed, embedded, cut with diamond "
        "knives into slices far thinner than a wave of light and stained with heavy metals. Pathologists used it to "
        "identify viruses; materials scientists studied the grains of metals and the flaws in crystals. The scanning "
        "electron microscope, sold from 1965, showed insects, pollen and broken surfaces in vivid relief. In the 2010s "
        "cryo-electron microscopy, which freezes molecules in glassy ice, began to show the structure of proteins "
        "close to the scale of atoms, and it earned Jacques Dubochet, Joachim Frank and Richard Henderson the Nobel "
        "Prize in Chemistry in 2017.",
  strategy="Seeing viruses and the fine structure of cells makes the city healthier and adds research and a doctor; it "
           "costs gold to run and grows more useful with Nanotechnology.",
  icon='A tall grey electron microscope column with a small round viewing window and a green glowing screen at its '
       'base. Grey, black and phosphor green.',
  splash=None)

B(key='HZ_CAPSTONE_LENS', kind='NW', name='Institute of Theoretical and Applied Optics', tech=ELM, adv='ADVISOR_SCIENCE', capstone='LENS',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_OPTICAL_INSTRUMENT_MAKER', 2),
                                           ('BUILDING_HZ_SPECTRAL_ANALYSIS_LABORATORY', 2)]))],
  eff=[('CommerceChanges', commerce(0, 4, 3)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 2)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_OPTICAL_INSTRUMENT_MAKER', (1, 1)),
                                               ('BUILDING_HZ_SPECTRAL_ANALYSIS_LABORATORY', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 10)], flav=[('SCIENCE', 6), ('PRODUCTION', 2)], nuke=False,
  summary="capstone: every Optical Instrument Maker +1 gold +1 research, every Spectral Analysis Laboratory +2 research; "
          "+4 research, +3 culture, 2 Engineer slots, Great Scientist points, education 10, Tradition of the Lens for "
          "units trained here; needs 2 Optical Instrument Makers and 2 Spectral Analysis Laboratories",
  pedia="In 1916, in the middle of the First World War, the industrialist Armand de Gramont and the astronomer Henri "
        "Chretien, colleagues in the French aviation's technical section, where Chretien calculated optical "
        "instruments, planned an institute "
        "devoted to teaching optics, and the physicist Charles Fabry, who had shown the existence of the ozone layer, "
        "joined the project. The board of the new institute, the Institut d'optique theorique et appliquee, first met "
        "in November 1917, "
        "and in 1920 its school, the Ecole superieure d'optique, opened to train engineers for the French optical "
        "industry. It is held to be the oldest institution of higher education and research in optics in the world. "
        "Chretien, one of its founders and teachers, later gave his name to the Ritchey-Chretien telescope, the design "
        "of nearly all large research telescopes, and the institute's laboratories have made mirrors for the solar "
        "space missions STEREO and Solar Orbiter.",
  strategy="The school that crowns the Lens: every Optical Instrument Maker and Spectral Analysis Laboratory in your "
           "realm works better, units trained here carry the Tradition of the Lens, and the Voyage's first station "
           "cannot be founded without it. A National Wonder that never grows obsolete.",
  icon='A heraldic emblem of a polished lens set in a laurel wreath, a thin beam of light passing through it. Gold, '
       'royal blue and white.',
  splash='A bright Paris lecture hall around 1925: students in suits at wooden benches take notes while a professor '
         'in a grey coat stands beside a long optical bench of lenses, prisms and a lamp, a beam of light drawn '
         'across the blackboard behind him; glass cases of telescopes and microscopes line the walls. Cream, oak '
         'brown and cool blue.')

# ------------------------------------------------------------------ Photolithography (Atomic, cost column 85)
B(key='HZ_PHOTOMASK_SHOP', kind='REG', name='Photomask Shop', tech=PHL, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 3),
  gates=[('bPrereqPower', 1),
         ('PrereqOrBuildings', blist(['BUILDING_FACTORY_MICROCHIPS', 'BUILDING_ELECTRONICS_MANUFACTURING_DISTRICT']))],
  eff=[('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(3, 2))],
  props=[], flav=[('PRODUCTION', 5), ('GOLD', 3), ('SCIENCE', 2)],
  summary='+5 percent production, +3 gold, +2 research; needs power and a Factory (Microchips) or an Electronics '
          'Manufacturing District',
  pedia="Every layer of a chip begins as a mask. In the 1960s and early 1970s the design of each layer was cut by hand "
        "into a red film called rubylith on an illuminated drafting table, the unwanted parts were peeled away, and the "
        "artwork, in the end as large as the wall of a room, was photographically reduced: first to a reticle ten "
        "times the size of the chip, then, by step-and-repeat photolithography, to a mask that printed the pattern "
        "across a whole wafer. Plates of soda glass with silver halide images gave way to fused silica coated with "
        "chromium, which blocks ultraviolet light better, and the first pattern generators gave way to "
        "electron-beam and laser writers working straight from the computer design. A mask shop works in clean air, "
        "since a single speck of dust on a mask is printed onto every chip it makes.",
  strategy="Better masks make better chips: the city's chip-making industry produces more and earns gold and research. "
           "It needs power and a Factory (Microchips) or an Electronics Manufacturing District.",
  icon='A square glass photomask with a fine gold-and-chrome grid pattern, held up by gloved fingers against a yellow '
       'safelight. Chrome silver, gold and amber.',
  splash=None)

# ------------------------------------------------------------------ Adaptive Optics (Information, cost column 95)
B(key='HZ_LASER_GUIDE_STAR_STATION', kind='REG', name='Laser Guide Star Station', tech=ADO, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 3),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_OBSERVATORY']))],
  # review r8-rev-threads-2: 10 -> 5 percent (live ordinary Earth research percent tops out at 5, columns 109-132)
  eff=[('CommerceChanges', commerce(-5, 5)), ('CommerceModifiers', commerce(0, 5)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 6)],
  summary='-5 gold, +5 research, +5 percent research, 1 Scientist slot, education 5; needs power and an Observatory',
  pedia="Adaptive optics needs a bright star close to its target to measure the turbulence of the air, and most of "
        "the sky has none, so observatories make their own. A laser shone up from the telescope either scatters off "
        "the air fifteen to twenty-five kilometres up or, tuned to the yellow light of sodium at 589 nanometres, makes "
        "the thin layer of sodium atoms left by burning meteors, between about 80 and 105 kilometres high, glow as an "
        "artificial star. The light of that star coming back down tells the computers how to bend the deformable "
        "mirror. The great observatories of Hawaii and the Chilean Andes now send golden beams into the night, and the "
        "Very Large Telescope's Adaptive Optics Facility fires several sodium lasers at once.",
  strategy="An artificial star sharpens every telescope in the city: research rises by a share and a scientist can "
           "work here. It needs an Observatory and power, and the Very Large Telescope rewards every station you own.",
  icon='A thin golden-orange laser beam rising from a white observatory dome into a starry sky, ending in a small bright '
       'dot. Gold, white and night blue.',
  splash=None)

B(key='HZ_VERY_LARGE_TELESCOPE', kind='WW', name='Very Large Telescope', tech=ADO, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_LASER_GUIDE_STAR_STATION']))],
  eff=[('CommerceChanges', commerce(0, 20, 4))] + culture_doubling(1) +
      [('FreeSpecialistCounts', free_specialists([('SPECIALIST_SCIENTIST', 2)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_LASER_GUIDE_STAR_STATION', (0, 3))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 3)], flav=[('SCIENCE', 8), ('CULTURE', 2)], nuke=True,
  summary='+20 research, +4 culture (doubles), 2 free Scientists, every Laser Guide Star Station +3 research, Great '
          'Scientist points, education 10, tourism 3; needs pop 10 and a Laser Guide Star Station',
  pedia="The European Southern Observatory, an intergovernmental organisation of European states, operates the Very "
        "Large Telescope on Cerro Paranal in the Atacama Desert of northern Chile. It is four telescopes, each with a "
        "main mirror 8.2 metres across, named Antu, Kueyen, Melipal and Yepun, the Mapuche words for the Sun, the "
        "Moon, the Southern Cross and the evening star. The first began work in May 1998 and the others in 1999 and "
        "2000, and smaller movable telescopes can join them as a single interferometer. Its adaptive optics give "
        "images in the near infrared up to three times sharper than those of the Hubble Space Telescope. In April "
        "2004 a European team used it to photograph 2M1207b, a young object of planetary mass about 170 light-years "
        "away and one of the first exoplanet candidates ever seen directly.",
  strategy="Four giant eyes under the clearest skies on Earth bring a great deal of research and culture, two working "
           "scientists and Great Scientists, and every Laser Guide Star Station you own sees further. It needs a Laser "
           "Guide Star Station.",
  icon='Four boxy silver telescope enclosures in a row on a flattened desert mountaintop under a starry sky, an '
       'orange laser beam rising from one. Silver, ochre and night blue.',
  splash='Cerro Paranal at dusk: four great cylindrical silver enclosures stand open on the levelled summit of a bare '
         'ochre mountain, the huge mirrors visible inside, while a bright orange laser beam climbs from one into a '
         'violet sky full of stars and the Milky Way. In the foreground an engineer in a red jacket walks between the '
         'domes. Ochre, silver, violet and laser orange.')

# ------------------------------------------------------------------ Exo-Earth Imaging (Nanotech, cost column 109)
B(key='HZ_NULLING_INTERFEROMETER_ARRAY', kind='REG', name='Nulling Interferometer Array', tech=EXO, adv='ADVISOR_SCIENCE',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_CISLUNAR_TELESCOPE', 'BUILDING_DEEP_SPACE_TELESCOPE']))],
  eff=[('CommerceChanges', commerce(0, 15)), ('CommercePerPopChanges', commerce(0, 15)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[], flav=[('SCIENCE', 7)],
  summary='space: +15 research, +0.15 research per citizen, 1 Scientist slot; needs a Cislunar or Deep Space Telescope',
  pedia="An interferometer combines the light of several telescopes as if they were pieces of one great mirror. In "
        "1978 Ronald Bracewell proposed to shift the light of one telescope by half a wave, so that the light of a star "
        "cancels on the line of sight while a planet beside it still shines through. Studies such as the European Darwin "
        "mission and the Large Interferometer For Exoplanets planned to fly such telescopes in formation. A space city "
        "can keep a standing array of its own: collector mirrors spread along long baselines, a combiner station, and "
        "the crews who keep them aligned to a fraction of a wavelength while they read the warm infrared glow of "
        "planets around nearby stars.",
  strategy="A standing array of telescopes adds research that grows with the city's population and a place for a "
           "scientist. It needs a Cislunar or Deep Space Telescope, and the Habitable Worlds Observatory makes it "
           "stronger.",
  icon='Four small gold-foil telescopes in a diamond around a central combiner craft, thin light paths drawn between '
       'them against black space. Gold, white and black.',
  splash=None)

B(key='HZ_BIOSIGNATURE_LABORATORY', kind='REG', name='Biosignature Laboratory', tech=EXO, adv='ADVISOR_SCIENCE',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 10, 10)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 5), ('CULTURE', 3)],
  summary='space: +10 research, +10 culture, 1 Scientist slot, education 5',
  pedia="A spectrum taken from a distant planet is a few faint lines, and reading life into them is hard. Oxygen alone "
        "can be made by lifeless chemistry, but large amounts of oxygen together with methane are out of chemical "
        "balance in a way that living things maintain on Earth. A biosignature laboratory gathers what the telescopes "
        "of the whole system record and compares it with the air of the Earth through its long history, with the "
        "chemistry of lifeless worlds and with models of planets that have never been seen. It trains astrobiologists, "
        "keeps the list of candidate worlds and decides which targets deserve more telescope time.",
  strategy="Reading other worlds for signs of life adds research and culture and a scientist to a space city; the "
           "Habitable Worlds Observatory rewards every laboratory you own.",
  icon='A glowing spectrum band with a few dark absorption lines, one of them circled, over a faint blue planet disc. '
       'Rainbow, black and soft blue.',
  splash=None)

B(key='HZ_HABITABLE_WORLDS_OBSERVATORY', kind='WW', name='Habitable Worlds Observatory', tech=EXO, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 12), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist(['BUILDING_COMMERCIAL_SPACEPORT']))],
  eff=[('CommerceChanges', commerce(0, 30, 15)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_BIOSIGNATURE_LABORATORY', (0, 10)),
                                               ('BUILDING_HZ_NULLING_INTERFEROMETER_ARRAY', (0, 5))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 15), ('TOURISM', 3)], flav=[('SCIENCE', 8), ('CULTURE', 3)], nuke=True,
  summary='+30 research, +15 culture, +10 percent research, every Biosignature Laboratory +10 research, every Nulling '
          'Interferometer Array +5 research, Great Scientist points, education 15; needs pop 12, power and a '
          'Commercial Spaceport',
  pedia="The survey of priorities for American astronomy in the 2020s, made by the National Academies, recommended "
        "that NASA build a large space telescope able to find and study planets like the Earth around other stars. "
        "The mission, named the Habitable Worlds Observatory, grew out of two earlier studies, LUVOIR and HabEx. Its "
        "present concepts give it a main mirror six to eight metres across and a coronagraph or starshade stable "
        "enough to block a star's light ten billion times, so that it can photograph at least 25 potentially "
        "habitable worlds and search their spectra for oxygen and methane. It would also study galaxies and the "
        "origin of the elements in ultraviolet, visible and infrared light. Its launch is aimed at the 2040s, and its "
        "cost has been estimated at no less than eleven billion dollars.",
  strategy="The telescope that may find another living world brings research, culture and Great Scientists, and every "
           "Biosignature Laboratory and Nulling Interferometer Array in your space cities works harder. It needs a "
           "Commercial Spaceport.",
  icon='A large segmented golden telescope mirror behind a long open baffle tube, floating in black space with a small '
       'blue dot in the distance. Gold, white and black.',
  splash='Deep space far beyond the Moon: a great space telescope with a hexagonal segmented gold mirror inside a long '
         'white baffle, solar panels folded beneath, turns toward a nearby yellow star whose glare is blocked out, '
         'while a tiny pale blue planet shows beside it. The Earth hangs small and blue in one corner. Gold, white, '
         'black and pale blue.')

# ---------------------------------------------------------------- re-home proposals (verdicts of tools\rehome_check.py)
REHOME = [
    ('BUILDING_HZ_STARSHADE_FLOTILLA', 'building', 'TECH_OPTRONICS', EXO,
     'The Starshade Flotilla (round 6, batch AO) IS the starshade of Exo-Earth Imaging. rehome_check.py does not know '
     'round-8 technologies (exit 3), so it was run against TECH_LUNAR_TRADE, a live technology at the same cost column '
     '109: VERDICT: SAFE-EARLIER (column 114 -> 109; nothing stranded; it still needs a cislunar colony and a Cislunar '
     'Telescope; iCost 30755 stays as set for column 114). Round 6 content: the coordinator decides (DV may want it).'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Diocles', 'Greek mathematician, about 240-180 BC; On Burning Mirrors, first known proof of the focal property of the parabola'),
    ('UNIT_GREAT_ENGINEER', 'Chester Moore Hall', 'English lawyer and inventor, 1703-1771; made the first achromatic lenses (1729 or 1733)'),
    ('UNIT_GREAT_ENGINEER', 'John Dollond', 'English optician, 1706-1761; achromatic doublet, Copley Medal 1758'),
    ('UNIT_SCIENTIST', 'Joseph von Fraunhofer', 'German optician and physicist, 1787-1826; 574 dark lines of the solar spectrum (1814), the Dorpat refractor (1824)'),
    ('UNIT_SCIENTIST', 'Gustav Kirchhoff', 'German physicist, 1824-1887; spectral analysis with Robert Bunsen (1859-1860)'),
    ('UNIT_SCIENTIST', 'William Huggins', 'British astronomer, 1824-1910; first spectrum of a planetary nebula (1864)'),
    ('UNIT_SCIENTIST', 'Antonia Maury', 'American astronomer, 1866-1952; Harvard study of the spectra of bright stars (1897)'),
    ('UNIT_SCIENTIST', 'Ernst Abbe', 'German physicist and optical engineer, 1840-1905; optical instruments at Jena with Carl Zeiss and Otto Schott'),
    ('UNIT_GREAT_ENGINEER', 'Ernst Ruska', 'German engineer, 1906-1988; built the first electron microscope with Max Knoll (1931), Nobel Prize 1986'),
    ('UNIT_GREAT_ENGINEER', 'Jay Lathrop', 'American engineer, 1927-2022; invented photolithography with James Nall at the Diamond Ordnance Fuze Laboratories'),
    ('UNIT_SCIENTIST', 'Bernard Lyot', 'French astronomer, 1897-1952; invented the coronagraph'),
    ('UNIT_SCIENTIST', 'Horace Babcock', 'American astronomer, 1912-2003; first proposed adaptive optics (1953)'),
]

HINTS = [
    "The Institute of Theoretical and Applied Optics, the capstone of the Lens, needs two Optical Instrument Makers and two Spectral Analysis "
    "Laboratories in your empire, and the Voyage's Institute of Stellar Cartography cannot be founded without it.",
    "The Very Large Telescope adds research to every Laser Guide Star Station you own, and the Habitable Worlds "
    "Observatory does the same for the Biosignature Laboratories and Nulling Interferometer Arrays of your space cities.",
]


# ====================================================================================== EMIT
def esc(s):
    return s.replace('&', 'and')


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child, x, child))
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
    # schema order: FreePromoTypes immediately before MapCategoryTypes (ROUND8_GUIDE 4.3)
    if e.get('capstone') and USE_TRADITION:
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
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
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


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def plan_order():
    return sorted(PLAN_CL, key=lambda x: float(PLAN_CL[x]['x_new']))


def text_entries():
    out = []
    for t in plan_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CL[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CL if t not in TECHS] + [t for t in TECHS if t not in PLAN_CL]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CL (round 8 "Crescendo", thread "the Lens"): optics and the sciences of seeing - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
               sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CL, 'Modules', 'Horizons', 'Horizons_CL_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CL, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CL_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in plan_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CL, 'techs_CL.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in plan_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CL[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CL, 'art_CL.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CL, 'rehome_CL.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CL, 'gp_names_CL.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CL, 'hints_CL.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-34s %-28s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    main()
