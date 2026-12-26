# -*- coding: ascii -*-
"""Generator for Horizons batch RV (round 11 "Grandeur"): the thread "the Screen" - recorded and broadcast images.

    python gen_rv.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RV_CIV4BuildingInfos.xml       9 ordinary buildings (2 orbital), 4 World Wonders, 1 capstone
                                                              (+1 ordinary building if the plan places the spare Stereoscopy)
  XML\\GameText\\Modules\\Horizons\\Horizons_RV_CIV4GameText.xml   buildings and the four texts of the 7 technologies
  techs_RV.tsv, art_RV.tsv, rehome_RV.tsv, gp_names_RV.tsv, hints_RV.json, _work\\items_RV.tsv (summary for verify_rv.py)
No units (notes_RV.md section 3). Edit here and re-run; never hand-edit the generated files. notes_RV.md is written by
hand. Pattern: round 11 batch RJ (gen_rj.py: buildings, texts, tags sorted into the order of the live schema).

Prices (ROUND11_GUIDE 4.2): read TECH_PLAN_R11.tsv (round 11, thread RV) at EVERY run; a technology not yet in the plan
gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft era, and one line
"PROVISIONAL: <type>" is printed. The spare technology Stereoscopy (and its building) is written only when the plan
places it for RV (THREAD_NOTES_R11 1).
"""
import io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RV = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RV))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
SCHEMA = os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4BuildingsSchema.xml')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND9_GUIDE 2)
MULT = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
USE_TRADITION = True          # the capstone's free promotion (batch NA has staged PROMOTION_HZ_TRADITION_SCREEN)


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('round') == '11' and d.get('thread') == 'RV')
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == 'RV')
MUST = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'must']
SPARES = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'spare']
LEVEL = {}
for d in read_tsv(LEVELS):
    if not d.get('cost_col', '').strip() or not d.get('rule_REG', '').strip():
        continue
    LEVEL.setdefault(int(d['cost_col']), d)


def live_cost_cols():
    out = {}
    for ln_ in io.open(COLS, encoding='utf-8').read().splitlines()[1:]:
        p = ln_.split('\t')
        if len(p) > 1 and p[1].strip():
            out[p[0]] = int(float(p[1]))
    return out


LIVE_COLS = live_cost_cols()
PROVISIONAL = []


def era_middle(era):
    """middle cost_col of the enabled live technologies of a draft era (ROUND11_GUIDE 4.2)"""
    vals = sorted(LIVE_COLS[t] for t, d in R['techs'].items()
                  if d.get('enabled') and d.get('era') == 'C2C_ERA_' + era and t in LIVE_COLS)
    return vals[len(vals) // 2]


def cost_col(tech):
    if tech in PLAN_ROWS:
        return int(PLAN_ROWS[tech]['cost_col'])
    if tech in DRAFT_ROWS:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_middle(DRAFT_ROWS[tech]['era'])
    return LIVE_COLS[tech]


def tech_era(t):
    if t in PLAN_ROWS:
        return PLAN_ROWS[t]['era']
    return DRAFT_ROWS[t]['era']


def tech_name(t):
    if t in PLAN_ROWS:
        return PLAN_ROWS[t]['name']
    if t in DRAFT_ROWS:
        return DRAFT_ROWS[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


def cost(e):
    cols = [cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])]
    return int(LEVEL[max(cols)][MULT[e['kind']]])


# ------------------------------------------------------------------ XML value helpers (CL / RC / RJ pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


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


def bonus_happy(pairs):                       # +n happiness in the city for each listed resource it has
    return ('raw', [('BonusHappinessChange', [('BonusType', 'BONUS_' + b), ('iHappinessChange', n)]) for b, n in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


ART, SCI = 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST'
CO, ML, DF, VT, OI, DI, VC = ('TECH_HZ_CAMERA_OBSCURA', 'TECH_HZ_MAGIC_LANTERN', 'TECH_HZ_DOCUMENTARY_FILM',
                              'TECH_HZ_VIDEOTAPE', 'TECH_HZ_OVERVIEW_IMAGERY', 'TECH_HZ_DIGITAL_IMAGING',
                              'TECH_HZ_VOLUMETRIC_CAPTURE')
ST = 'TECH_HZ_STEREOSCOPY'                    # spare: written only when the plan places it for RV
BASE_ORDER = [CO, ML, DF, VT, OI, DI, VC]


def spare_placed(t):
    return t in PLAN_ROWS


def tech_order():
    out = list(BASE_ORDER)
    if spare_placed(ST):
        out.insert(3, ST)          # Industrial, between Documentary Film and Videotape; sorted by column below
    if all(t in PLAN_ROWS for t in out):
        out.sort(key=lambda t: float(PLAN_ROWS[t]['x_new']))
    return out


AES = 'TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS'     # review: first orbital-city technology (live x 139, cost column 100)

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[CO] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_SCIENCE:3', '',
    "Constantijn Huygens, letter to his parents from London, 1622, after seeing Cornelis Drebbel's camera obscura; English "
    "translation as printed in the Wikipedia article 'Camera obscura' (checked 2026-11-28)",
    "A camera obscura, Latin for 'dark room', is a darkened room or box with a small hole in one wall. Light from the "
    "bright scene outside passes through the hole and paints a picture of it, upside down, on the opposite wall. The "
    "Mohist canon of China, written down in the fourth century BC, explained the inverted image by light that travels in "
    "straight lines, and in the early eleventh century Ibn al-Haytham studied light with darkened rooms in his Book of "
    "Optics. Astronomers watched eclipses of the Sun safely through such pinholes. In 1550 Gerolamo Cardano described a "
    "lens in the hole, which made the image bright and sharp; Giambattista della Porta's Natural Magic of 1558 made the "
    "dark room a famous marvel, and in the 1560s Daniele Barbaro recommended it to painters. Draughtsmen carried portable "
    "boxes with a lens and a mirror to trace landscapes and city views, and in 1604 Johannes Kepler gave the device its "
    "name. In the "
    "1820s Nicephore Niepce fixed the image of a camera obscura on a coated plate, and the dark box became the "
    "photographer's camera.",
    '"All painting is dead by comparison, for here is life itself or something more elevated if one could articulate '
    'it." - Constantijn Huygens',
    "Camera Obscura brings the View Painters' Studio, and the Outlook Tower is built on it",
    'A dark wooden box with a small round lens on the front; on the frosted glass on its top a small upside-down '
    'picture of a sunlit tree and church. Dark wood, brass and warm daylight colours.')
TECHS[ML] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_GOLD:2', '',
    "Samuel Pepys, Diary, 19 August 1666 (Wheatley's text as printed at pepysdiary.com/diary/1666/08/19/, checked "
    "2026-11-28)",
    "The magic lantern turned the camera obscura inside out: instead of letting the world into a dark room, it threw a "
    "bright picture out into one. A lamp, a concave mirror and a lens projected pictures painted on glass slides onto a "
    "wall or a screen. The Dutch scientist Christiaan Huygens drew such a device about 1659, and within a few years "
    "travelling lanternists were showing it in the cities of Europe; in London in 1666 an optician showed Samuel Pepys "
    "one. In Paris in the late 1790s Etienne-Gaspard Robertson staged his Fantasmagorie, ghost shows in which lanterns on "
    "wheels, hidden "
    "behind a screen, made spectres grow, shrink and rush at a terrified audience. In the nineteenth century brighter "
    "limelight lamps and photographic slides made the lantern a medium of instruction: lecturers on travel, science and "
    "temperance toured with sets of slides, and two lanterns side by side produced dissolving views, one scene melting into "
    "the next. The lamps, lenses, screens and audiences of the lantern show passed straight to the cinema.",
    '"He did also bring a lanthorne with pictures in glasse, to make strange things appear on a wall, very pretty." '
    '- Samuel Pepys',
    "Magic Lantern brings the Lantern Theatre, and the Royal Polytechnic Institution is built on it",
    'A brass magic lantern with a tall chimney and a round lens, throwing a bright cone of light onto a painted glass '
    'picture of a ship on a dark wall. Brass, warm yellow light and deep blue.')
