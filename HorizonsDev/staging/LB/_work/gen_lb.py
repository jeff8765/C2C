# -*- coding: ascii -*-
"""Generator for Horizons batch LB (round 11 "Grandeur"): the thread "the Beacon" - artificial light.

    python gen_lb.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_LB_CIV4BuildingInfos.xml        ordinary buildings (Earth and orbital), World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_LB_CIV4GameText.xml   buildings and the four texts of each technology
  techs_LB.tsv, art_LB.tsv, rehome_LB.tsv, gp_names_LB.tsv, hints_LB.json
Edit here and re-run; never hand-edit the generated files. notes_LB.md is written by hand.
No units (notes_LB.md, "Units": no honest unit with a game role was found; the lightship was weighed and left out).

Prices (ROUND11_GUIDE 4.2): read from content\\r11\\TECH_PLAN_R11.tsv (rows of round 11, thread LB) every run; a
technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft
era, and one line "PROVISIONAL: <type>" is printed for it. Pattern: staging\\RD\\_work\\gen_rd.py.

Switch: USE_TRADITION - the capstone's free promotion PROMOTION_HZ_TRADITION_BEACON (batch NA writes the promotion).
"""
import io, json, os, re, statistics, sys

USE_TRADITION = True     # wanted; switched off automatically below while no staged / installed file defines the promotion

HERE = os.path.dirname(os.path.abspath(__file__))
LB = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(LB))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']    # "orbital building" of ROUND9_GUIDE 2
NEAR_EARTH = ['MAPCATEGORY_CISLUNAR']                              # as the live Oberth's Mirror (BX)
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
THREAD = 'BEACON'
BATCH = 'LB'


def read_tsv(p):
    if not os.path.isfile(p):
        return []
    lines = io.open(p, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


def era_key(e):
    e = (e or '').strip().upper()
    return 'C2C_ERA_GALACTIC' if e == 'STELLAR' else (e if e.startswith('C2C_ERA_') else 'C2C_ERA_' + e)


def provisional_cols():
    """era -> middle cost_col of the era's live enabled technologies (cost_columns.tsv for core / r7, the r8 plan)."""
    cc = dict((r['type'], int(r['cost_col'])) for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')))
    for r in read_tsv(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')):
        cc.setdefault(r['type'], int(r['cost_col']))
    by = {}
    for r in read_tsv(os.path.join(R11, 'research', 'save_techs.tsv')):
        if r.get('enabled') == '1' and r['Type'] in cc:
            by.setdefault(r['era'], []).append(cc[r['Type']])
    return dict((e, int(statistics.median_low(sorted(v)))) for e, v in by.items())


def plan_rows():
    """Type -> {name, era, cost_col, x, state, or, and, required_by} for the thread's `must` technologies.

    A technology with a round-11 row of thread LB in TECH_PLAN_R11.tsv takes the plan's values (state 'plan'); one
    without (the plan is still being built, or dropped it) keeps the draft row with a PROVISIONAL cost_col (state
    'draft'). A placed `spare` row of the thread joins the list and must then get texts and a building."""
    plan = dict((r['type'], r) for r in read_tsv(PLAN) if r.get('round') == '11' and r.get('thread') == BATCH)
    rows, provisional = {}, []
    prov = provisional_cols()
    for r in read_tsv(DRAFT):
        if r.get('batch') != BATCH:
            continue
        t = r['type']
        if t in plan:
            q = plan[t]
            rows[t] = dict(name=q['name'], era=era_key(q['era']), cost_col=int(q['cost_col']), x=float(q['x_new']),
                           state='plan', orp=q.get('or', ''), andp=q.get('and', ''), req=q.get('required_by', ''))
        elif r.get('priority') == 'must':
            e = era_key(r['era'])
            # draft order inside an era is kept by a small offset (the thread is listed in historical order)
            rows[t] = dict(name=r['name'], era=e, cost_col=prov[e], x=float(prov[e]) + 0.01 * len(rows), state='draft',
                           orp=r.get('from', ''), andp=r.get('also', ''), req=r.get('to', ''))
            provisional.append(t)
    src = 'plan' if not provisional else ('draft' if len(provisional) == len(rows) else 'plan + draft')
    return rows, provisional, src


PLAN_LB, PROVISIONAL, PLAN_SOURCE = plan_rows()


def tradition_known():
    """PROMOTION_HZ_TRADITION_BEACON is written by batch NA (guide 3.1); emit the block only once a file defines it."""
    want = '<Type>PROMOTION_HZ_TRADITION_%s</Type>' % THREAD
    for root in (os.path.join(HZ, 'staging', 'NA'), os.path.join(MOD, 'Assets', 'Modules', 'Horizons')):
        for d, _, fs in os.walk(root):
            for f in fs:
                if f.endswith('PromotionInfos.xml') and want in io.open(os.path.join(d, f), encoding='utf-8',
                                                                         errors='replace').read():
                    return True
    return False


TRADITION_KNOWN = tradition_known()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col, x1 / x2 / x6 (house rule)."""
    return COST_BASE[PLAN_LB[tech]['cost_col']] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (RD / CO pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                   # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def pop_gate(n):
    """the ONE-TIME big-city gate: population greater than n (PRIMER 4.1)"""
    return ('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])])


def terrain_gate(t):
    """PrereqOrTerrain = the city's vicinity, nested PrereqTerrain > TerrainType + bPrereqTerrain (PRIMER 4.1)"""
    return ('PrereqOrTerrain', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)])])


def culture_doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


SL, LO, AL, GD, LM, SS, OR = ('TECH_HZ_STREET_LIGHTING', 'TECH_HZ_LIGHTHOUSE_OPTICS', 'TECH_HZ_ARC_LIGHTING',
                              'TECH_HZ_GAS_DISCHARGE_LAMPS', 'TECH_HZ_LASER_MACHINING', 'TECH_HZ_SOLID_STATE_LIGHTING',
                              'TECH_HZ_ORBITAL_REFLECTORS')

