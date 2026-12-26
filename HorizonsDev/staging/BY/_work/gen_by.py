# -*- coding: ascii -*-
"""Generator for Horizons batch BY (round 9 "Firmament", Wonders II): 18 World Wonders of the Transhuman era for
orbital cities.

    python gen_by.py

ONE table (B below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_BY_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_BY_CIV4GameText.xml
  art_BY.tsv                     (an icon and a splash per wonder)
  _work\\table_by.md             (the table of what the batch holds; notes_BY.md is written by hand)
Edit here and re-run; never hand-edit the generated files.

Costs: the mod's cost table (cost_levels_r8.tsv, rule_WW) at the technology's cost_col (TECH_DEPTH_R9.tsv), exactly;
a megastructure (mega=1.25 or 1.5) may cost up to 1.5 times that, rounded DOWN to a number ending in 55.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BY = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BY))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402  (read-only helpers: tech depth table, cost table)

DEPTH = hz_r9.load_depth()
COSTS = hz_r9.load_cost_levels()

BOTH = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
CIS = ['MAPCATEGORY_CISLUNAR']
DEEP = ['MAPCATEGORY_SOLAR_SYSTEM']


def cost_of(tech, mega=1.0):
    base = COSTS[int(DEPTH[tech]['cost_col'])]['WW']
    if mega == 1.0:
        return base
    cap = int(base * mega)
    return (cap - 55) // 100 * 100 + 55


# ------------------------------------------------------------------ the table
# keys: key (Type without BUILDING_), name, tech, cats, kind ('S' structure / 'I' institution or event),
# real (True: a real proposal or real history, pedia 90-160 words; False: an extrapolation, 60-110 words), mega,
# adv, sound, flav [(FLAVOR without prefix, n)], effects:
#   y=(food, production, commerce)  c=(gold, research, culture, espionage)  cpp=per-citizen commerce (hundredths)
#   cmod=CommerceModifiers  gcmod=GlobalCommerceModifiers  hap, hea, trade, defense, bombard, milprod,
#   gpmod=iGreatPeopleRateModifier  maint=iMaintenanceModifier
#   specs=[(SPECIALIST_, n)]  gp=(UNIT_, n)  props=[(PROPERTY_, n)]  gbec=[(BUILDING_, (g, r, c, e))]
#   gates: incity=[...], terrain=[...], feature=[...], pop=N (one-time: more than N citizens while it is built)
# summary = the one-line effect for the notes table; pedia, strategy; icon, splash = art briefs
B = []


def W(**k):
    B.append(k)


W(key='HZ_RUBBLE_PILE_CYLINDER', name='The Rubble-Pile Cylinder', tech='TECH_DEEP_SPACE_COLONIES', cats=DEEP, kind='S',
  real=True, mega=1.25, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', flav=[('PRODUCTION', 8), ('GROWTH', 4)],
  feature=['FEATURE_ASTEROIDS'], y=(0, 50, 0), c=(0, 0, 20, 0), hap=2, hea=2, specs=[('SPECIALIST_ENGINEER', 2)],
  summary='+50 production, +20 culture, +2 happiness, +2 health, 2 engineer slots; needs an asteroid field in reach',
  pedia="Many small asteroids are not solid rock but rubble piles, heaps of boulders and gravel held together by "
        "their own feeble gravity; the probe OSIRIS-REx found Bennu to be one. In January 2022 Peter Miklavcic, "
        "Adam Frank and colleagues at the University of Rochester asked whether such a body could be made into a "
        "home. Spun fast enough for gravity, a rubble pile flies apart, and they found that a hollowed asteroid "
        "would not survive the spin either. Their answer was to wrap the asteroid in a bag of strong fibre, such "
        "as carbon nanofibre, and let the rubble spread outward against it: an asteroid a few hundred metres across "
        "becomes a cylinder kilometres wide whose own loose stone, a couple of metres deep, shields the people "
        "living inside from cosmic rays.",
  strategy="Production, engineers and a little comfort for a young deep-space colony: the asteroid becomes the "
           "hull. Needs an asteroid field within the city's reach.",
  icon="A dark lumpy asteroid half wrapped in a shining woven sleeve that opens out into a smooth spinning cylinder. "
       "Charcoal, silver and warm window light.",
  splash="In the dark beside a cluster of boulder-strewn asteroids, a huge cylinder of woven silver fibre turns "
         "slowly; through a cut-away band its inside shows a grey-brown layer of packed rubble and, inside that, "
         "lit terraces and small green fields. Tugs nudge a loose rubble-pile asteroid toward an open end. Grey, "
         "silver, warm gold.")

# review 2026-11-15: replaces The Barycentric Time Office (Pulsar Navigation), a repeat of BC's Keepers of the
# Calendar (the common reckoning of time across light-lag) beside BS's Office of the Interplanetary Almanac (pulsars);
# same class, rule_WW cost rule (megastructure x1.25), effects of the same size (no empire-wide modifier)
W(key='HZ_PEARSONS_LUNAR_ELEVATOR', name="Pearson's Lunar Elevator", tech='TECH_LUNAR_MEGASTRUCTURES', cats=CIS,
  kind='S', real=True, mega=1.25, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY',
  flav=[('PRODUCTION', 7), ('GOLD', 5)], terrain=['TERRAIN_CISLUNAR_SPACE'],
  incity=['BUILDING_FB11_LUNAR_TRANSFER_TERMINAL'], y=(0, 40, 0), c=(60, 40, 0, 0),
  specs=[('SPECIALIST_ENGINEER', 2)],
  summary='+40 production, +60 gold, +40 research, 2 engineer slots; near-Earth only (cislunar space in reach), '
          'needs a Lunar Transfer Terminal',
  pedia="In 1975 the American engineer Jerome Pearson worked out a space elevator of his own, unaware of Yuri "
        "Artsutanov's earlier proposal, and published it in Acta Astronautica. In 1978 he turned the idea to the "
        "Moon. The Moon turns too slowly for a cable to a stationary orbit, so his cable would rise from the lunar "
        "surface through one of the balance points of the Earth and Moon: on the near side through L1, about 56,000 "
        "kilometres above the surface, or on the far side through L2, with a counterweight beyond. Because the "
        "Moon's gravity is weak, fibres already on the market, such as Kevlar, would be strong enough, and the "
        "cable would need no taper at all; a NASA advanced-concepts study of 2005 judged it technically feasible. "
        "Pearson died in 2021. Pearson's Lunar Elevator is that thread, built at last, lifting lunar rock and metal "
        "to near-Earth space for the price of electricity.",
  strategy="Cheap lunar freight: production, gold, research and Engineer slots. Needs a Lunar Transfer Terminal in a "
           "near-Earth city.",
  icon="A thin bright cable rising from the grey Moon's surface straight up into space, a small climber car on it. "
       "Moon grey, silver and deep blue.",
  splash="A hair-thin ribbon rises from a crater plain on the near side of the Moon, straight up toward the "
         "viewer and on toward a distant blue Earth; a small climber car glints partway up, a freight dock rides at "
         "the balance point high above, and a cislunar habitat waits in the foreground. Grey, silver, Earth blue.")

W(key='HZ_VOYAGER_RENDEZVOUS', name='The Voyager Rendezvous', tech='TECH_KUIPER_BELT_EXPLORATION', cats=BOTH,
  kind='I', real=True, adv='ADVISOR_CULTURE', sound='AS2D_BUILD_MUSEUM', flav=[('CULTURE', 10)],
  c=(0, 40, 120, 0), hap=3, props=[('PROPERTY_TOURISM', 35)],
  summary='+40 research, +120 culture, +3 happiness, +35 tourism a turn',
  pedia="The two Voyager spacecraft left the Earth in 1977. Voyager 1 crossed the heliopause, the edge of the Sun's "
        "wind, on 25 August 2012 and Voyager 2 on 5 November 2018, the first human things to reach the space "
        "between the stars. Their nuclear power sources lose a few watts each year, and one by one their "
        "instruments have been switched off; each still carries its golden record of the sounds and pictures of "
        "Earth. The Rendezvous is the voyage that a spacefaring people makes to meet them, far beyond the Kuiper "
        "belt: a fast ship overtakes the old probe, films it from every side, reads the record, and then lets it "
        "go on its way unharmed. The pictures it brings home draw crowds in every habitat.",
  strategy="Culture, crowds and contentment from the most moving voyage of the era.",
  icon="The familiar dish-and-boom silhouette of the Voyager probe, small and lit from one side, with a modern ship's "
       "searchlight on it. Gold, white and black.",
  splash="Far beyond the planets, an old spacecraft with a white dish antenna and long booms drifts in darkness, a "
         "small gold disc on its side catching the floodlights of a sleek modern ship that keeps pace a short way "
         "off; the Sun is just a bright star. Black, gold, white.")

W(key='HZ_SLEEPERS_TRUST', name="The Sleepers' Trust", tech='TECH_CRYONICS', cats=BOTH, kind='I', real=True,
  adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL', flav=[('GROWTH', 6), ('SCIENCE', 4)],
  hea=4, hap=3, c=(0, 40, 60, 0), gp=('UNIT_DOCTOR', 2),
  summary='+4 health, +3 happiness, +40 research, +60 culture, Great Doctor points',
  pedia="On 12 January 1967 James Bedford, a retired psychology professor of 73, became the first person to be "
        "frozen after death in the hope that the medicine of a later age could revive him. He is still kept in "
        "liquid nitrogen in the United States, and hundreds of others have followed him. No one has been revived, "
        "and no one knows whether anyone can be. The Sleepers' Trust is the habitats' answer to an old promise "
        "made by small foundations that may not outlive it: the Trust takes over the care of every sleeper whose "
        "keepers have failed, holds them in shaded vaults where cold costs almost nothing, and keeps their records "
        "and their families' letters until medicine can say yes or no.",
  strategy="Health, contentment, research and culture, and Great Doctors. A quiet wonder for any large habitat.",
  icon="A row of tall frosted cylinders in a dim blue vault, a single warm light above them. Ice blue, steel and "
       "amber.",
  splash="A long, hushed vault in a shaded habitat: rows of tall frost-covered cylinders recede into blue darkness, "
         "each with a small lit nameplate; a keeper in a grey coat walks the aisle holding a bundle of letters. "
         "Ice blue, steel grey, one warm amber lamp.")

W(key='HZ_STARWISP', name='Starwisp', tech='TECH_SMART_DUST', cats=BOTH, kind='S', real=True, adv='ADVISOR_SCIENCE',
  sound='AS2D_BUILD_LABORATORY', flav=[('SCIENCE', 10)],
  c=(0, 90, 20, 0), cmod=(0, 10, 0, 0), gp=('UNIT_SCIENTIST', 3),
  summary='+90 research, +20 culture, +10 percent research, Great Scientist points',
  pedia="In 1985 the physicist Robert L. Forward, then of Hughes Aircraft, published in the Journal of Spacecraft "
        "and Rockets a design for the smallest starship he could imagine. Starwisp was a gauze of extremely fine "
        "wires about a kilometre across and weighing almost nothing, with its electronics spread over the wires "
        "themselves instead of packed into a body. A powerful microwave beam, focused by a vast lens, would push "
        "it to a large fraction of the speed of light within days, and decades later it would sweep past a "
        "nearby star, using the same beam to power its cameras. In 2000 Geoffrey Landis showed that such a mesh "
        "would absorb too much of the beam and overheat, and later designs grew heavier and slower, but the idea "
        "of a probe that is almost nothing at all has stayed.",
  strategy="Pure research: a strong flat bonus, a tenth more research and Great Scientists. Build it in your best "
           "science habitat.",
  icon="A huge, almost invisible hexagonal wire mesh glinting with tiny points of light, a faint microwave beam "
       "pushing it from below. Silver, pale violet and black.",
  splash="Against the black of space a gossamer mesh a kilometre wide catches a broad, faintly shimmering microwave "
         "beam from a giant ring-shaped lens far behind it; the mesh glints with thousands of tiny circuit points "
         "like dew on a spider's web. A habitat's beam station glows on the left. Silver, violet and black.")

W(key='HZ_LIGHTCAST_TERMINAL', name='The Lightcast Terminal', tech='TECH_MIND_UPLOADING', cats=BOTH, kind='S',
  real=False, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY', flav=[('GOLD', 6), ('SCIENCE', 4)],
  c=(60, 40, 40, 0), hap=2, gpmod=10,
  summary='+60 gold, +40 research, +40 culture, +2 happiness, +10 percent great people',
  pedia="Once a mind can run on a machine, it can travel as a message. The Lightcast Terminal sends emulated "
        "travellers between the habitats at the speed of light: a passenger's mind is recorded, beamed by laser "
        "and woken in a waiting body or machine at the far terminal, hours instead of months away. Most visitors "
        "go for a day of talks, a concert or a family wedding and are beamed home again with their memories of "
        "it. The Terminal's own court rules on every hard case, and its oldest rule is that no traveller is ever "
        "run in two places at once.",
  strategy="Gold, research and culture from travel at the speed of light, and great people come a little faster to "
           "a city that receives the best minds of the system.",
  icon="A beam of white light leaving a ring-shaped terminal, a faint human silhouette drawn in the beam. White, "
       "gold and deep blue.",
  splash="A great ring-shaped terminal in space fires a thin white laser toward a distant habitat; inside its "
         "glass concourse, travellers lie in quiet couches while others wake, blinking, in a mirror-image hall at "
         "the far end of the beam, shown in an inset. White, gold, deep blue.")

W(key='HZ_TRANSIT_OF_EARTH_EXPEDITION', name='The Transit of Earth Expedition', tech='TECH_ASTROGATION_CONSTELLATION',
  cats=DEEP, kind='I', real=True, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY',
  flav=[('SCIENCE', 6), ('CULTURE', 5)], terrain=['TERRAIN_INNER_SOLAR_SYSTEM'],
  c=(0, 60, 60, 0), hap=2, gp=('UNIT_SCIENTIST', 2), props=[('PROPERTY_TOURISM', 25)],
  summary='+60 research, +60 culture, +2 happiness, Great Scientist points, +25 tourism a turn; needs the inner '
          'system in reach',
  pedia="In 1761 and 1769 astronomers travelled to Siberia, Hudson Bay, Tahiti and many other far places to time "
        "Venus as it crossed the face of the Sun, because timings taken far apart gave the distance to the Sun "
        "and with it the scale of the whole Solar System; James Cook's first voyage observed the transit of 3 "
        "June 1769 at Tahiti. Seen from Mars, the Earth makes the same crossing. The last transit of Earth took "
        "place on 11 May 1984 with no one there to watch; the next falls on 10 November 2084, and the Moon can "
        "almost always be seen crossing with it. The Expedition is the habitats' answer to Cook: a flotilla of "
        "observers stationed near Mars to watch the home world pass, small and dark, across the Sun, and to send "
        "the pictures to every hull.",
  strategy="Science, culture and visitors from a once-in-a-lifetime event, and Great Scientists. Needs the inner "
           "system within the city's reach.",
  icon="A blazing Sun disc with two small black dots crossing it, one larger (Earth) and one smaller (the Moon). "
       "Yellow-white, black and rust red.",
  splash="From a station in orbit around Mars, whose rust-red limb fills the lower edge, observers at a row of "
         "telescopes watch the Sun, on whose bright face a tiny black Earth and an even tinier Moon are crossing; "
         "a screen shows an old engraving of Cook's 1769 observatory. Rust red, white gold, black.")

W(key='HZ_CALLISTO_EXPEDITION', name='The Callisto Expedition', tech='TECH_ABYSS_COLONIZATION', cats=DEEP, kind='S',
  real=True, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_SPACEWAY', flav=[('SCIENCE', 7), ('GROWTH', 3)],
  terrain=['TERRAIN_CALLISTO'], y=(0, 20, 0), c=(0, 80, 40, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
  props=[('PROPERTY_EDUCATION', 20)],
  summary='+20 production, +80 research, +40 culture, 2 scientist slots, +20 education a turn; needs Callisto in '
          'reach',
  pedia="In 2002 and 2003 a NASA study group led from Langley Research Center, part of the Revolutionary Aerospace "
        "Systems Concepts programme, worked out how people might first travel to the outer planets. Their Human "
        "Outer Planet Exploration study chose Callisto, the outermost of Jupiter's great moons, because it lies "
        "outside the planet's fiercest radiation, unlike Europa. A crew would stay on the surface for some "
        "thirty days at a base that made its own propellant, and from there they would steer a submarine through "
        "the ocean beneath Europa's ice by remote control. The study assumed a crewed launch in 2045 "
        "and nuclear or fusion engines for the long voyage. The Expedition is the habitat that "
        "makes the plan a standing base, the first human outpost at Jupiter.",
  strategy="Research, culture, scientists and education from the first human outpost at Jupiter. Needs Callisto "
           "within the city's reach.",
  icon="A small domed base on a dark cratered moon, a striped giant planet filling the sky behind it. Grey, ochre "
       "and white.",
  splash="On the dark, crater-pocked plain of Callisto a compact base of domes and a tall propellant plant glows "
         "with lights; above it a spacecraft hangs in orbit and the great banded disc of Jupiter fills half the "
         "sky, with icy Europa a small white crescent beside it. Ochre, grey, white.")

W(key='HZ_DAISYWORLD_HABITAT', name='The Daisyworld Habitat', tech='TECH_GAIA_ECOLOGY', cats=BOTH, kind='S',
  real=True, adv='ADVISOR_GROWTH', sound='AS2D_BUILD_ARBORETUM', flav=[('GROWTH', 8), ('SCIENCE', 2)],
  hea=6, hap=3, c=(0, 30, 40, 0), props=[('PROPERTY_AIR_POLLUTION', -25)],
  summary='+6 health, +3 happiness, +30 research, +40 culture, -25 air pollution a turn',
  pedia="In 1983 Andrew Watson and James Lovelock published in the journal Tellus a parable in numbers: Daisyworld, "
        "an imaginary planet sown with black daisies, which absorb sunlight and warm their surroundings, and white "
        "ones, which reflect it and cool them. As their star slowly brightens, the balance between the two kinds "
        "shifts, and the planet's temperature stays close to what daisies like over a wide range of starlight, "
        "without any daisy foreseeing anything. It became the classic illustration of Lovelock's Gaia idea. The "
        "Daisyworld Habitat takes the parable at its word: a large hull whose light, heat and air are kept in "
        "balance not by machines but by the living cover of its own ground, dark and pale plantings that spread "
        "and retreat as its mirrors age.",
  strategy="A healthy, contented city with cleaner air and a little research and culture. Build it where health "
           "holds a growing habitat back.",
  icon="A round habitat window seen from outside, the land inside patterned in black and white flowers like a "
       "checkerboard. Black, white and leaf green.",
  splash="Inside a large habitat cylinder, the curved land rising on both sides is covered with great drifts of "
         "dark and pale flowers in shifting patches; sunlight from long mirror windows falls across them; small "
         "figures walk paths between the patches. Leaf green, black, white, gold.")

W(key='HZ_HELIOGYRO_FLEET', name='The Heliogyro Fleet', tech='TECH_PHOTONIC_SATELLITES', cats=BOTH, kind='S',
  real=True, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_HARBOR', flav=[('GOLD', 6), ('PRODUCTION', 4)],
  y=(0, 30, 0), c=(60, 40, 0, 0), trade=1, gbec=[('BUILDING_HZ_LIGHTSAIL_FILM_WORKS', (5, 0, 0, 0))],
  summary='+30 production, +60 gold, +40 research, +1 trade route; every Lightsail Film Works you own +5 gold',
  pedia="In 1967 Richard MacNeal of the Astro Research Corporation, in a report for NASA, proposed a solar sail "
        "that flies like a helicopter. Instead of one great square of film held out by booms, the heliogyro has a "
        "few very long, narrow blades of aluminised plastic, kept flat by the spin of the craft and twisted like "
        "rotor blades to steer. In 1977 the Jet Propulsion Laboratory chose a heliogyro with blades several "
        "kilometres long over a square sail for a proposed rendezvous with Halley's Comet; solar-electric "
        "propulsion was preferred in the end, and the mission never flew. The Heliogyro "
        "Fleet is a line of such sunlight-driven freighters, built by the hundred, spinning slowly along the "
        "trade routes between the inner habitats.",
  strategy="Freight that needs no fuel: production, gold, research and an extra trade route (paid only by cities "
           "joined by trajectory routes), and gold for every Lightsail Film Works you own.",
  icon="A craft at the centre of long thin silver blades fanned out like a rotor, sunlight glinting on them. "
       "Silver, gold and black.",
  splash="A line of freighters sails sunward, each at the hub of a dozen long, narrow silver blades kilometres "
         "long, spread like the rotor of a helicopter and twisted to catch the light; the blazing Sun at upper "
         "right, a habitat with its film lofts at lower left. Silver, gold, black.")

# review 2026-11-15: replaces The Ice Cloak (Advanced Shielding), an extrapolated filler close to the live Asteroid
# Water Shield (Shielding), whose defence bonus decision 15 would not want; same class and cost rule, effects of the
# same size moved from defence to science
W(key='HZ_ASTROCHICKEN_HATCHERY', name='The Astrochicken Hatchery', tech='TECH_HZ_SELF_REPLICATING_MACHINES', cats=BOTH,
  kind='S', real=True, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY', flav=[('SCIENCE', 8), ('PRODUCTION', 3)],
  y=(0, 30, 0), c=(20, 70, 0, 0), hap=2, gp=('UNIT_SCIENTIST', 2),
  summary='+30 production, +20 gold, +70 research, +2 happiness, Great Scientist points',
  pedia="In his book Disturbing the Universe of 1979 the physicist Freeman Dyson described a spacecraft that would "
        "be grown rather than built. Astrochicken, as a remark from an audience in Adelaide named it, would weigh "
        "about a kilogram and blend living tissue, artificial intelligence and microelectronics. Hatched in space, "
        "it would grow its own collector of sunlight to power an ion engine, travel out to a planet and feed on "
        "the ice and carbon compounds of its moons and rings, exploring as it went. Dyson traced the idea of "
        "machines that reproduce themselves to lectures given by John von Neumann in 1948. He died in 2020. The "
        "Astrochicken Hatchery breeds such explorers by the thousand: incubators full of eggs no larger than a "
        "fist, from which a swarm of patient scouts sets out every year for the moons of the outer planets.",
  strategy="A swarm of grown explorers: research, Great Scientist points, production, gold and a little happiness. "
           "Build it in a science habitat.",
  icon="A small egg-shaped craft cracking open in space, a delicate leaf-like solar wing unfolding from it. Pearl "
       "white, green and gold.",
  splash="Inside a warm incubator hall of a habitat, rows of fist-sized pearly eggs glow under soft light; through a "
         "great window, dozens of tiny craft with unfolding leaf-like solar wings drift away toward a distant ringed "
         "planet. Pearl, leaf green, gold and black.")

W(key='HZ_GREAT_FRESNEL_LENS', name='The Great Fresnel Lens', tech='TECH_HZ_BEAMED_PROPULSION', cats=DEEP, kind='S',
  real=True, mega=1.5, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY', flav=[('SCIENCE', 6), ('GOLD', 6)],
  terrain=['TERRAIN_OUTER_SOLAR_SYSTEM'], incity=['BUILDING_HZ_BEAMRIDER_TERMINAL'], pop=60,
  y=(0, 40, 0), c=(60, 80, 0, 0), gbec=[('BUILDING_HZ_BEAMRIDER_TERMINAL', (3, 2, 0, 0))],  # review: 5 per copy
  summary='+40 production, +60 gold, +80 research; every Beamrider Terminal you own +3 gold +2 research; needs the '
          'outer system in reach, a Beamrider Terminal and more than 60 citizens while it is built',
  pedia="In 1984 Robert L. Forward published in the Journal of Spacecraft and Rockets a plan for sailing to the "
        "stars on laser light and coming back. Lasers fed by sunlight in the inner Solar System would push a "
        "light sail outward, and to keep the beam narrow over light-years he proposed a lens a thousand kilometres "
        "across, standing in the outer system some fifteen times as far from the Sun as the Earth, between the "
        "orbits of Saturn and Uranus. It was to be a Fresnel lens: rings of thin plastic film alternating with empty "
        "space, so light that its whole mass would be a small fraction of a lens of glass. A sail in stages would "
        "let a crew brake at the far star and return. The Great Fresnel Lens is that ring of film, built by an "
        "outer habitat.",
  strategy="Gold, research and production from the hub of the system's beamed traffic, and more from every "
           "Beamrider Terminal you own. Needs the outer system within reach, a Beamrider Terminal and a city of more "
           "than 60 citizens while it is built.",
  icon="A vast thin ring-patterned disc of transparent film seen at an angle, a narrow golden beam passing through "
       "its centre. Gold, pale grey and black.",
  splash="Far out between the orbits of Saturn and Uranus, a transparent lens a thousand kilometres wide - concentric "
         "rings of shimmering film - hangs edge-on to the viewer; a narrow golden laser beam enters from the Sun "
         "side and leaves focused toward the stars. A small habitat with tending craft floats at its rim; Saturn is "
         "a tiny ringed disc. Gold, silver, black.")

W(key='HZ_TRIBUNAL_OF_MINDS', name='The Tribunal of Minds', tech='TECH_HZ_VALUE_ALIGNMENT', cats=BOTH, kind='I',
  real=False, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_COURTHOUSE', flav=[('GOLD', 5), ('ESPIONAGE', 5)],
  maint=-15, c=(0, 40, 40, 40), gp=('UNIT_GREAT_STATESMAN', 2), props=[('PROPERTY_CRIME', -30)],
  summary='-15 percent maintenance, +40 research, +40 culture, +40 espionage, Great Statesman points, -30 crime '
          'a turn',
  pedia="When a mind can be copied, paused, merged or run a thousand times faster than a human one, old laws stop "
        "answering simple questions: is a copy the same person, may a paused mind vote, who answers for what a "
        "machine decided. The Tribunal of Minds is the court that hears such cases for every habitat. Its judges "
        "are humans, emulated people and machine minds sitting together, its rulings are public and deliberately "
        "slow, and the first principle written above its door is that no thinking being may be made to suffer for "
        "another's convenience.",
  strategy="Order among new kinds of minds: lower upkeep, much less crime, research, culture and espionage, and Great "
           "Statesmen.",
  icon="A balance scale whose two pans hold a small human figure and a glowing circuit-like brain, level. Bronze, "
       "white and cyan.",
  splash="A round, high courtroom in a habitat: on the bench sit a human judge, a figure of light representing an "
         "emulated person and a plain console for a machine mind; before them two identical people, a copy and its "
         "original, stand side by side while a public gallery watches. Bronze, white, cyan.")

W(key='HZ_EARTH_EMBASSY', name='The Earth Embassy', tech='TECH_SENTIENT_EARTH', cats=BOTH, kind='I', real=False,
  adv='ADVISOR_CULTURE', sound='AS2D_BUILD_COURTHOUSE', flav=[('GOLD', 5), ('CULTURE', 5)],
  c=(80, 0, 40, 40), cpp=(0, 0, 50, 0), hap=2, gcmod=(3, 0, 0, 0),
  summary='+80 gold, +40 culture and +0.5 culture per citizen, +40 espionage, +2 happiness, +3 percent gold in '
          'every city',
  pedia="The habitats began as Earth's colonies and became its neighbours. The Earth Embassy is where the two speak "
        "as equals: a great station in high orbit where the delegates of the free-flying cities meet the "
        "governments of the planet that has learned to watch and steer its own climate, settle the price of "
        "sunlight and water, arrange the exchange of students and settlers, and keep the long argument about who "
        "owes what to whom civil. Every habitat child is brought here once, to look down at the world their "
        "great-grandparents left.",
  strategy="Diplomacy with the home world: gold here and a little in every city, culture that grows with the city, "
           "espionage and happiness.",
  icon="A ring-shaped station above the blue Earth, two hands meeting in a handshake drawn on its hub. Blue, white "
       "and gold.",
  splash="A great ring station hangs in high orbit above the full blue-and-white Earth; inside its glass-walled "
         "council hall, delegates in the clothes of many habitats sit facing delegates of Earth across a round "
         "table, the planet glowing through the window behind them. Blue, white, gold.")

W(key='HZ_MARTIAN_POLAR_MIRROR', name='The Martian Polar Mirror', tech='TECH_HZ_PLANETARY_CLIMATE_ENGINEERING',
  cats=DEEP, kind='S', real=True, mega=1.25, adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY',
  flav=[('GROWTH', 6), ('SCIENCE', 4)], terrain=['TERRAIN_INNER_SOLAR_SYSTEM'],
  c=(40, 60, 40, 0), gbec=[('BUILDING_SPACE_COLONY_MARTIAN', (3, 2, 0, 0))],  # review: at most 5 per copy
  summary='+40 gold, +60 research, +40 culture; every Martian colony you own +3 gold +2 research; needs the inner '
          'system in reach',
  pedia="Mars was once warm and wet, and much of the carbon dioxide that kept it so may still lie frozen in its "
        "south polar cap. In 1993 Robert Zubrin of Martin Marietta and Christopher McKay of NASA's Ames Research "
        "Center set out, in a paper for the American Institute of Aeronautics and Astronautics, what it would "
        "take to release it. One of their methods was a mirror in space, of the order of a hundred kilometres in "
        "radius, aimed at the pole: made of solar-sail film it would weigh about two hundred thousand tonnes, and "
        "the aluminium for it could be refined from asteroids or the moons of Mars. As the cap boiled off, the "
        "thicker air would trap more heat and release still more gas. The Polar Mirror is that sail of light, "
        "built and tended by an inner-system habitat.",
  strategy="Research, gold and culture, and every Martian colony you own gains gold and research as Mars warms. "
           "Needs the inner system within the city's reach.",
  icon="A huge round silver mirror in space angling a broad beam of sunlight onto the white south pole of a red "
       "planet. Silver, rust red and white.",
  splash="A vast, thin circular mirror hangs above Mars, rippling slightly, reflecting a broad shaft of sunlight onto "
         "the white southern polar cap, which steams with pale plumes of gas; in the foreground the hull of a "
         "habitat with tending craft. Rust red, silver, white, black.")

W(key='HZ_PROJECT_LONGSHOT', name='Project Longshot', tech='TECH_HZ_INTERSTELLAR_PRECURSORS', cats=BOTH, kind='S',
  real=True, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY', flav=[('SCIENCE', 8), ('PRODUCTION', 3)],
  incity=['BUILDING_HZ_INTERSTELLAR_DUST_LAB'], c=(0, 100, 20, 0),
  specs=[('SPECIALIST_SCIENTIST', 2), ('SPECIALIST_ENGINEER', 2)], gp=('UNIT_GREAT_ENGINEER', 3),
  summary='+100 research, +20 culture, 2 scientist and 2 engineer slots, Great Engineer points; needs an '
          'Interstellar Dust Laboratory',
  pedia="In 1987 and 1988 midshipmen of the United States Naval Academy, working on a design programme with NASA, "
        "drew up an uncrewed probe to the nearest stars and reported it in 1988 as Project Longshot. A long-lived "
        "fission reactor of about 300 kilowatts would power lasers that ignite small pellets of helium-3 and "
        "deuterium one after another in a chamber at the stern, a steady stream of tiny fusion "
        "explosions. Starting from Earth orbit at 396 tonnes, most of it fuel, the probe would reach Alpha "
        "Centauri in about a century and, unlike the earlier British Daedalus design, slow down and enter orbit "
        "around Alpha Centauri B, sending its findings home on a laser of 250 kilowatts. The habitats build it "
        "at last.",
  strategy="Research, scientists, engineers and Great Engineers from the system's first star probe. Needs an "
           "Interstellar Dust Laboratory in the city.",
  icon="A slim probe with a long spine, a round reactor at its nose and a bell-shaped fusion chamber at its tail "
       "glowing violet. Steel, violet and black.",
  splash="A slender probe with a reactor and radiator fins at one end and a wide magnetic exhaust chamber at the "
         "other leaves a habitat's assembly frame; a tiny violet flash of fusion pulses at its stern; far ahead "
         "two bright stars, Alpha Centauri A and B, shine close together. Steel grey, violet, black.")

W(key='HZ_MEDUSA', name='Medusa', tech='TECH_NUCLEAR_PULSE_PROPULSION', cats=DEEP, kind='S', real=True,
  adv='ADVISOR_MILITARY', sound='AS2D_BUILD_FACTORY', flav=[('MILITARY', 6), ('PRODUCTION', 6)],
  terrain=['TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE'],
  incity=['BUILDING_DEEP_SPACE_SPACECRAFT_FACTORY'], y=(0, 60, 0), c=(0, 40, 0, 0),
  ucp=[('UNITCOMBAT_NUCLEAR_SPACESHIP', 15)],  # review: no space warship has bMilitaryProduction
  specs=[('SPECIALIST_ENGINEER', 2)],
  summary='+60 production, +40 research, +15 percent military production, 2 engineer slots; needs the outer system '
          'or trans-Neptunian space in reach and a Deep Space Spacecraft Factory',
  pedia="Johndale Solem of the Los Alamos National Laboratory described Medusa in a laboratory report of 1991 and "
        "in the Journal of the British Interplanetary Society in 1993: a nuclear pulse ship turned inside out. "
        "Where Project Orion of the 1950s and 1960s rode on a heavy pusher plate behind the ship, Medusa unfurls "
        "a huge, light sail, which Solem called a spinnaker, far ahead of it on long cables, and sets off its "
        "small nuclear charges between ship and sail. The blast fills the sail and runs out its tethers, and the "
        "ship reels itself after it, turning the pull into electricity and smoothing the jolts. Solem compared "
        "the motion to a jellyfish, which gave the design its name. In deep space, far from any world, a "
        "habitat's yard can build it.",
  strategy="Production, research and engineers, and Nuclear Spaceships are built faster. Needs the outer "
           "system or trans-Neptunian space within reach and a Deep Space Spacecraft Factory in the city.",
  icon="A small ship trailing many long cables up to a vast billowing round sail, a bright flash between them. "
       "Steel, white and deep blue.",
  splash="A huge, thin round sail billows like a jellyfish bell ahead of a small ship joined to it by dozens of long "
         "cables; a brilliant white flash blooms in the space between them; behind, a deep-space habitat with its "
         "spacecraft yard. Deep blue, white, steel.")

W(key='HZ_MERCURY_QUARRY', name='The Mercury Quarry', tech='TECH_HZ_MERCURY_DISASSEMBLY', cats=DEEP, kind='S',
  real=True, mega=1.5, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', flav=[('PRODUCTION', 8), ('GOLD', 4)],
  terrain=['TERRAIN_MERCURY'], incity=['BUILDING_HZ_SWARM_FEEDSTOCK_YARD'], pop=80,
  y=(0, 60, 0), c=(80, 0, 0, 0), gbec=[('BUILDING_HZ_MERCURIAN_MASS_DRIVER', (3, 2, 0, 0))],  # review: 5 per copy
  summary='+60 production, +80 gold; every Mercurian Mass Driver you own +3 gold +2 research; needs Mercury in '
          'reach, a Swarm Feedstock Yard and more than 80 citizens while it is built',
  pedia="Freeman Dyson pointed out in 1960 that a civilization could take a planet apart to build a shell of "
        "collectors around its star. In talks of 2012 and a paper of 2013 in Acta Astronautica, Stuart Armstrong "
        "and Anders Sandberg of the University of Oxford worked through how fast it might be done, and chose "
        "Mercury: close to the Sun, rich in metal and with little gravity to climb out of. The first collectors "
        "would power the mining and launching of more, so that each round of building doubles the next, and "
        "they estimated that much of the planet could be turned into collectors within a few decades. The Mercury "
        "Quarry is where that work begins in earnest, a habitat whose whole economy is the steady unbuilding of "
        "a world.",
  strategy="Heavy industry and gold, and every Mercurian Mass Driver you own earns more. Needs Mercury within reach, a "
           "Swarm Feedstock Yard and a city of more than 80 citizens while it is built.",
  icon="A grey cratered planet with a huge glowing trench cut across it, a stream of bright pellets flying off "
       "toward the Sun. Grey, orange and white.",
  splash="Close to a blazing Sun, Mercury's grey cratered face is scarred by a vast open pit glowing orange; long "
         "straight mass-driver tracks fling a dotted stream of bright cargo into space toward a growing cloud of "
         "small mirror-like collectors. A habitat floats in the foreground. Grey, orange, white glare.")


# ------------------------------------------------------------------ XML writer
def tl(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    v = list(vals)
    while v and v[-1] == 0:
        v.pop()
    return v


def vec(L, tag, child, vals):
    vals = trim(vals)
    if not vals:
        return
    L.append('\t\t\t<%s>' % tag)
    for x in vals:
        L.append(tl(4, child, x))
    L.append('\t\t\t</%s>' % tag)


def building_xml(b):
    t = 'BUILDING_' + b['key']
    L = ['\t\t<BuildingInfo>', tl(3, 'Type', t), tl(3, 'iMaxGlobalInstances', 1), '\t\t\t<MapCategoryTypes>']
    L += [tl(4, 'MapCategoryType', c) for c in b['cats']]
    L.append('\t\t\t</MapCategoryTypes>')
    L += [tl(3, 'Description', 'TXT_KEY_' + t), tl(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          tl(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'), tl(3, 'Advisor', b['adv']),
          tl(3, 'ArtDefineTag', 'ART_DEF_' + t), tl(3, 'MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']),
          tl(3, 'fVisibilityPriority', 1), tl(3, 'PrereqTech', b['tech'])]
    if b.get('terrain'):
        L.append('\t\t\t<PrereqOrTerrain>')
        for x in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tl(5, 'TerrainType', x), tl(5, 'bPrereqTerrain', 1), '\t\t\t\t</PrereqTerrain>']
        L.append('\t\t\t</PrereqOrTerrain>')
    if b.get('feature'):
        L.append('\t\t\t<PrereqOrFeature>')
        for x in b['feature']:
            L += ['\t\t\t\t<PrereqFeature>', tl(5, 'FeatureType', x), tl(5, 'bPrereqFeature', 1), '\t\t\t\t</PrereqFeature>']
        L.append('\t\t\t</PrereqOrFeature>')
    if b.get('incity'):
        L.append('\t\t\t<PrereqInCityBuildings>')
        L += [tl(4, 'BuildingType', x) for x in b['incity']]
        L.append('\t\t\t</PrereqInCityBuildings>')
    if b.get('pop'):
        # ONE-TIME gate (guide 5, round-3 guide): more than N citizens while it is being built
        L += ['\t\t\t<ConstructCondition>', '\t\t\t\t<Greater>', tl(5, 'AttributeType', 'ATTRIBUTE_POPULATION'),
              tl(5, 'Constant', b['pop']), '\t\t\t\t</Greater>', '\t\t\t</ConstructCondition>']
    L += [tl(3, 'iCost', cost_of(b['tech'], b.get('mega', 1.0))), tl(3, 'iCostSizeModifier', 2),
          tl(3, 'iCostCountModifier', 0), tl(3, 'iCostMaterialsModifier', 1), tl(3, 'iCostComplexityModifier', 3),
          tl(3, 'iHurryCostModifier', 10000)]
    if b.get('gp'):
        L += [tl(3, 'GreatPeopleUnitType', b['gp'][0]), tl(3, 'iGreatPeopleRateChange', b['gp'][1])]
    for k, tag in (('hap', 'iHappiness'), ('hea', 'iHealth'), ('trade', 'iTradeRoutes'), ('defense', 'iDefense'),
                   ('bombard', 'iBombardDefense'), ('milprod', 'iMilitaryProductionModifier'),
                   ('gpmod', 'iGreatPeopleRateModifier'), ('maint', 'iMaintenanceModifier')):
        if b.get(k):
            L.append(tl(3, tag, b[k]))
    if b.get('y'):
        vec(L, 'YieldChanges', 'iYield', b['y'])
    if b.get('c'):
        vec(L, 'CommerceChanges', 'iCommerce', b['c'])
    if b.get('cmod'):
        vec(L, 'CommerceModifiers', 'iCommerce', b['cmod'])
    if b.get('gcmod'):
        vec(L, 'GlobalCommerceModifiers', 'iCommerce', b['gcmod'])
    if b.get('cpp'):
        vec(L, 'CommercePerPopChanges', 'iCommerce', b['cpp'])
    if b.get('specs'):
        L.append('\t\t\t<SpecialistCounts>')
        for s, n in b['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tl(5, 'SpecialistType', s), tl(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        L.append('\t\t\t</SpecialistCounts>')
    if b.get('ucp'):
        L.append('\t\t\t<UnitCombatProdModifiers>')
        for u, n in b['ucp']:
            L += ['\t\t\t\t<UnitCombatProdModifier>', tl(5, 'UnitCombatProd', u), tl(5, 'iUnitCombatProdModifier', n),
                  '\t\t\t\t</UnitCombatProdModifier>']
        L.append('\t\t\t</UnitCombatProdModifiers>')
    if b.get('gbec'):
        L.append('\t\t\t<GlobalBuildingExtraCommerces>')

        for x, cs in b['gbec']:
            L += ['\t\t\t\t<BuildingExtraCommerce>', tl(5, 'BuildingType', x), '\t\t\t\t\t<CommerceChanges>']
            L += [tl(6, 'iCommerce', v) for v in trim(cs)]
            L += ['\t\t\t\t\t</CommerceChanges>', '\t\t\t\t</BuildingExtraCommerce>']
        L.append('\t\t\t</GlobalBuildingExtraCommerces>')
    L += [tl(3, 'iAsset', 20), tl(3, 'iConquestProb', 100), tl(3, 'bNukeImmune', 1), tl(3, 'ConstructSound', b['sound'])]
    L.append('\t\t\t<Flavors>')
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tl(5, 'FlavorType', 'FLAVOR_' + f), tl(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    L.append('\t\t\t</Flavors>')
    if b.get('props'):
        L.append('\t\t\t<PropertyManipulators>')
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tl(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tl(5, 'PropertyType', p), tl(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        L.append('\t\t\t</PropertyManipulators>')
    L.append('\t\t</BuildingInfo>')
    return L


def check_text(key, s):
    assert all(32 <= ord(ch) < 127 for ch in s), (key, [ch for ch in s if not 32 <= ord(ch) < 127])
    for bad in ('%', '<', '>', '&', '--'):
        assert bad not in s, (key, bad, s)


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def main():
    keys = [b['key'] for b in B]
    assert len(keys) == len(set(keys))
    for b in B:
        for k in ('name', 'pedia', 'strategy', 'icon', 'splash', 'summary'):
            check_text(b['key'] + '.' + k, b[k])
        lo, hi = (90, 160) if b['real'] else (60, 110)
        assert lo <= len(b['pedia'].split()) <= hi, (b['key'], len(b['pedia'].split()), lo, hi)
    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch BY (round 9 "Firmament", Wonders II): %d World Wonders of the Transhuman era for '
          'orbital cities -->' % len(B),
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for b in B:
        bx += building_xml(b)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    write(os.path.join(BY, 'Modules', 'Horizons', 'Horizons_BY_CIV4BuildingInfos.xml'), bx)

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in B:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', b['pedia']), (t + '_STRATEGY', b['strategy'])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>']
    write(os.path.join(BY, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BY_CIV4GameText.xml'), tx)

    rows = ['id\tkind\tsubject\tbrief']
    for b in B:
        i = b['key'].lower()
        rows.append('\t'.join((i, 'icon', b['name'] + ' (World Wonder)',
                               b['icon'] + ' One bold object that reads at 48 pixels; no text.')))
        rows.append('\t'.join((i, 'splash', b['name'] + ' (World Wonder)',
                               b['splash'] + ' 720x480 World Wonder splash; no text.')))
    write(os.path.join(BY, 'art_BY.tsv'), rows)

    md = ['# Batch BY - table (generated by gen_by.py)', '',
          '| # | Type | name | kind | technology | x | cost_col | cost | categories | gates | effect |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    for n, b in enumerate(B, 1):
        d = DEPTH[b['tech']]
        gates = []
        if b.get('terrain'):
            gates.append('terrain ' + '/'.join(x.replace('TERRAIN_', '') for x in b['terrain']))
        if b.get('feature'):
            gates.append('feature ' + '/'.join(x.replace('FEATURE_', '') for x in b['feature']))
        if b.get('incity'):
            gates.append('in city ' + '/'.join(x.replace('BUILDING_', '') for x in b['incity']))
        if b.get('pop'):
            gates.append('pop > %d (one-time)' % b['pop'])
        md.append('| %d | BUILDING_%s | %s | %s | %s | %s | %s | %d%s | %s | %s | %s |' % (
            n, b['key'], b['name'], {'S': 'structure', 'I': 'institution/event'}[b['kind']] +
            ('' if b['real'] else ' (extrapolated)'), d['name'], d['x'],
            d['cost_col'], cost_of(b['tech'], b.get('mega', 1.0)), ' (mega x%s)' % b['mega'] if b.get('mega') else '',
            ' '.join(c.replace('MAPCATEGORY_', '') for c in b['cats']), '; '.join(gates) or '-', b['summary']))
    write(os.path.join(HERE, 'table_by.md'), md)

    print('BY: %d World Wonders (%d structures, %d institutions/events)' % (
        len(B), sum(1 for b in B if b['kind'] == 'S'), sum(1 for b in B if b['kind'] == 'I')))
    for b in B:
        print('%-30s x%-4s %-6d pedia %3d words  strategy %2d words' % (
            b['key'], DEPTH[b['tech']]['x'], cost_of(b['tech'], b.get('mega', 1.0)), len(b['pedia'].split()),
            len(b['strategy'].split())))


if __name__ == '__main__':
    main()