TECHS[DF] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_ESPIONAGE:2', '',
    "John Grierson (as 'The Moviegoer'), review of Moana, New York Sun, 8 February 1926; quoted in Forsyth Hardy (ed.), "
    "Grierson on Documentary (London, 1946)",
    "From the first films people pointed cameras at the real world. The operators of the Lumiere brothers filmed workers "
    "leaving a factory, trains arriving and the streets of foreign cities, and from about 1910 cinema newsreels brought "
    "the events of the week to the screen. In 1922 Robert Flaherty's Nanook of the North followed an Inuit family in the "
    "far north of Quebec through a whole feature, and in 1926 the Scottish critic John Grierson, reviewing Flaherty's "
    "Moana, wrote that it had documentary value, and the word stuck to the form. In the Soviet Union Dziga Vertov's Man with a "
    "Movie Camera (1929) made the life of a city into a film poem. Grierson went on to run film units for the British "
    "state, at the Empire Marketing Board and then the General Post Office, and in 1939 he became the first head of "
    "Canada's national film board. In the Second World War every side made factual films to inform, rally and persuade, "
    "and newsreels and documentaries were the first moving-image news of the masses.",
    '"Of course Moana, being a visual account of events in the daily life of a Polynesian youth and his family, has '
    'documentary value." - John Grierson',
    "Documentary Film brings the Newsreel Theatre and the GPO Film Unit, the capstone of the Screen",
    'A hand-cranked wooden film camera on a tripod pointed at a steam train crossing a viaduct, a strip of film curling '
    'from it. Wood brown, black film and grey steam.')
TECHS[VT] = (
    'ADVISOR_CULTURE', 'FLAVOR_GOLD:4;FLAVOR_CULTURE:4', '',
    "Nam June Paik, manifesto, New York, October 1965; cited in Jasia Reichardt, The Computer in Art (London, 1971), "
    "p. 95 (Wikiquote, checked 2026-11-28)",
    "Television was at first live or nothing: a programme existed only while it was broadcast, and a copy could be kept "
    "only by filming the screen. Magnetic tape already recorded sound, but a picture holds far more information, and the "
    "tape had to pass the recording head at a very great speed. In April 1956 a team of engineers from California showed "
    "the first practical videotape recorder at a broadcasters' convention in Chicago: four heads spinning across a tape "
    "two inches wide. Within months networks used it to delay programmes across time zones. In December 1963 a director "
    "replayed a scoring play during a live broadcast of an American football game, the first instant replay, and "
    "televised sport changed for good. Portable video cameras, taken into the streets by artists and activists from the "
    "later 1960s, the home video cassette of the 1970s and the camcorder of the 1980s let people tape, rent, collect and "
    "make their own pictures, and video rental shops spread through the towns of the world.",
    '"Someday artists will work with capacitors, resistors, and semiconductors as they work today with brushes, '
    'violins and junk." - Nam June Paik',
    "Videotape brings the Video Rental Store",
    'A black video cassette with two white tape reels showing through its window, a loop of brown tape spilling from '
    'it. Black, white and brown on blue.')
TECHS[OI] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_CULTURE:4;FLAVOR_ESPIONAGE:2', '',
    "William Anders, Apollo 8 onboard voice transcript, 24 December 1968, as printed in the Wikipedia article "
    "'Earthrise' (checked 2026-11-28); replaces a Fred Hoyle quotation of 1948 whose only printing found is secondary",
    "For all of history no one had seen the whole Earth. Cameras on captured rockets photographed its curve from 1946 "
    "and weather satellites watched its clouds from 1960, but on 24 December 1968 the crew of Apollo 8, the first people "
    "to orbit the Moon, saw the Earth rise over the lunar horizon, and the photograph William Anders took became one of "
    "the most reproduced pictures ever made. On 7 December 1972 the crew of Apollo 17 photographed the fully lit globe, "
    "the Blue Marble. That July the United States had launched the first Earth Resources Technology Satellite, later "
    "named Landsat 1, which imaged the land in several colours of light; its successors have watched forests, farms, "
    "cities and glaciers change for half a century. In the 1980s the writer Frank White named the overview effect, the "
    "change of outlook that astronauts report after seeing the planet whole. In 1990 the Voyager 1 probe turned its camera back from the edge of the planetary system and caught the Earth "
    "as a pale blue dot.",
    '"Oh my God! Look at that picture over there! There\'s the Earth coming up. Wow, that\'s pretty." '
    '- William Anders, Apollo 8, 1968',
    "Overview Imagery brings the Earth Observation Centre, and the EROS Data Center is built on it",
    'The blue and white globe of the Earth rising over the grey curved horizon of the Moon, black sky behind. Blue, '
    'white, grey and black.')