LANTERNS = 'BUILDING_HZ_STREET_LANTERNS'
DEPOT = 'BUILDING_HZ_LIGHTHOUSE_DEPOT'
ARCST = 'BUILDING_HZ_ARC_LIGHT_STATION'
LEDST = 'BUILDING_HZ_LED_STREET_LIGHTING'
CONTROL = 'BUILDING_HZ_REFLECTOR_CONTROL_CENTER'

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[SL] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:3;FLAVOR_GOLD:3;FLAVOR_CULTURE:2', 'iHappiness:1',
    'Legend of the medal of Louis XIV for the cleaning and lighting of Paris, 1669 (Musee Carnavalet / BnF medal '
    'series; cited in the history of Paris street lighting) - an epigraph from a primary document; confirmed by the '
    'reviewer 2026-11-28 on fr.wikipedia (Eclairage public; La Reynie), which describes the medal (exergue '
    'M. DC. LXVIIII)',
    "For most of history a town after dark belonged to whoever dared to go out in it. People carried their own "
    "lanterns or hired boys with torches, and city ordinances asked householders at most to hang a light by the door "
    "on winter nights. In March 1667 Louis XIV created the office of lieutenant general of police for Paris and gave "
    "it to Gabriel Nicolas de La Reynie, and that same year La Reynie had glazed lanterns holding candles hung on cords "
    "above the streets, lit each evening through the winter and paid for by a tax on householders; a royal medal "
    "celebrated the safety and brightness of the city. Amsterdam followed in 1669 with the oil lamps of the painter Jan "
    "van der Heyden, which burned longer and smoked less, and in the 1680s London licensed Edmund Heming to set lamps "
    "before every tenth house on moonless nights. Lit streets made the evening a time for trade, visits and theatres, "
    "and helped keep order without soldiers.",
    '"Urbis securitas et nitor." - Legend of a medal of Louis XIV for the lighting of Paris, 1669 (the safety and '
    'the brightness of the city)',
    "Street Lighting brings Street Lanterns, which make a city safer and its evenings busier, and the Lanterns of La "
    "Reynie.",
    'A glazed black iron lantern with a candle inside, hanging from a rope across a dark cobbled street. Night blue, '
    'warm candle gold and black iron.')
TECHS[LO] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_SCIENCE:3;FLAVOR_GROWTH:1', 'iGlobalForeignTradeModifier:5',
    'Henry Wadsworth Longfellow, "The Lighthouse", in The Seaside and the Fireside (1849/1850), stanza 6 (text: '
    'Wikisource)',
    "A fire on a tower or a lamp behind glass sends most of its light up into the sky or down into the sea. "
    "Eighteenth-century engineers set polished reflectors behind oil lamps, and from 1784 the Argand lamp with its "
    "hollow round wick gave a brighter and steadier flame. The decisive step came from the physicist Augustin Fresnel, "
    "who in the early 1820s gave the French lighthouse commission a lens built of concentric rings of glass prisms, each bending "
    "the light toward the horizon, far thinner and lighter than a solid lens of the same power. The first was lit in "
    "the Cordouan lighthouse at the mouth of the Gironde in 1823. Lenses were soon made in graded orders, from the "
    "largest for the great coastal lights to small ones for harbour entrances, and turning lenses gave every light its "
    "own pattern of flashes, printed in the light lists so that a captain could tell one from another. Within a few "
    "decades France, Britain and the United States had relit their coasts with them, and ships could make a landfall "
    "by night with far less fear of the rocks.",
    '"Steadfast, serene, immovable, the same, year after year, through all the silent night burns on forevermore '
    'that quenchless flame..." - Henry Wadsworth Longfellow, The Lighthouse',
    "Lighthouse Optics brings the Lighthouse Depot, which makes the trade of a coastal city pay better, and the "
    "Cordouan Lighthouse; it also makes foreign trade more profitable.",
    'A tall beehive-shaped glass lens of stacked concentric prism rings, a bright lamp glowing at its centre. Crystal '
    'glass, brass and warm white light.')
TECHS[AL] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:3;FLAVOR_GROWTH:2', '',
    'Robert Louis Stevenson, "A Plea for Gas Lamps" (London magazine, 1878; collected in Virginibus Puerisque, 1881) '
    '(text: Wikisource)',
    "When an electric current jumps a small gap between two carbon rods it makes a light of dazzling white. Humphry "
    "Davy showed such an arc, fed by an enormous battery, at the Royal Institution in London early in the nineteenth "
    "century, but batteries were far too costly for everyday use. Dynamos changed that: in December 1858 an arc lamp "
    "driven by a magneto-electric machine was lit in the South Foreland lighthouse in Kent. In 1876 Pavel Yablochkov "
    "in Paris set the two carbons side by side in an electric candle that needed no clockwork, and his candles lit the "
    "Avenue de l'Opera in 1878. In April 1879 Charles Brush lit the Public Square of Cleveland with arc lamps fed from "
    "one dynamo, and towns across America and Europe followed. An arc lamp was far too bright for a room, and inventors "
    "set out to divide its light into small lamps for the home. Arc light kept the streets, factories, docks and "
    "searchlights, and the projectors of cinemas, for many decades.",
    '"A new sort of urban star now shines out nightly, horrible, unearthly, obnoxious to the human eye; a lamp for a '
    'nightmare!" - Robert Louis Stevenson, A Plea for Gas Lamps',
    "Arc Lighting brings the Arc Light Station, which lets a city's workshops run by night, the Moonlight Towers and "
    "the Lighthouse Board, the National Wonder of the Beacon.",
    'Two glowing carbon rods meeting point to point with a blinding white arc of light between them. Electric white, '
    'charcoal black and copper.')