TECHS[DI] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_CULTURE:4;FLAVOR_GOLD:2', '',
    "Epigraph: the title of the JPEG standard, ITU-T Recommendation T.81 (September 1992) = ISO/IEC 10918-1, "
    "'Information technology - Digital compression and coding of continuous-tone still images - Requirements and "
    "guidelines' (a William J. Mitchell quotation from The Reconfigured Eye, 1992, could not be checked and was dropped)",
    "A digital image is a grid of numbers, each giving the brightness and colour of one small square, the pixel. In "
    "1957 Russell Kirsch and his colleagues at the National Bureau of Standards in Washington scanned a photograph of his "
    "infant son into the SEAC computer: the first digital picture, 176 pixels on a side. Space probes needed pictures "
    "that they could radio home as numbers, and in 1969 Willard Boyle and George Smith at Bell Laboratories invented the "
    "charge-coupled device, a chip that turns light into rows of electric charges to be read out one by one. In 1975 an "
    "engineer built a working digital camera around one: it weighed nearly four kilograms and needed twenty-three seconds "
    "to record a picture on cassette tape. The JPEG standard of 1992 made photographs small enough to send across "
    "networks, mobile telephones carried cameras from 2000, and by the middle of the 2010s digital projectors had replaced "
    "film in most of the cinemas of the world. Pictures became something everyone made by the thousand and shared at once.",
    '"Digital compression and coding of continuous-tone still images." - Title of the JPEG standard, 1992',
    "Digital Imaging brings the Digital Cinema",
    'A small square grid of coloured pixels forming a simple picture of an eye, beside a silver image-sensor chip with '
    'gold contacts. Bright primary colours, silver and gold.')
TECHS[VC] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_GOLD:3;FLAVOR_SCIENCE:2', '',
    "Ivan E. Sutherland, 'The Ultimate Display', Proceedings of the IFIP Congress 1965, vol. 2, pp. 506-508",
    "Film and video record a scene from one point of view; volumetric capture records it in three dimensions, so that "
    "it can be seen afterwards from any side. Motion capture began with markers fixed to a performer's body and cameras "
    "that followed their paths, and from around the turn of the millennium performance capture carried the movements "
    "and faces of actors into computer-made characters. In 1999 Paul Debevec and his colleagues built the first light "
    "stage, which lit a face from every direction in turn while a camera recorded it, so that it could later be shown "
    "under any light. In the 2010s studios ringed with dozens of cameras turned whole performances into moving "
    "three-dimensional models, and from 2019 film-makers shot actors in front of curved walls of LED screens that showed "
    "computer-rendered worlds moving with the camera. Museums and archives began to record people and places in the "
    "same way, so that a voice, a face and a gesture could be met again in three dimensions. Holographic and "
    "virtual-reality displays need exactly such recordings to show real people and real places.",
    '"The ultimate display would, of course, be a room within which the computer can control the existence of matter." '
    '- Ivan Sutherland',
    "Volumetric Capture brings the Virtual Production Stage, and the Light Stage is built on it; once orbital cities "
    "exist, it also brings them the Earth-Viewing Cupola and the Volumetric Playhouse",
    'A ring of many small cameras and lights on a dark geodesic frame around a glowing outline of a human figure made '
    'of points of light. Black, white and cyan.')
TECHS[ST] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GOLD:2', '',
    "Oliver Wendell Holmes, 'The Stereoscope and the Stereograph', The Atlantic Monthly, vol. 3, June 1859, p. 747",
    "Two eyes see the world from two slightly different places, and the brain fuses the two views into depth. In 1838 "
    "Charles Wheatstone described to the Royal Society a mirror stereoscope that showed each eye its own drawing of a "
    "solid figure, and the flat drawings stood out in relief. David Brewster's smaller lens stereoscope was shown at the "
    "Great Exhibition in London in 1851, where Queen Victoria admired it, and within a few years paired photographs of "
    "distant cities, ruins, mountains and wonders were sold by the hundred thousand for viewing in the parlour. In 1861 "
    "Oliver Wendell Holmes designed a cheap hand viewer and deliberately left it unpatented, and stereo cards became the "
    "picture magazines of the late nineteenth century. Stereo pictures returned in the 3D films of 1952 to 1954, seen "
    "through coloured or polarised glasses, and in 1968 Ivan Sutherland's head-mounted display set a separate computer "
    "picture before each eye. Every 3D cinema and every virtual-reality headset is a stereoscope.",
    '"Form is henceforth divorced from matter." - Oliver Wendell Holmes',
    "Stereoscopy brings the Stereoview Studio",
    'A wooden hand stereoscope with two round lenses and a hood, holding a card with two side-by-side photographs of a '
    'temple. Wood brown, brass and sepia.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('power', 0)
    SPEC.append(k)


VIEW, LANTERN, NEWSREEL, EOC, VPS = ('BUILDING_HZ_VIEW_PAINTERS_STUDIO', 'BUILDING_HZ_LANTERN_THEATRE',
                                    'BUILDING_HZ_NEWSREEL_THEATRE', 'BUILDING_HZ_EARTH_OBSERVATION_CENTRE',
                                    'BUILDING_HZ_VIRTUAL_PRODUCTION_STAGE')

# ------------------------------------------------------------------ Camera Obscura (Medieval in the plan)
B(key='HZ_VIEW_PAINTERS_STUDIO', kind='REG', name="View Painters' Studio", tech=CO, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(1, 0, 2))],
  props=[('TOURISM', 2)], flav=[('CULTURE', 4), ('GOLD', 2)],
  summary='+1 gold, +2 culture, tourism 2',
  pedia="Painters of city views and landscapes were among the first to use the camera obscura as a working tool. "
        "In the 1560s Daniele Barbaro advised artists to trace the picture that a lens threw onto a sheet of paper in a "
        "darkened room, and in the following centuries draughtsmen used portable boxes in which a mirror turned the "
        "image up onto a pane of glass or a sheet of paper. The view painters of eighteenth-century Venice, the "
        "vedutisti, sold detailed pictures of their city to travellers on the Grand Tour, and Canaletto, the most famous "
        "of them, owned a camera obscura. Topographical artists carried such cameras on their travels until photography "
        "took over their work.",
  strategy="A studio of view painters adds a little gold, culture and tourism to any city. The Outlook Tower needs one in "
           "its city.",
  icon='An easel with a half-finished painting of a canal and domes, beside a wooden box camera with a lens. Wood brown, '
       'canal blue and warm ochre.',
  splash=None)

B(key='HZ_OUTLOOK_TOWER', kind='WW', name='Outlook Tower', tech=CO, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist([VIEW]))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(2, 2, 6))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([(VIEW, (0, 0, 1))]))],
  gp=('UNIT_ARTIST', 2), props=[('EDUCATION', 6), ('TOURISM', 6)], flav=[('CULTURE', 6), ('SCIENCE', 2)], nuke=True,
  summary="+2 happy, +2 gold, +2 research, +6 culture (doubles), every View Painters' Studio +1 culture, Great Artist "
          "points, education 6, tourism 6; needs pop 6 and a View Painters' Studio",
  pedia="On Castlehill, at the head of the Royal Mile below Edinburgh Castle, an old townhouse became the city's camera "
        "obscura. Maria Theresa Short, who had shown telescopes to the public on Calton Hill since 1835, bought the house "
        "in 1852, added two storeys and opened it in 1853 as Short's Observatory, Museum of Science and Art; in the "
        "topmost room a lens and a mirror threw a moving picture of the streets, the castle and the hills onto a white "
        "table for paying visitors. In 1892 the biologist and town planner Patrick Geddes took it over and renamed it the "
        "Outlook Tower, a museum for studying a city and its region: exhibits rose from the world on the ground floor "
        "through Europe, the English-speaking countries and Scotland to Edinburgh, with the camera at the top showing the "
        "living city. The camera obscura on Castlehill still shows Edinburgh to its visitors.",
  strategy="Edinburgh's camera obscura brings happiness, lasting culture, tourism and Great Artists, and every View "
           "Painters' Studio you own grows more famous. It needs a View Painters' Studio in the city.",
  icon='A tall narrow stone tenement tower with a small dark rooftop turret and a round lens on top. Grey stone, slate '
       'and sky blue.',
  splash="Edinburgh's Castlehill in the 1890s: inside a dark round room at the top of a stone tower, a circle of "
         "Victorian visitors in coats and hats bend over a white dish-shaped table on which a bright living picture of "
         "the city's roofs, spires and distant hills is projected from a lens in the ceiling. Dark room, glowing white "
         "table, grey and green city colours.")

# ------------------------------------------------------------------ Magic Lantern (Renaissance in the plan)
B(key='HZ_LANTERN_THEATRE', kind='REG', name='Lantern Theatre', tech=ML, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_GLASSWARE')],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 3))],
  props=[('EDUCATION', 3)], flav=[('CULTURE', 5), ('GOLD', 1)],
  summary='+1 happy, +1 gold, +3 culture, education 3; needs Glassware',
  pedia="Before the cinema, the screen belonged to the magic lantern. Showmen carried lanterns and boxes of painted "
        "glass slides from fair to fair, and by the nineteenth century lantern shows were given in church halls, "
        "mechanics' institutes, schools and theatres. Lit by limelight, a lantern could fill a screen before hundreds of "
        "people. Lecturers toured with sets of slides on distant lands, the stars, the Bible and temperance; slides with "
        "levers and gears made ships rock and windmills turn, and two or three lanterns together produced dissolving "
        "views, one scene melting into the next. Photographic slides made in large numbers brought the whole world to a "
        "village hall for an evening, and the lanternist's talk, music and changing pictures made a show that the first "
        "film programmes copied.",
  strategy="Evening lantern shows add happiness, culture and education to a city that has glassware for the slides. "
           "Two of them are needed for the GPO Film Unit, the capstone of the Screen.",
  icon='A dark hall with a bright circle of light on a white screen showing a painted moon, a brass lantern on a table '
       'in front. Black, warm yellow and brass.',
  splash=None)