TECHS[GD] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_CULTURE:3;FLAVOR_SCIENCE:2', '',
    'G. K. Chesterton, What I Saw in America (1922), chapter "A Meditation in Broadway" (text: Wikisource, '
    '"What I saw in America/A Meditation in Broadway", checked by the reviewer 2026-11-28)',
    "A gas sealed in a glass tube glows when a current passes through it, each gas with its own colour. Heinrich "
    "Geissler, a glassblower in Bonn, made such tubes for physicists from 1857, and in 1901 Peter Cooper Hewitt in New "
    "York made a mercury vapour lamp, bluish but efficient, that lit workshops and photographic studios. The French "
    "chemist Georges Claude, who drew neon and argon from liquefied air, showed red neon tubes at the Paris motor show "
    "in December 1910, and neon signs soon bent light into letters over the boulevards; in the 1920s they spread to "
    "the cities of America. Low-pressure sodium lamps, golden and very efficient, came to light "
    "roads, and fluorescent tubes, whose coating of phosphor turns ultraviolet into white light, went on sale in 1938 "
    "and soon lit offices, schools and factories. In December 1960 the first gas laser, a tube of helium and neon, was "
    "made to shine from the same kind of discharge.",
    '"What a glorious garden of wonders this would be, to any one who was lucky enough to be unable to read." - G. K. '
    'Chesterton, of the lights of Broadway, What I Saw in America',
    "Gas-Discharge Lamps bring the Neon Sign Works, which turns the lit evening street into gold and culture.",
    'A glowing red neon tube bent into a looping script-like swirl on a dark brick wall. Neon red, electric blue and '
    'night black.')
TECHS[LM] = (
    'ADVISOR_SCIENCE', 'FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:3', '',
    'Gordon Gould, "The LASER, Light Amplification by Stimulated Emission of Radiation", paper at the Ann Arbor '
    'Conference on Optical Pumping, June 1959 (title; the first published use of the word) - an epigraph from a primary '
    'document',
    "The first lasers of 1960 gave pulses of light too weak to cut much. In 1964 Kumar Patel at Bell Laboratories "
    "built a laser that used carbon dioxide gas and gave a continuous infrared beam of great power for its size, and "
    "within a few years lasers were drilling the tiny holes in diamond dies through which wire is drawn. In 1967 Peter "
    "Houldcroft and his colleagues in Cambridge, England, cut steel sheet with a carbon dioxide laser focused through "
    "a nozzle together with a jet of oxygen. A beam does not wear out like a tool, can be steered by mirrors and "
    "switched in an instant, and under the control of a computer it cuts, welds, drills, marks and hardens metal, "
    "plastics, cloth and glass. Laser welding came to car bodies and laser trimming to electronic parts. At the "
    "University of Texas at Austin Carl Deckard and Joseph Beaman began in the 1980s to fuse powder layer by layer "
    "with a laser beam, one of the roots of building parts by adding material instead of cutting it away.",
    '"The LASER, Light Amplification by Stimulated Emission of Radiation." - Gordon Gould, title of a paper, 1959',
    "Laser Machining brings the Laser Cutting Shop, which raises a powered city's production.",
    'A thin bright red-orange laser beam cutting a glowing line of sparks through a steel plate. Steel grey, laser red '
    'and orange sparks.')
TECHS[SS] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:3;FLAVOR_SCIENCE:3;FLAVOR_GOLD:2', '',
    'Nobel Prize in Physics 2014, prize motivation (nobelprize.org) - an epigraph from a primary document',
    "Some crystals give off light when a current passes through them, with no hot filament at all. In 1962 Nick "
    "Holonyak, working for General Electric at Syracuse in New York, made the first light-emitting diode that shone in "
    "visible red, and red and green diodes were soon glowing in calculators, watches and indicator lights. Blue eluded "
    "everyone, because the crystal that could make it, gallium nitride, could not be grown well enough. Isamu Akasaki "
    "and Hiroshi Amano at Nagoya made gallium nitride that conducted as it had to in 1989, and in 1993 Shuji Nakamura in "
    "Tokushima made bright blue diodes; the three shared the Nobel Prize in Physics in 2014. Covered with a yellow "
    "phosphor, a blue diode gives white light. Such lamps use a fraction of the power of a filament bulb and last for "
    "years, and in the decades after 2000 cities changed their street lamps and households their bulbs. Diodes tuned "
    "to the red and blue that leaves absorb let salad and herbs grow indoors under artificial light alone.",
    '"For the invention of efficient blue light-emitting diodes which has enabled bright and energy-saving white light '
    'sources." - Nobel Prize in Physics, 2014',
    "Solid-State Lighting brings LED Street Lighting, which makes a powered city safer and cheaper to run.",
    'A tiny glowing blue light-emitting diode with two wire legs, shining a cone of white light. Deep blue, white and '
    'silver.')