B(key='HZ_ROYAL_POLYTECHNIC_INSTITUTION', kind='WW', name='Royal Polytechnic Institution', tech=ML,
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist([LANTERN]))],
  # review: 1.98 -> 1.55 x the Renaissance median (brief: about 1.6 at most): happiness 2 -> 1, research 4 -> 2
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 2, 5))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([(LANTERN, (0, 0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 4)], flav=[('CULTURE', 5), ('SCIENCE', 4)], nuke=True,
  summary='+1 happy, +2 research, +5 culture (doubles), every Lantern Theatre +1 culture, Great Scientist points, '
          'education 10, tourism 4; needs pop 6 and a Lantern Theatre',
  pedia="The Polytechnic Institution opened in Regent Street, London, in 1838 to show the public the inventions and "
        "discoveries of the age: working models of engines, electrical machines, a diving bell in which paying visitors "
        "went down under water, and lectures on chemistry and optics. It took the title Royal "
        "the next year. Its theatre became famous for the magic lantern: powerful lanterns lit by limelight threw "
        "dissolving views and huge photographic pictures onto a screen before large audiences. In 1862 the lecturer John "
        "Henry Pepper presented there a ghost that walked among the actors, made with a great sheet of glass, which has "
        "been called Pepper's Ghost ever since. In February 1896 the hall of the Polytechnic saw one of the first public "
        "film shows in Britain. The building later became a polytechnic college for working people.",
  strategy="London's great hall of popular science brings happiness, research, lasting culture and Great Scientists, "
           "and every Lantern Theatre you own puts on a better show. It needs a Lantern Theatre in the city.",
  icon='A grand classical facade with columns and a large lantern-shaped glowing window above the door. Cream stone, '
       'gold light and dark blue.',
  splash="A crowded Victorian lecture theatre in London, 1860s: rows of men in top hats and women in bonnets watch a "
         "huge bright picture of a sailing ship in a storm on a screen, thrown by a tall brass lantern on a platform "
         "at the back where a lecturer in a frock coat points with a cane. Dark hall, gold limelight, deep sea blues.")

# ------------------------------------------------------------------ Documentary Film (Industrial, provisional)
B(key='HZ_NEWSREEL_THEATRE', kind='REG', name='Newsreel Theatre', tech=DF, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_MOVIE_THEATRE']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2, 0, 2, 2))],
  props=[('EDUCATION', 4)], flav=[('CULTURE', 4), ('GOLD', 2), ('ESPIONAGE', 2)],
  summary='+1 happy, +2 gold, +2 culture, +2 espionage, education 4; needs a Movie Theatre',
  pedia="Newsreels, short films of the week's events, were shown before the main feature in cinemas from the 1910s, and "
        "after sound came in some cinemas showed nothing else. The Embassy on Broadway in New York became the first "
        "newsreel theatre in the United States in 1929, and newsreel cinemas followed in many cities, some of them in "
        "railway stations, such as the one that opened in London's Victoria Station in 1933, where travellers could "
        "watch an hour of news, sport, cartoons and short documentaries for a small price while they waited for a "
        "train. In wartime crowds queued to see the fronts where their families were "
        "fighting. Television brought the news into the home and emptied the newsreel theatres in the 1950s and 1960s, "
        "and most of them became ordinary cinemas.",
  strategy="An hour of news on the screen adds happiness, gold, culture and a little espionage to a city with a Movie "
           "Theatre. Two of them are needed for the GPO Film Unit.",
  icon='A small cinema front with a lit marquee and a round clock above the door, newspapers on a stand outside. '
       'Red, cream and black.',
  splash=None)

B(key='HZ_CAPSTONE_SCREEN', kind='NW', name='GPO Film Unit', tech=DF, adv='ADVISOR_CULTURE', capstone='SCREEN',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(LANTERN, 2), (NEWSREEL, 2)])),
         ('bForceNoPrereqScaling', 1)],     # review: the stated 2 + 2 also on the player's Giant map (DECISIONS_R11 13)
  # review: trimmed to the capstone rule EXACTLY - tools/capstone_plan.py's model: 1.5 x (own iCost + prerequisite
  # WONDERS; here none) x Industrial 5.63 / 1000 = 1.5 x 1740 x 5.63 / 1000 = 14.69 (was 18.44)
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 2 x 495 + 2 x 870 = 4470; target 1.5 x 4470 x 5.63 /
  # 1000 = 37.7; both strengthening lines +1 -> +4 culture, own culture 5 -> 7: value 37.5
  eff=[('CommerceChanges', commerce(0, 0, 7, 2)),
       ('GlobalBuildingExtraCommerces', gbec([(LANTERN, (0, 0, 4)), (NEWSREEL, (0, 0, 4))]))],
  gp=('UNIT_ARTIST', 1), props=[('EDUCATION', 3)], flav=[('CULTURE', 6), ('ESPIONAGE', 2)],
  summary="capstone: every Lantern Theatre and every Newsreel Theatre +4 culture; +7 culture, +2 espionage, Great Artist points, education 3, Tradition of the Screen for "
          "units trained here; needs 2 Lantern Theatres and 2 Newsreel Theatres",
  pedia="In 1933 the British General Post Office took over the film unit that John Grierson had built at the Empire "
        "Marketing Board, and for seven years the GPO Film Unit made short films about the post, the telephone and the "
        "radio and about the working people of Britain. Its young team experimented freely. Night Mail (1936), directed "
        "by Harry Watt and Basil Wright, set the overnight mail train from London to Scotland to a poem by W. H. Auden "
        "and music by Benjamin Britten; Len Lye painted abstract colour films straight onto the film stock; Humphrey "
        "Jennings began his work there. In 1940 the unit became the Crown Film Unit of the Ministry of Information and "
        "filmed Britain at war, among other films in Listen to Britain (1942). Its films set a pattern for public "
        "documentary in many countries.",
  strategy="The state film unit adds culture to every lantern theatre and newsreel theatre you own and gives units "
           "trained here the Tradition of the Screen. It needs two Lantern Theatres and two Newsreel "
           "Theatres in your empire.",
  icon='A film can with its lid half open and a reel of film unrolling, stamped with a simple crown and a posthorn. '
       'Silver, red and black.',
  splash='A small cutting room in London in the 1930s: young men and a woman in shirtsleeves and cardigans bend over a '
         'film editing bench with strips of film hanging from a line, while on a wall screen a steam locomotive pulls a '
         'mail train through the night. Warm lamp light, black film, grey steam.')

# ------------------------------------------------------------------ Videotape (Atomic, provisional)
B(key='HZ_VIDEO_RENTAL_STORE', kind='REG', name='Video Rental Store', tech=VT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(4, 0, 1)), ('BonusHappinessChanges', bonus_happy([('HIT_MOVIES', 1), ('TELEVISIONS', 1)]))],
  props=[], flav=[('GOLD', 4), ('CULTURE', 2)],
  summary='+4 gold, +1 culture, +1 happy with Hit Movies and with Televisions',
  pedia="Home video turned films into things that people could take home. When video cassette recorders reached ordinary "
        "households at the end of the 1970s, shops opened that rented out tapes of films for a night or two, and in "
        "the 1980s video rental grew into a trade that in some countries took in more money than the cinemas' box "
        "offices. The rental shop was a neighbourhood fixture: shelves of boxes sorted by kind, new releases in long rows "
        "of copies, membership cards, late fees and staff who knew what their customers liked. Foreign and independent "
        "films, concerts and exercise tapes reached towns that had never had them. Discs replaced tapes, and in the "
        "2000s films sent over networks emptied the shops.",
  strategy="Renting films for the evening brings gold, and makes the city happier when it has hit movies or "
           "televisions.",
  icon='A shop shelf of colourful video cassette boxes under a bright sign of a film reel. Bright blue, yellow and '
       'red.',
  splash=None)