TECHS[OR] = (
    'ADVISOR_SCIENCE', 'FLAVOR_GROWTH:4;FLAVOR_SCIENCE:3;FLAVOR_GOLD:2', '',
    'Genesis 1:16, King James Version (1611)',
    "Sunlight in space is free and unfiltered, and a mirror in orbit can send it where it is wanted. Hermann Oberth "
    "proposed great mirrors in orbit in 1923. In the 1970s the German-American engineer Krafft Ehricke worked the idea "
    "into a family of proposals: the Soletta, to lengthen the day over farms, and the Lunetta, to give towns and "
    "countryside a soft light at night. On 4 February 1993 Russian controllers unfolded Znamya 2, a mirror 20 metres "
    "across, from a cargo ship docked at the station Mir, and its spot of light, a few kilometres wide, swept across "
    "Europe; a larger successor failed to unfold in 1999. On the ground, mirrors on mountain slopes have sent winter sunlight into "
    "shadowed valley villages, at Viganella in Italy from 2006 and at Rjukan in Norway from 2013. Astronomers object that "
    "a sky lit by mirrors would hide the stars. Planners of new worlds still count on mirrors in orbit: to warm the "
    "poles of Mars, to lengthen the day of a cold moon, or to give a habitat its own dawn.",
    '"And God made two great lights; the greater light to rule the day, and the lesser light to rule the night: he made '
    'the stars also." - Genesis 1:16',
    "Orbital Reflectors bring the Lunetta, the Habitat Grow-Light Decks and the Reflector Control Center for orbital "
    "cities.",
    'A large round thin-film mirror unfolded in orbit above the night side of the Earth, a soft beam of light falling '
    'on a city below. Silver, deep blue and warm gold.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Street Lighting (Renaissance)
B(key='HZ_STREET_LANTERNS', kind='REG', name='Street Lanterns', tech=SL, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceModifiers', commerce(5))], props=[('CRIME', -6)],
  flav=[('GROWTH', 2), ('GOLD', 2)],
  summary='+1 happiness, +5 percent gold, -6 crime per turn',
  pedia="The first public street lamps were simple things: a glazed box holding a candle or a small oil lamp, hung on "
        "an iron bracket or on a cord stretched across the street so that it swung above the middle of the road. Each "
        "had to be filled, trimmed and lit at dusk, by lamplighters with a ladder or by householders whose turn it "
        "was. They gave little light by later standards, but enough to see a face, a doorway or a hole in the road, "
        "and they changed what a town was at night: shops and coffee houses stayed open, people went visiting after "
        "dark, and the watch could see whom it met. Cities paid for them with a lighting rate and punished anyone who "
        "broke a lamp.",
  strategy="Lanterns over the street make this city a little happier and safer and its evening trade richer. Several "
           "are needed for the Lighthouse Board.",
  icon='A black iron street lantern with glass panes on a wall bracket, a candle burning inside, over a cobbled lane at '
       'night. Night blue, candle gold and black iron.',
  splash=None)

B(key='HZ_LANTERNS_OF_LA_REYNIE', kind='WW', name='Lanterns of La Reynie', tech=SL, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[pop_gate(6), ('PrereqInCityBuildings', blist([LANTERNS]))],
  # review: 2.51 -> 1.60 x the Renaissance median (DECISIONS_R11 10, LB: toward 1.6): own happiness 2 -> 0, gold
  # 3 -> 0, Great Detective points 2 -> 1, crime -20 -> -10; the signature line (every Street Lanterns +1 happiness) stays
  eff=[('CommerceChanges', commerce(0, 0, 4))] + culture_doubling() +
      [('BuildingHappinessChanges', bhappy([(LANTERNS, 1)]))],
  gp=('UNIT_GREAT_DETECTIVE', 1), props=[('CRIME', -10), ('TOURISM', 3)], flav=[('CULTURE', 4), ('GROWTH', 4)],
  nuke=True,
  summary='+4 culture (doubles), every Street Lanterns +1 happiness (player-wide), -10 crime, '
          'Great Detective points; needs pop 7 and Street Lanterns',
  pedia="Gabriel Nicolas de La Reynie, a magistrate from Limoges, became the first lieutenant general of police of "
        "Paris in 1667 and held the office for thirty years. Police then meant the whole good order of a city - its "
        "streets, markets, cleaning, fires and lights - and La Reynie began with the dark. From that year lanterns "
        "with candles were hung over the streets of Paris at regular distances, lit at nightfall through the winter "
        "and paid for by a tax on householders. Together with the cleaning of the streets and a stronger watch they "
        "made Paris admired by travellers, and a medal of the king celebrated the safety and the brightness of the "
        "city. In the following century oil lamps with reflectors took the place of the candles.",
  strategy="The lanterns of Paris make this city safer and richer in culture, bring Great Detectives, and make "
           "every Street Lanterns you own a source of happiness. It needs Street Lanterns.",
  icon='A row of glazed candle lanterns hanging on ropes above a narrow Paris street of tall stone houses at dusk. '
       'Warm gold, slate blue and pale stone.',
  splash='Paris in the winter of 1667: a narrow street of tall stone houses at nightfall, a row of glazed lanterns '
         'swinging on ropes high above the middle of the street; a townsman on a ladder lights the nearest candle, '
         'a carriage and walkers pass below, and a mounted officer of the watch looks on. Deep blue dusk, warm '
         'candlelight, pale stone and dark cloaks.')

# ------------------------------------------------------------------ Lighthouse Optics (Industrial)
B(key='HZ_LIGHTHOUSE_DEPOT', kind='REG', name='Lighthouse Depot', tech=LO, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('bWater', 1)],
  eff=[('CommerceChanges', commerce(0, 2)), ('iTradeRouteModifier', 10)], props=[],
  flav=[('GOLD', 3), ('SCIENCE', 1)],
  summary='coastal: +10 percent trade route yield, +2 research',
  pedia="When a nation lit its coasts it needed somewhere to keep the lights. A lighthouse depot was the shore base of "
        "a lighthouse district: a quay for the tenders that carried oil, lenses, buoys, supplies and keepers to the "
        "stations, storehouses for lamps, wicks and spare parts, workshops where lenses were cleaned, mounted and "
        "tested, and offices where engineers kept the records of every light. The United States Lighthouse Board ran "
        "its general depot on Staten Island in the harbour of New York from the 1860s. Every merchant ship that came "
        "into port by night depended on work done in such yards.",
  strategy="The shore base of the coastal lights makes this city's trade routes pay better and adds a little research. "
           "It needs a coastal city, and several are needed for the Lighthouse Board.",
  icon='A brick waterfront storehouse with a small lighthouse tender moored at its quay and a row of red buoys on the '
       'pier. Brick red, sea green and white.',
  splash=None)

B(key='HZ_CORDOUAN_LIGHTHOUSE', kind='WW', name='Cordouan Lighthouse', tech=LO, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('bWater', 1), pop_gate(7), ('PrereqInCityBuildings', blist([DEPOT]))],
  eff=[('CommerceChanges', commerce(0, 0, 5))] + culture_doubling() +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_LIGHTHOUSE', (1,)), ('BUILDING_OCEAN_ADMINISTRATION', (1,)),
                                               (DEPOT, (0, 1))]))],
  # review: 2.70 -> 1.52 x the Renaissance median (brief: about 1.6 at most): the building lines halved, GE points 2 -> 1
  gp=('UNIT_GREAT_ENGINEER', 1), props=[('TOURISM', 4)], flav=[('CULTURE', 4), ('GOLD', 4)], nuke=True,
  summary='+5 culture (doubles); every Lighthouse and Ocean Administration +1 gold, every Lighthouse Depot +1 '
          'research (player-wide); Great Engineer points; coastal, needs pop 8 and a Lighthouse Depot',
  pedia="On a rock at the mouth of the Gironde, the way to Bordeaux, the architect Louis de Foix began a new "
        "lighthouse for King Henry III in 1584; the light was first lit in 1611, after his death. Cordouan was built as a monument as much as "
        "a light, with royal apartments and a chapel inside its tower, and it was called the king of lighthouses. "
        "In the 1780s the engineer Joseph Teulere raised its tower by some twenty metres and gave it "
        "a turning light. In 1823 the first lens of Augustin Fresnel was lit at its top, and Cordouan became the model for the "
        "lighting of the coasts of France and much of the world. Still a working light, it was inscribed as a World "
        "Heritage Site in 2021.",
  strategy="The king of lighthouses brings lasting culture and Great Engineers, and with its lens every Lighthouse, "
           "Ocean Administration and Lighthouse Depot you own earns more. It needs a coastal city and a Lighthouse "
           "Depot.",
  icon='A tall ornate white stone lighthouse tower in Renaissance style, with tiers of columns, rising from a rock '
       'in the sea. White stone, sea blue and gold light.',
  splash='The mouth of the Gironde at dusk in 1823: the tall, richly carved white tower of Cordouan rises from its rock '
         'island ringed by surf, its tiers of columns and balustrades lit by the setting sun, while at the top the '
         'new glass lens shines its first beam out over the Atlantic; a sailing ship passes safely into the estuary. '
         'Pale stone, deep blue sea, orange sky and a white beam.')

# ------------------------------------------------------------------ Arc Lighting (Industrial)
B(key='HZ_ARC_LIGHT_STATION', kind='REG', name='Arc Light Station', tech=AL, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldModifiers', yields(0, 5))], props=[('CRIME', -8)],
  flav=[('PRODUCTION', 3), ('GROWTH', 1)],
  summary='+5 percent production, -8 crime per turn',
  pedia="An arc lamp needed a strong current, and the first electric lighting companies were built around it. A "
        "central station housed steam engines and dynamos, each driving a long circuit that ran through the streets to "
        "dozens of arc lamps on posts and towers. The carbons burned away in a night or two and had to be renewed by "
        "trimmers who climbed to every lamp. Arc light was harsh, bluish and very bright, and it found its first "
        "customers wherever much light was needed at once: squares and main streets, mills and foundries working night "
        "shifts, railway yards, docks and building sites. From about 1880 such stations spread through the cities of "
        "America and Europe, and many grew into the first electric power companies.",
  strategy="Arc lamps let this city's mills and yards work through the night and make its streets safer. Several are "
           "needed for the Lighthouse Board.",
  icon='A brick power house with a tall chimney and a lattice iron pole beside it topped by a glowing arc lamp. Brick '
       'red, iron black and electric white.',
  splash=None)

B(key='HZ_MOONLIGHT_TOWERS', kind='WW', name='Moonlight Towers', tech=AL, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[pop_gate(9), ('PrereqInCityBuildings', blist([ARCST]))],
  eff=[('CommerceChanges', commerce(0, 0, 4))] + culture_doubling() +
      [('iHappiness', 2), ('YieldModifiers', yields(0, 8)),
       ('BuildingHappinessChanges', bhappy([(ARCST, 1)]))],
  # review: 1.83 -> 1.57 x the Industrial median (ruling: toward 1.6): happiness 3 -> 2, production 10 -> 8, crime -25 -> -15
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('CRIME', -15), ('TOURISM', 3)], flav=[('GROWTH', 4), ('PRODUCTION', 3)],
  nuke=True,
  summary='+4 culture (doubles), +2 happiness, +8 percent production, every Arc Light Station +1 happiness '
          '(player-wide), -15 crime, Great Engineer points; needs pop 10 and an Arc Light Station',
  pedia="In the 1880s and 1890s several American cities chose to light themselves from above: slender iron towers "
        "carrying a crown of arc lamps high over the rooftops, so that whole districts lay in an artificial moonlight. "
        "Detroit lit much of itself that way in the 1880s. Austin, Texas, bought thirty-one towers in 1894 and lit "
        "them in May 1895; each stands about 50 metres tall. Lamps at street level replaced such towers everywhere "
        "else, but Austin kept its own, fitted them with newer lamps, restored them in the 1990s and lights them still. "
        "About half of them survive, the last moonlight towers in the world, and every December one of them carries the "
        "city's great tree of Christmas lights.",
  strategy="Towers of artificial moonlight make this city happier, safer and busier by night, bring Great Engineers "
           "and lasting culture, and make every Arc Light Station you own a source of happiness. It needs an Arc "
           "Light Station.",
  icon='A very tall slender iron lattice tower with a ring of glowing arc lamps at its top, above low rooftops at '
       'night. Iron grey, electric white and night blue.',
  splash='Austin, Texas, on a night in 1895: a slender iron lattice tower rises high above the low roofs of a frontier '
         'capital, a crown of arc lamps at its top bathing the dusty streets, a horse tram, a church and the domed '
         'capitol in pale artificial moonlight while people stroll below. Deep blue night, silver-white light and warm '
         'windows.')