# ------------------------------------------------------------------ Overview Imagery (Atomic, provisional)
B(key='HZ_EARTH_OBSERVATION_CENTRE', kind='REG', name='Earth Observation Centre', tech=OI, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), power=0,
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 4, 0, 3)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 5), ('ESPIONAGE', 2)],
  summary='+4 research, +3 espionage, 1 Scientist slot, education 5; needs power and a University',
  pedia="Satellites that image the Earth send down a steady stream of data, and an Earth observation centre turns it "
        "into knowledge. Receiving stations track each satellite as it passes overhead, computers correct the pictures "
        "for the curve of the Earth and the haze of the air, and analysts map crops, forests, floods, ice, the spread of "
        "cities and the damage after disasters. From the 1970s space and mapping agencies built such centres to serve "
        "farmers, foresters, planners and emergency services, and since 2000 an international charter has pledged "
        "satellite pictures to any country struck by a great disaster. Pictures that had once belonged to spies became "
        "the everyday tools of geography and environmental science.",
  strategy="Reading the Earth from orbit adds research, espionage and a place for a scientist to a city with power and "
           "a University. The EROS Data Center needs one in its city.",
  icon='A white satellite dish beside a low building, a false-colour satellite picture of green fields and a river on a '
       'screen in front. White, green, red and blue.',
  splash=None)

B(key='HZ_EROS_DATA_CENTER', kind='WW', name='EROS Data Center', tech=OI, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('bPrereqPower', 1), ('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist([EOC]))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 12, 6, 6)), ('CommerceModifiers', commerce(0, 10)),
       ('SpecialistCounts', specialists([(SCI, 2)])),
       ('GlobalBuildingExtraCommerces', gbec([(EOC, (0, 2, 0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10)], flav=[('SCIENCE', 7), ('ESPIONAGE', 3), ('CULTURE', 2)],
  nuke=True,
  summary='+2 happy, +12 research, +6 culture, +6 espionage, +10 percent research, 2 Scientist slots, every Earth '
          'Observation Centre +2 research +1 espionage, Great Scientist points, education 10; needs power, pop 10 and '
          'an Earth Observation Centre',
  pedia="In August 1973 the United States Geological Survey opened the EROS Data Center, named for its Earth Resources "
        "Observation Systems programme, on the open prairie north-east of Sioux Falls, South Dakota, a site from which a "
        "satellite passing over any part of the forty-eight states could be received. It became the archive "
        "of the Landsat satellites and of millions of aerial photographs: an unbroken record of the land surface of the "
        "Earth from 1972 onward, sold for decades to scientists, companies and governments and later opened to all. "
        "With it researchers measured the clearing of forests, the retreat of glaciers, "
        "the growth of cities and the spread of irrigation across whole continents and decades.",
  strategy="The archive of the land seen from space brings research, a research bonus, espionage, scientists and Great "
           "Scientists, and every Earth Observation Centre you own reads more from it. It needs power and an Earth "
           "Observation Centre in the city.",
  icon='A long low modern building on flat green prairie with a large white receiving dish beside it. White, green '
       'and pale blue.',
  splash="The open prairie of South Dakota in the 1970s: a long low building of concrete and dark glass stands among "
         "fields under a huge sky, a big white antenna dish tilted up beside it, while inside a window a technician "
         "studies a large false-colour satellite picture of farmland and rivers. Green and gold prairie, white, sky blue.")

# review 2026-11-28 (DECISIONS_R11 13): the two orbital buildings sit on the thread's latest technology, Volumetric
# Capture (Information, x 137), and WAIT for TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS (live, x 139, Nanotech, cost column
# 100), the technology of the first orbital (Cislunar) city buildings - so they are priced and capped as Nanotech.
B(key='HZ_EARTH_VIEWING_CUPOLA', kind='REG', name='Earth-Viewing Cupola', tech=VC, and_techs=[AES], adv='ADVISOR_SCIENCE',
  cats=SPACE,
  sizes=(1, 1, 1, 1), space='R9 Nanotech ordinary (waits for Advanced Environmental Systems): commerce 18 of 40, happiness 1 of 4, no percent, 1 of 2 slots',
  gates=[('TechTypes', [('PrereqTech', AES)])],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 8, 4, 6)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[], flav=[('SCIENCE', 5), ('ESPIONAGE', 3), ('CULTURE', 2)],
  summary='space: +1 happy, +8 research, +4 culture, +6 espionage, 1 Scientist slot',
  pedia="A city in orbit can give its people the view that changed the astronauts: a cupola of thick windows turned "
        "toward the world below. The International Space Station received such a module in 2010, with seven windows "
        "from which crews photographed the Earth for science and for themselves. In a space city an Earth-viewing "
        "cupola is an observatory for weather and disaster watch, a studio for photographers, and a quiet room where "
        "residents come to look at home.",
  strategy="A domed window on the world below adds research, culture, espionage, a scientist and a little happiness to "
           "a space city.",
  icon='A dome of seven windows, one large round window in the middle, looking down on a blue and white planet. '
       'Silver, blue and white.',
  splash=None)

# ------------------------------------------------------------------ Digital Imaging (Information, provisional)
B(key='HZ_DIGITAL_CINEMA', kind='REG', name='Digital Cinema', tech=DI, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_MOVIE_THEATRE']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(3, 0, 4)), ('BonusHappinessChanges', bonus_happy([('HIT_MOVIES', 1)]))],
  props=[('EDUCATION', 3), ('TOURISM', 2)], flav=[('CULTURE', 4), ('GOLD', 3)],
  summary='+1 happy, +3 gold, +4 culture, +1 happy with Hit Movies, education 3, tourism 2; needs power and a Movie '
          'Theatre',
  pedia="For a century cinemas showed films as reels of celluloid: heavy prints copied by the thousand, shipped in cans "
        "and scratched a little more at every showing. Digital projection replaced them. Projectors built around chips "
        "of tiny tilting mirrors first showed feature films to paying audiences in 1999, a common specification for "
        "digital cinema followed in 2005, and in the next ten years cinemas all over the world replaced their "
        "projectors, until most screens had no film at all. Films now arrived on hard drives or by satellite, every "
        "showing looked like the first, and small towns could see new films on the day they opened, as well as live "
        "concerts, operas and matches.",
  strategy="A digital projection booth adds happiness, gold, culture and tourism to a city with power and a Movie "
           "Theatre, and more happiness where hit movies are made.",
  icon='A modern digital projector throwing a bright beam with a tiny square grid of pixels into a dark cinema. Black, '
       'white beam and red seats.',
  splash=None)

# ------------------------------------------------------------------ Volumetric Capture (Information, provisional)
B(key='HZ_VIRTUAL_PRODUCTION_STAGE', kind='REG', name='Virtual Production Stage', tech=VC, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(['BUILDING_MOVIE_STUDIO', 'BUILDING_TV_STUDIO']))],
  eff=[('CommerceChanges', commerce(5, 0, 5)), ('SpecialistCounts', specialists([(ART, 1)]))],
  props=[('EDUCATION', 3)], flav=[('CULTURE', 5), ('GOLD', 4)],
  summary='+5 gold, +5 culture, 1 Artist slot, education 3; needs power and a Movie Studio or a TV Studio',
  pedia="In virtual production the scenery is neither built nor added afterwards: it is rendered in real time on a "
        "wall of light-emitting screens that surrounds the set. A tracking system follows the camera, and the picture "
        "on the wall shifts with every move, so that the background behaves through the lens as a real landscape would, "
        "and its light falls on the actors and their costumes. Such LED volumes came into wide use in film and "
        "television from 2019. Actors can see the world they are playing in, a crew can film a sunset all day long, "
        "and a studio can travel to a desert, a frozen sea or another planet without leaving its building.",
  strategy="A stage walled with screens adds gold, culture and an artist to a city with power and a film or television "
           "studio. The Light Stage needs one in its city.",
  icon='A curved wall of glowing screens showing a red desert under two moons, a camera on a crane and a small actor '
       'in front. Orange, black and blue.',
  splash=None)

B(key='HZ_LIGHT_STAGE', kind='WW', name='Light Stage', tech=VC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 3),
  gates=[('bPrereqPower', 1), ('iPrereqPopulation', 12), ('PrereqInCityBuildings', blist([VPS]))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(6, 4, 14))] + culture_doubling(1) +
      [('CommerceModifiers', commerce(0, 0, 10)), ('SpecialistCounts', specialists([(ART, 2)])),
       ('GlobalBuildingExtraCommerces', gbec([(VPS, (2, 0, 2))]))],
  gp=('UNIT_ARTIST', 3), props=[('EDUCATION', 8), ('TOURISM', 6)], flav=[('CULTURE', 7), ('GOLD', 3), ('SCIENCE', 2)],
  nuke=True,
  summary='+2 happy, +6 gold, +4 research, +14 culture (doubles), +10 percent culture, 2 Artist slots, every Virtual '
          'Production Stage +2 gold +2 culture, Great Artist points, education 8, tourism 6; needs power, pop 12 and a '
          'Virtual Production Stage',
  pedia="A light stage is a frame of lights built to record how a human face looks under any illumination. Paul Debevec "
        "and his colleagues built the first one in 1999 and presented it in 2000: a lamp on a movable arm lit a face from "
        "every direction in turn while a camera recorded it, so that the face could afterwards be shown in any light, "
        "indoors or out. Later light stages at the University of Southern California's Institute for Creative "
        "Technologies surrounded the sitter with spheres of programmable lamps and many cameras and caught skin, eyes and "
        "expressions in fine detail; a digital double of an actress made with one was shown in 2008. Film-makers used "
        "them for the faces of digital characters, and in 2014 a mobile light stage recorded President Barack Obama for "
        "a three-dimensional portrait made with the Smithsonian Institution.",
  strategy="The sphere of lights that records faces brings happiness, much lasting culture, a culture bonus, artists "
           "and Great Artists, and every Virtual Production Stage you own earns more. It needs power and a Virtual "
           "Production Stage in the city.",
  icon='A large geodesic sphere of small white lights and cameras around a seated figure in silhouette. White light, '
       'black and pale blue.',
  splash="A dark studio in Los Angeles in the 2010s: a seated woman sits calmly at the centre of a huge geodesic dome of "
         "hundreds of small white lamps and cameras on black struts, the lights flashing in patterns around her face, "
         "while technicians watch rows of monitors at the edge. Black, brilliant white and soft blue.")