# the capstone's Type is fixed by the guide (3.1): BUILDING_HZ_CAPSTONE_BEACON; the display name is ours
B(key='HZ_CAPSTONE_BEACON', kind='NW', name='Lighthouse Board', tech=AL, adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 0, 1),
  # review: coastal (bWater, DECISIONS_R11 19: its tradition is for ships), the stated 3 + 2 + 2 also on a Giant map
  # (bForceNoPrereqScaling, decision 13), and trimmed to the capstone rule EXACTLY - tools/capstone_plan.py's model:
  # 1.5 x (own iCost + prerequisite WONDERS; here none) x Industrial 5.63 / 1000 = 14.69 (was 56.2)
  gates=[('bWater', 1), ('PrereqAmountBuildings', amount([(LANTERNS, 3), (DEPOT, 2), (ARCST, 2)])),
         ('bForceNoPrereqScaling', 1)],
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 3 x 580 + 2 x 580 + 2 x 870 = 6380; target 1.5 x 6380
  # x 5.63 / 1000 = 53.9; Street Lanterns +1 -> +3, Lighthouse Depot and Arc Light Station +1 -> +4 gold: value 53.6
  eff=[('CommerceChanges', commerce(1)),
       ('GlobalBuildingExtraCommerces', gbec([(LANTERNS, (3,)), (DEPOT, (4,)), (ARCST, (4,))]))],
  gp=None, props=[], flav=[('GOLD', 5), ('SCIENCE', 3)], nuke=False,
  tradition=True,
  summary='capstone: every Street Lanterns +3, Lighthouse Depot and Arc Light Station +4 gold; +1 gold, the Beacon\'s '
          'tradition for ships trained here; coastal; needs 3 Street Lanterns, 2 Lighthouse Depots and 2 Arc Light '
          'Stations',
  pedia="In 1852 Congress placed the lighthouses of the United States under a board of naval officers, army engineers "
        "and men of science, after an inquiry had found the American lights dim, badly kept and far behind those of "
        "Europe. The Lighthouse Board fitted Fresnel lenses along every coast, built new towers on reefs and capes, "
        "divided the coasts into districts and gave them depots and tenders. Its scientists, among them Joseph Henry, "
        "tested lamp oils and fog signals. From 1886 until the turn of the century the board even kept the Statue of "
        "Liberty as a lighthouse, its torch lit by electric lamps. In 1910 a more civilian lighthouse service replaced "
        "the board, and in 1939 the service was joined to the Coast Guard.",
  strategy="The National Wonder of the Beacon: every Street Lanterns, Lighthouse Depot and Arc Light Station you own "
           "earns more, and ships trained here carry the Beacon's tradition. It needs a coastal city and several "
           "Street Lanterns, Lighthouse Depots and Arc Light Stations.",
  icon='A round seal-like emblem of a white lighthouse with rays of light over waves, framed by a ring of rope. Navy '
       'blue, white and brass gold.',
  splash='Staten Island in the 1880s: officers and engineers of the Lighthouse Board in dark frock coats inspect a '
         'huge glass lens of prism rings on the quay of their depot, a small black-hulled lighthouse tender moored '
         'alongside, and across the harbour the new Statue of Liberty holds up her lit torch in the evening. Grey '
         'water, brass and glass, warm lamplight and a pale sky.')

# ------------------------------------------------------------------ Gas-Discharge Lamps (Atomic)
B(key='HZ_NEON_SIGN_WORKS', kind='REG', name='Neon Sign Works', tech=GD, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('bPrereqPower', 1)],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(4, 0, 3))], props=[('TOURISM', 3)],
  flav=[('GOLD', 3), ('CULTURE', 2)],
  summary='+1 happiness, +4 gold, +3 culture, +3 tourism per turn; needs power',
  pedia="A neon sign begins at the bench of a glass bender, who softens a straight glass tube over a ribbon of gas "
        "flame and bends it, letter by letter, to the lines of a paper pattern laid on the table. Electrodes are sealed "
        "into the ends, the tube is pumped empty, heated to drive out impurities and filled with a little neon for red "
        "or argon and a drop of mercury for blue, and coated or coloured glass gives the other colours. A transformer "
        "raises the current to the thousands of volts the tube needs. From the 1920s to the 1960s neon workshops lit the "
        "shop fronts, cinemas, diners and hotels of cities around the world, and their glowing lines became the colour "
        "of the night street.",
  strategy="Glowing signs over the shops make this city happier and richer in gold and culture and draw visitors. It "
           "needs power.",
  icon='A glass bender\'s workbench with a glowing pink and blue neon tube shaped into a looping sign. Neon pink, '
       'electric blue and dark wood.',
  splash=None)

# ------------------------------------------------------------------ Laser Machining (Atomic)
B(key='HZ_LASER_CUTTING_SHOP', kind='REG', name='Laser Cutting Shop', tech=LM, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('bPrereqPower', 1)],
  eff=[('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(0, 2))], props=[],
  flav=[('PRODUCTION', 5), ('SCIENCE', 1)],
  summary='+10 percent production, +2 research; needs power',
  pedia="A laser cutter focuses an infrared beam to a spot a fraction of a millimetre wide and moves it, under the "
        "control of a computer, along the outline of a part, while a jet of gas blows the molten metal out of the cut. "
        "From the 1970s such machines came into sheet-metal shops. They needed no new tool for each shape, so that one "
        "part or a run of thousands could be cut straight from a drawing; they cut steel plate, plywood for the dies "
        "of packaging makers, cloth for clothing and thin metal stencils for electronics. The same beams weld, drill "
        "and engrave, and the job shop with a laser became a supplier to every other industry.",
  strategy="Computer-guided laser cutters raise this city's production and add a little research. It needs power.",
  icon='A large flatbed laser cutting machine with a bright point of light tracing a shape in a steel sheet. Steel '
       'grey, safety yellow and laser red.',
  splash=None)

# ------------------------------------------------------------------ Solid-State Lighting (Information)
B(key='HZ_LED_STREET_LIGHTING', kind='REG', name='LED Street Lighting', tech=SS, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('bPrereqPower', 1)],
  eff=[('iHappiness', 1), ('iMaintenanceModifier', -5)], props=[('CRIME', -12)],
  flav=[('GROWTH', 2), ('GOLD', 2)],
  summary='+1 happiness, -5 percent maintenance, -12 crime per turn; needs power',
  pedia="From the late 2000s cities began to replace the orange sodium lamps of their streets with white "
        "light-emitting diodes. LED street lamps use far less electricity and last many years longer, and because each "
        "is a small electronic device they can be dimmed in the small hours, brightened when someone passes or "
        "reported by radio when they fail. Their optics throw the light down onto the road rather than up into the "
        "sky. They also began a debate: the blue-rich white of the first LED lamps was harsher than the old glow, and "
        "doctors and astronomers asked for warmer colours and lower levels. For the first time the street at night "
        "became something a city could design and tune.",
  strategy="Efficient white street lamps make this city safer and a little happier and cut its upkeep. It needs power.",
  icon='A slim modern street lamp head with rows of tiny bright LEDs casting clean white light on a road at night. '
       'Graphite grey, white light and night blue.',
  splash=None)

# ------------------------------------------------------------------ Orbital Reflectors (Transhuman; orbital and near-Earth)
B(key='HZ_HABITAT_GROW_LIGHT_DECKS', kind='REG', name='Habitat Grow-Light Decks', tech=OR, adv='ADVISOR_GROWTH',
  cats=ORBITAL, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 8))], props=[],
  flav=[('GROWTH', 5), ('SCIENCE', 1)],
  summary='orbital cities: +3 health, +8 research',
  pedia="In a habitat every crop grows under lamps or steered sunlight, and the lamps are light-emitting diodes tuned "
        "to the red and blue that leaves absorb. The Veggie chamber of the International Space Station, "
        "built in Madison, Wisconsin, lights its plants with red, blue and green diodes, and on 10 August 2015 its "
        "crew ate red romaine lettuce grown in it. Grow-light decks stack shallow trays of "
        "salad, herbs and dwarf crops under LED panels, and their pink glow shows in every window of the farm ring. "
        "They give fresh food, cleaner air and a green place to work.",
  strategy="Decks of crops under tuned lamps keep an orbital city healthy and add research. Space buildings cannot be bought with gold.",
  icon='Stacked shelves of green lettuce under glowing magenta LED panels inside a curved habitat ring. Fresh green, '
       'magenta pink and white.',
  splash=None)

B(key='HZ_REFLECTOR_CONTROL_CENTER', kind='REG', name='Reflector Control Center', tech=OR, adv='ADVISOR_ECONOMY',
  cats=ORBITAL, sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(24, 12))], props=[],
  flav=[('GOLD', 4), ('SCIENCE', 2)],
  summary='orbital cities: +1 happiness, +24 gold, +12 research',
  pedia="A field of thin-film mirrors is useless unless every mirror points the right way. A reflector control center "
        "tracks thousands of reflectors in orbit, corrects their slow drift and the gentle push of sunlight on them, "
        "and turns them toward the place that has paid for the light - a city on the night side, a polar farm in "
        "winter, a crater base in shadow - and away again before the light falls where it is not wanted. Znamya 2 was "
        "steered from a cargo ship docked at the station Mir in 1993; a control center does the same work on the "
        "scale of an industry, and is an extrapolation.",
  strategy="Selling steered sunlight by the hour makes an orbital city rich and adds research. Space buildings cannot "
           "be bought with gold.",
  icon='A control room with a curved window over a field of glittering orbital mirrors, screens showing beams aimed '
       'at a dark planet. Silver, deep blue and amber.',
  splash=None)

B(key='HZ_LUNETTA', kind='WW', name='Lunetta', tech=OR, adv='ADVISOR_ECONOMY', cats=NEAR_EARTH,
  pre=[terrain_gate('TERRAIN_CISLUNAR_SPACE')],
  sizes=(2, 0, 1, 3), gates=[pop_gate(25)],
  eff=[('iHappiness', 3), ('iHealth', 1), ('CommerceChanges', commerce(100, 0, 85)),     # review: 70 / 55 -> 100 / 85 (floor)
       ('GlobalBuildingExtraCommerces', gbec([(LEDST, (3, 1, 1)), (LANTERNS, (2, 0, 1)), (CONTROL, (3, 2))]))],
  props=[('TOURISM', 15)], flav=[('GOLD', 6), ('CULTURE', 4)], nuke=True,
  summary='near-Earth: +3 happiness, +1 health, +100 gold, +85 culture; every LED Street Lighting +3 gold +1 research +1 culture, every '
          'Street Lanterns +2 gold +1 culture, every Reflector Control Center +3 gold +2 research (player-wide); '
          'needs pop 26',
  pedia="In the 1970s Krafft Ehricke, a German-born rocket engineer who had worked at Peenemuende and then on the "
        "American Centaur upper stage, proposed to light the Earth's night from orbit. His Lunetta was a set of large "
        "mirrors that would reflect a low, even light onto chosen towns and countryside after dark, so that streets, "
        "harbours and farms could work through the night without burning fuel for light; a sister proposal, "
        "the Soletta, would lengthen the day over crops. In 1993 the Russian experiment Znamya 2 showed that a mirror "
        "in orbit can put a spot of light on the ground. The Lunetta at full size is the extrapolation: a fleet of "
        "mirrors kept by a near-Earth habitat that sells moonlight to the cities below by the hour.",
  strategy="Mirrors that light the Earth's cities by night make this near-Earth city rich and famous, and every "
           "lit street and reflector control center you own earns more. It needs a large near-Earth city.",
  icon='A ring of large silver mirrors in orbit above the night side of the Earth, beams of soft light falling on '
       'glowing coastal cities. Silver, deep night blue and warm gold.',
  splash='The night side of the Earth seen from high orbit: a great ring of thin silver mirrors catches the Sun beyond '
         'the planet\'s edge and throws broad, soft beams down onto a coastline, where a city and its harbour glow as '
         'if under several full moons; a small habitat with a control tower floats in the foreground. Deep blue night, '
         'silver mirrors and pools of warm light.')

# ---------------------------------------------------------------- units: none (notes_LB.md, "Units")
UNITS = []