B(key='HZ_VOLUMETRIC_PLAYHOUSE', kind='REG', name='Volumetric Playhouse', tech=VC, and_techs=[AES], adv='ADVISOR_CULTURE',
  cats=SPACE,
  sizes=(1, 1, 1, 1), space='R9 Nanotech ordinary (waits for Advanced Environmental Systems): commerce 18 of 40, happiness 1 of 4, no percent, 1 of 2 slots',
  gates=[('TechTypes', [('PrereqTech', AES)])],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(4, 0, 14)), ('SpecialistCounts', specialists([(ART, 1)]))],
  props=[('TOURISM', 10)], flav=[('CULTURE', 6), ('GOLD', 2)],
  summary='space: +1 happy, +4 gold, +14 culture, 1 Artist slot, tourism 10',
  pedia="Space cities lie seconds or hours of light-lag apart, too far for performers to tour and too far for live "
        "conversation. A volumetric playhouse lets them share theatre all the same: plays, concerts and dances recorded "
        "in three dimensions in one habitat are sent as data to the others and shown on holographic and virtual-reality "
        "stages, where the audience can walk round the performers. Habitats trade their best productions, and an actor "
        "can be seen in a hundred cities without ever leaving home.",
  strategy="A stage for performances recorded in three dimensions adds culture, gold, an artist and a little happiness "
           "to a space city.",
  icon='A dark circular stage with a glowing three-dimensional dancer made of light hovering over it, a curved hull '
       'window with stars behind. Cyan, violet and black.',
  splash=None)

# ------------------------------------------------------------------ Stereoscopy (spare: written only if placed)
B(key='HZ_STEREOVIEW_STUDIO', kind='REG', name='Stereoview Studio', tech=ST, adv='ADVISOR_CULTURE', spare=True,
  sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_PHOTOGRAPHY_STUDIO']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2, 0, 2))],
  props=[('TOURISM', 2)], flav=[('CULTURE', 4), ('GOLD', 3)],
  summary='+1 happy, +2 gold, +2 culture, tourism 2; needs a Photography Studio',
  pedia="A stereoview studio made pairs of photographs with a camera of two lenses set about as far apart as human eyes, "
        "printed them side by side on a card and sold them by the dozen. From the 1850s photographers travelled with such "
        "cameras to Egypt, the Holy Land, the Alps, the American West and the great cities, and publishers sold boxed "
        "sets of views to schools and households; others staged comic and sentimental scenes in the studio. Seen through "
        "a stereoscope, the flat card opened into a deep room or a valley one could almost step into. The views were the "
        "travel pictures of the nineteenth-century parlour, and the archives of stereo cards are now a record of the "
        "world as it was.",
  strategy="Selling photographs in depth adds happiness, gold, culture and tourism to a city with a Photography Studio.",
  icon='A twin-lens wooden camera on a tripod beside a stereo card with two matching photographs of a waterfall. Wood '
       'brown, brass and sepia.',
  splash=None)