# ---------------------------------------------------------------- re-home proposals
# rehome_check.py does not know round-11 technologies yet: verdicts by hand (DECISIONS_R11 3; R8 acceptance
# -15 <= d <= +9 on the new grid; the draft's from / to give the window of the new technology's column).
REHOME = [
    ('BUILDING_MARTIAN_ORBITAL_MIRROR_ARRAY', 'building', 'TECH_PHOTONIC_SATELLITES', OR,
     'An array of orbital mirrors that heats Mars: the subject of Orbital Reflectors. Core Type (Pepper2000 module '
     'P2K_CIV4BuildingInfos.xml): merge entry (Type + PrereqTech). VERDICT (manual): SAFE-LATER - the draft hangs '
     'Orbital Reflectors from Photonic Satellites (new grid 159) and has it required by Planetary Terraforming (171), so '
     'd = +1 to +11; accept only if the plan gives d <= +9. Dependants: BUILDING_TERRAFORMED_MARS needs one '
     '(PrereqAmountBuildings) and sits on Planetary Terraforming (171), still after Orbital Reflectors; '
     'BUILDING_MARTIAN_MATERIAL_SUPPLY names it in BuildingProductionModifiers (a bonus, not a gate). Player and AIs '
     'are far from column 159.'),
]

# ---------------------------------------------------------------- great people names (all dead; none in the game)
GP = [
    ('UNIT_SCIENTIST', 'Augustin Fresnel', 'French physicist and engineer, 1788-1827; the stepped lighthouse lens (1822), first lit at Cordouan'),
    ('UNIT_GREAT_ENGINEER', 'Aime Argand', 'Genevan physicist and chemist, 1750-1803; the Argand lamp with a hollow round wick (English patent 1784)'),
    ('UNIT_GREAT_ENGINEER', 'Louis de Foix', 'French architect and engineer, about 1530 - about 1604; began the Cordouan lighthouse (1584)'),
    ('UNIT_GREAT_ENGINEER', 'Thomas Stevenson', 'Scottish lighthouse engineer, 1818-1887; designed lights and lenses for the Northern Lighthouse Board'),
    ('UNIT_GREAT_ENGINEER', 'Pavel Yablochkov', 'Russian electrical engineer, 1847-1894; the electric candle (1876) that lit the Avenue de l\'Opera'),
    ('UNIT_GREAT_ENGINEER', 'Charles F. Brush', 'American engineer, 1849-1929; arc lamps and dynamos, Cleveland Public Square (1879)'),
    ('UNIT_SCIENTIST', 'Heinrich Geissler', 'German glassblower and physicist, 1814-1879; gas-discharge tubes (1857)'),
    ('UNIT_GREAT_ENGINEER', 'Peter Cooper Hewitt', 'American engineer, 1861-1921; the mercury vapour lamp (1901)'),
    ('UNIT_SCIENTIST', 'Georges Claude', 'French chemist and inventor, 1870-1960; neon lighting tubes shown in Paris (1910)'),
    ('UNIT_SCIENTIST', 'Theodore Maiman', 'American physicist, 1927-2007; built the first working laser (ruby, May 1960)'),
    ('UNIT_SCIENTIST', 'Nick Holonyak', 'American engineer, 1928-2022; the first visible-light LED (1962)'),
    ('UNIT_SCIENTIST', 'Isamu Akasaki', 'Japanese physicist, 1929-2021; gallium nitride blue LEDs, Nobel Prize in Physics 2014'),
]

HINTS = [
    "The Lighthouse Board, the Beacon's capstone, needs Street Lanterns, Lighthouse Depots and Arc Light Stations in "
    "your realm and makes every one of them pay; ships trained in its city carry the Beacon's tradition.",
    "Most lighting buildings of the Beacon fight crime: Street Lanterns, Arc Light Stations and LED Street Lighting "
    "make a big city safer at night, and the Lunetta pays for every lit street you own.",
]


# ====================================================================================== EMIT
def esc(s):
    assert not re.search(r'[<>%]', s), s
    s.encode('ascii')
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
    return e.get('cats', EARTH) != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = is_space(e)
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if USE_TRADITION and TRADITION_KNOWN and e.get('tradition'):
        # schema order: FreePromoTypes immediately before MapCategoryTypes (ROUND8_GUIDE 4.3)
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + THREAD)])])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', EARTH)]))
    L += e.get('pre', [])        # PrereqOrTerrain right after MapCategoryTypes, as the live Oberth's Mirror
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if space else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 20 if (space and e['kind'] == 'WW') else {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if space else 75))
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


def tech_order():
    return sorted(PLAN_LB, key=lambda x: PLAN_LB[x]['x'])


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_LB[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_LB if t not in TECHS] + [t for t in TECHS if t not in PLAN_LB]
    if missing:
        sys.exit('techs not matching the plan (%s): %s - move the content of a dropped technology to its neighbour'
                 % (PLAN_SOURCE, missing))
    if USE_TRADITION and not TRADITION_KNOWN:
        print('TRADITION PENDING: PROMOTION_HZ_TRADITION_%s is not defined yet (batch NA); the capstone carries no '
              'FreePromoTypes block until it is - re-run this generator after NA is staged' % THREAD)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, PLAN_LB[t]['cost_col'],
                                                                                    PLAN_LB[t]['era']))
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch LB (round 11 "Grandeur", thread "the Beacon"): artificial light - %d ordinary '
           'buildings (%d of them for orbital cities), %d World Wonders, %d National Wonder. Generated by '
           'HorizonsDev/staging/LB/_work/gen_lb.py -->' % (n['REG'], sum(1 for e in SPEC if is_space(e) and e['kind'] == 'REG'),
                                                         n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(LB, 'Modules', 'Horizons', 'Horizons_LB_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(LB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LB_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(LB, 'techs_LB.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_LB[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(LB, 'art_LB.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(LB, 'rehome_LB.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(LB, 'gp_names_LB.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(LB, 'hints_LB.json'), json.dumps(HINTS, indent=2) + '\n')

    print('plan source: %s; written: %d buildings (%s), %d units, %d text entries, %d art rows, %d re-homes, %d great-'
          'people names, %d hints; USE_TRADITION=%s'
          % (PLAN_SOURCE, len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(UNITS), len(text_entries()),
             len(art) - 1, len(REHOME), len(GP), len(HINTS), USE_TRADITION))
    for e in SPEC:
        print('  %-3s %-32s %-30s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