def active_spec():
    return [e for e in SPEC if not e.get('spare') or spare_placed(e['tech'])]


# ---------------------------------------------------------------- units: none (notes_RV.md section 3)
UNIT_SPEC = []

# ---------------------------------------------------------------- re-home proposals: none (notes_RV.md section 2)
REHOME = []

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Giambattista della Porta', 'Neapolitan scholar, 1535-1615; Magia Naturalis (1558) made the camera obscura famous'),
    ('UNIT_ARTIST', 'Etienne-Gaspard Robertson', 'Belgian physicist and showman, 1763-1837; the Fantasmagorie ghost shows in Paris (late 1790s)'),
    ('UNIT_SCIENTIST', 'John Henry Pepper', 'English lecturer and chemist, 1821-1900; Royal Polytechnic Institution, Pepper\'s Ghost (1862)'),
    ('UNIT_ARTIST', 'Emile Reynaud', 'French inventor and artist, 1844-1918; praxinoscope, Theatre Optique (1892)'),
    ('UNIT_ARTIST', 'Robert Flaherty', 'American film-maker, 1884-1951; Nanook of the North (1922), Moana (1926)'),
    ('UNIT_ARTIST', 'John Grierson', 'Scottish film-maker and producer, 1898-1972; named the documentary (1926), EMB and GPO film units'),
    ('UNIT_ARTIST', 'Dziga Vertov', 'Soviet film-maker, 1896-1954; Kino-Pravda newsreels, Man with a Movie Camera (1929)'),
    ('UNIT_ARTIST', 'Esfir Shub', 'Soviet film editor, 1894-1959; The Fall of the Romanov Dynasty (1927), compilation documentary'),
    ('UNIT_GREAT_ENGINEER', 'Charles Ginsburg', 'American engineer, 1920-1992; led the team that built the first practical videotape recorder (1956)'),
    ('UNIT_ARTIST', 'Nam June Paik', 'Korean-American artist, 1932-2006; pioneer of video art'),
    ('UNIT_SCIENTIST', 'Willard Boyle', 'Canadian-American physicist, 1924-2011; co-inventor of the charge-coupled device (1969), Nobel Prize 2009'),
    ('UNIT_SCIENTIST', 'Russell Kirsch', 'American computer scientist, 1929-2020; the first scanned digital picture (1957)'),
]

HINTS = [
    "The GPO Film Unit, the capstone of the Screen, needs two Lantern Theatres and two Newsreel Theatres in your empire, "
    "and it adds culture to every lantern theatre and newsreel theatre you own.",
    "Space cities can build an Earth-Viewing Cupola once Overview Imagery is known and a Volumetric Playhouse once "
    "Volumetric Capture is known: research and espionage from the window, culture from recorded performances.",
]


# ====================================================================================== EMIT: buildings and texts
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, ch, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, ch, x, ch))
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


def schema_order():
    """element order of BuildingInfo in the live schema (XDR eltOnly = sequence)"""
    root = etree.parse(SCHEMA).getroot()
    for el in root.iter():
        if isinstance(el.tag, str) and el.tag.endswith('ElementType') and el.get('name') == 'BuildingInfo':
            return [c.get('type') for c in el if isinstance(c.tag, str) and c.tag.endswith('element')]
    raise SystemExit('BuildingInfo not found in the schema')


ORDER_OF = dict((t, i) for i, t in enumerate(schema_order()))


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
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
    L.append(('iAsset', 20 if (e['kind'] == 'WW' and is_space(e)) else {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    if e.get('power'):
        L.append(('iPower', e['power']))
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
    unknown = [tag for tag, v in L if tag not in ORDER_OF]
    if unknown:
        raise SystemExit('%s: tags not in the BuildingInfo schema: %s' % (t, unknown))
    L.sort(key=lambda p: ORDER_OF[p[0]])          # stable: list order kept inside one tag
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


def strategy_text(t):
    """no 'leads to <technology>' (THREAD_NOTES_R11 3): the plan may still move the neighbours"""
    return TECHS[t][6] + '.'


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in active_spec():
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    return out


# ====================================================================================== main
def main():
    missing = [t for t in MUST if t not in TECHS] + [t for t in BASE_ORDER if t not in MUST]
    if missing:
        sys.exit('techs not matching the draft musts: %s' % missing)
    unplaced = [t for t in BASE_ORDER if PLAN_ROWS and t not in PLAN_ROWS]
    if unplaced:
        print('NOTE: the round-11 plan holds RV rows but not yet these (placing in progress, or dropped - then move '
              'their content): %s' % unplaced)
    for t in SPARES:
        print('SPARE %s: %s' % (t, 'PLACED - texts and building written' if spare_placed(t) else 'not placed - nothing written'))
    spec = active_spec()
    n = lambda k: sum(1 for e in spec if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RV (round 11 "Grandeur", thread "the Screen"): recorded and broadcast images - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder. Generated by _work/gen_rv.py -->' % (
               n('REG'), n('WW'), n('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in spec:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RV, 'Modules', 'Horizons', 'Horizons_RV_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RV, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RV_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RV, 'techs_RV.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in spec:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(RV, 'art_RV.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RV, 'rehome_RV.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RV, 'gp_names_RV.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RV, 'hints_RV.json'), json.dumps(HINTS, indent=2) + '\n')

    items = ['kind\ttype\tname\ttech\tand_techs\tcost\tcost_col\tcats\tsummary']
    for e in spec:
        items.append('\t'.join((e['kind'], 'BUILDING_' + e['key'], e['name'], e['tech'], ','.join(e.get('and_techs', [])),
                                str(cost(e)), str(max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])),
                                ','.join(e['cats']), e['summary'])))
    write(os.path.join(HERE, 'items_RV.tsv'), '\n'.join(items) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(spec), len(UNIT_SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in spec:
        print('  %-3s %-34s %-30s %6d  cc%s' % (e['kind'], e['key'], e['tech'], cost(e), cost_col(e['tech'])))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, cost_col(t), DRAFT_ROWS[t]['era']))


if __name__ == '__main__':
    main()
