# -*- coding: ascii -*-
"""Generator for Horizons batch CS (round 8 "Crescendo"): the thread "the Stage" - theatre and spectacle.

    python gen_cs.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CS_CIV4BuildingInfos.xml     ordinary buildings, World Wonders, National Wonders
  XML\\GameText\\Modules\\Horizons\\Horizons_CS_CIV4GameText.xml   buildings + the four texts of the 6 technologies
  techs_CS.tsv, art_CS.tsv, rehome_CS.tsv, gp_names_CS.tsv, hints_CS.json
Edit here and re-run; never hand-edit the generated files. notes_CS.md is written by hand.
Model: round 7's batch TK (gen_tk.py).
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CS = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CS))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# Switches (ROUND8_GUIDE 4.3): the tradition promotion comes from batch NT.
USE_TRADITION = True
TRADITION = 'PROMOTION_HZ_TRADITION_STAGE'
CAPSTONE = 'HZ_CAPSTONE_STAGE'
ATHLETE = 'SPECIALIST_HZ_ATHLETE'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CS':
            rows[d['type']] = d
    return rows


PLAN_CS = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CS[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK pattern)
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


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def pop_once(n):
    """reviewer 2026-11-15: one-time population gate (round-7 review finding 9) for wonders whose happiness reaches
    other cities; iPrereqPopulation is continuous (CvCity::checkBuildings switches the building off)"""
    return ('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n - 1)])]))


def bonushappy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def ucxp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


RM, PU, MP, SC, VT, IC = ('TECH_HZ_RITUAL_MASKS', 'TECH_HZ_PUPPETRY', 'TECH_HZ_MYSTERY_PLAYS', 'TECH_HZ_STAGECRAFT',
                          'TECH_HZ_VARIETY_THEATRE', 'TECH_HZ_IMMERSIVE_CINEMA')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[RM] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_RELIGION:4;FLAVOR_GROWTH:2', 'bGoodyTech:1',
    'Oscar Wilde, "The Critic as Artist", part II, in Intentions (1891); Project Gutenberg ebook 887 (1913 Methuen text)',
    "A mask turns its wearer into someone else: an ancestor, a spirit, an animal, a god. The oldest masks known are of "
    "stone. In 2014 the Israel Museum brought together twelve masks from the Judean Hills and the Judean Desert, about "
    "nine thousand years old; one of them was pieced together from fragments found in the cave of Nahal Hemar above the "
    "Dead Sea, a store of objects that seems to have served a cult of the ancestors. Masks of wood, bark, fibre and "
    "cloth seldom survive, but masked dancers belong to the rites of peoples all over the world, and where "
    "spirits were believed to dwell in all things, a mask was a way to bring one among the living. For the Yoruba "
    "the Egungun masquerades are the ancestors themselves come to visit, and the Chewa of Malawi, Zambia and "
    "Mozambique dance the Gule Wamkulu at funerals and when chiefs are installed. Masked rites gathered people into "
    "the shared festivals of Ceremony, and from them grew the masked actors of Greek tragedy and of Noh.",
    '"Man is least himself when he talks in his own person. Give him a mask, and he will tell you the truth." '
    '- Oscar Wilde',
    "Ritual Masks brings the Mask Dance Ground, where masked rites make a town happier and more orderly, and it leads "
    "to Ceremony.",
    'A pale limestone mask seen from the front, with two round eye holes and a small open mouth, the kind found in the '
    'Judean desert. Pale stone, a touch of ochre red, a dark ground.')
TECHS[PU] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GOLD:2;FLAVOR_GROWTH:1', '',
    'Xenophon, Symposium, chapter 4 (4.50-4.56), trans. O. J. Todd, Loeb Classical Library (1922); text at '
    'cts.perseids.org, greekLit tlg0032.tlg004.perseus-eng2',
    "Puppets are among the oldest actors. In the Sanskrit theatre of India the stage manager was called the "
    "sutradhara, the holder of the strings. Shadow theatre, in which flat figures are "
    "moved between a lamp and a screen, is clearly recorded in China under the Northern Song dynasty (960-1127). In "
    "Java inscriptions of the early tenth century already name wayang performances, and the wayang kulit of buffalo "
    "hide still plays all night to the music of the gamelan, telling stories from the Ramayana and the Mahabharata. "
    "Ottoman audiences laughed at Karagoz, and in Kerala the Ramayana was told with leather figures over many nights. "
    "Puppets also became a tool of film: The Adventures of Prince Achmed (1926), which Lotte Reiniger made from "
    "cut-out silhouettes moved frame by frame, is the oldest animated feature film that survives, and puppet makers "
    "went on to shape Animation.",
    '"Fools, in faith. They give me a livelihood by coming to view my marionettes." - Xenophon, Symposium',
    "Puppetry brings the Shadow Theatre and the Water Puppet Pavilion, cheap and cheerful stages for culture and "
    "contentment, and it leads to Animation.",
    'A flat leather shadow puppet in profile with lace-like cut-outs and two thin control rods, held against a glowing '
    'screen. Amber light, dark brown leather and gold.')
TECHS[MP] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_RELIGION:4;FLAVOR_GOLD:2', '',
    'Quem quaeritis, Easter dialogue of the tenth century; English by John Gassner, Medieval and Tudor Drama (as given '
    'by Wikipedia, "Quem quaeritis?")',
    "Drama returned to Europe through the Church. In the Regularis Concordia, the rule agreed for the monasteries of "
    "England at Winchester in about 973, one monk in an alb sits at the tomb as the angel while three others approach "
    "slowly, as if in quest of something, and they sing the Easter dialogue Quem quaeritis, whom do you seek. Out of "
    "such scenes grew plays in the people's own tongue, performed outside the church. At York the craft guilds staged "
    "the history of the world from the Creation to the Last Judgement on the feast of Corpus Christi, each guild with "
    "its own pageant on a wagon drawn from station to station through the streets; the plays are on record from "
    "1376, and Chester, Wakefield and other towns had cycles of their own. In Japan, at the same time, Kan'ami and his "
    "son Zeami shaped Noh, which won the patronage of the shogun Ashikaga Yoshimitsu in 1374. These stages trained "
    "actors and audiences alike, and the Theatre, built in London in 1576 for plays alone, whose timbers were later "
    "used to build the Globe, opened the age of Free Artistry.",
    '"Whom do ye seek in the sepulchre, O followers of Christ?" - Quem quaeritis, Easter dialogue of the tenth century',
    "Mystery Plays brings the Pageant House and the Noh Stage and lets a guild city stage the York Mystery Plays; it "
    "leads to Free Artistry.",
    'A medieval pageant wagon on big wooden wheels, a painted Heaven with gold stars on its upper storey and a small '
    'open stage below. Red, gold and dark wood.')
TECHS[SC] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_PRODUCTION:2;FLAVOR_SCIENCE:2', '',
    'Ben Jonson, "An Expostulation with Inigo Jones" (1631), lines 49-50, Cambridge Edition of the Works of Ben Jonson '
    'Online (hcmc.uvic.ca/eol/cambridge/benjonson, modernised text)',
    "The Renaissance stage became a machine for illusion. The splendour of Renaissance court life asked for wonders, "
    "and painters and engineers supplied them. In 1545 the architect Sebastiano Serlio printed in Paris, at the end "
    "of the second book of his treatise, three model scenes for comedy, tragedy and satire, streets and woods drawn "
    "in perspective. The Teatro Olimpico at Vicenza opened in 1585 with Scamozzi's streets of Thebes in false perspective, and "
    "the Teatro Farnese at Parma, built in 1618, framed its stage in a great arch, an early permanent proscenium. "
    "Nicola Sabbatini's handbook of 1638 explained how to change scenes, raise waves and clouds and dim the lights of "
    "the whole stage, and Giacomo Torelli's machine, first seen in Venice in 1641, let one man beneath the stage change "
    "the scenery in full view. Inigo Jones brought movable scenery and the proscenium arch to the English court. In "
    "London from 1771 Philip James de Loutherbourg made moonlight and changing seasons from coloured light at Drury "
    "Lane, and spectacles like his fed the taste of Romanticism.",
    '"Oh, to make boards to speak! There is a task: Painting and carpentry are the soul of masque." - Ben Jonson',
    "Stagecraft brings the Scene Painters' Loft, the Teatro Olimpico and the Comedie-Francaise, the crown of the "
    "Stage; it leads to Romanticism.",
    'A gilded proscenium arch seen straight on, a red curtain drawn up and a painted perspective street running away '
    'behind it. Gold, crimson and stone grey.')
TECHS[VT] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GOLD:4;FLAVOR_GROWTH:1', '',
    'T. S. Eliot, "London Letter", The Dial vol. 73 (December 1922), p. 660 (Wikisource, Page:The Dial (Volume '
    '73).djvu/780); reprinted as "Marie Lloyd" in Selected Essays (1932)',
    "Gas made the bright night-time stage possible: by 1817 the Lyceum, Drury Lane and Covent Garden theatres in London "
    "were all lit by gas, and variety grew up in the gaslit saloons of public houses. In 1852 Charles Morton built a "
    "hall for seven hundred people at "
    "the Canterbury Arms in Lambeth, and by 1865 London had thirty-two music halls, where comic singers, mimes, "
    "impersonators and strongmen followed one another on one bill while the audience drank and sang the choruses. "
    "Paris had, from 1881, the cabaret of Le Chat Noir; in New York Tony Pastor offered variety without drink or bawdy "
    "jokes to families, and the vaudeville circuit of Keith and Albee booked acrobats, jugglers, comedians and singers on national tours. "
    "Moving pictures entered as one more turn: the Vitascope had its first theatrical showing at Koster and Bial's "
    "Music Hall in New York on 23 April 1896. When talking pictures and cheap radio sets emptied the halls in the late "
    "1920s, the performers moved with their audience. Vaudeville launched Jack Benny and Burns and Allen; its format "
    "shaped the radio shows, and its string of short acts became the variety show of Mass Media.",
    '"The working-man who went to the music-hall and saw Marie Lloyd and joined in the chorus was himself performing '
    'part of the work of acting..." - T. S. Eliot',
    "Variety Theatre brings the Music Hall and the Big Top, where athletes and comedians earn gold and cheer the town, "
    "and Le Chat Noir; it leads to Mass Media.",
    'Three juggling balls in mid-air above a row of glowing footlights on a red-and-gold stage. Red, gold and warm '
    'white light.')
TECHS[IC] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_GOLD:3;FLAVOR_SCIENCE:2', '',
    'Morton L. Heilig, US Patent 3,050,870 "Sensorama simulator" (filed 10 January 1961, granted 28 August 1962), '
    'first sentence of the description (patents.google.com/patent/US3050870A)',
    "By 1950 television was emptying the cinemas of the cities, and the film industry answered with pictures no living "
    "room could hold. Fred Waller's Cinerama, first shown at the Broadway Theatre in New York on 30 September 1952, "
    "joined the images of three projectors on a deeply curved screen 146 degrees wide; Twentieth "
    "Century-Fox replied in 1953 with CinemaScope, a wide picture squeezed onto ordinary film by an anamorphic lens. "
    "At Expo 67 in Montreal the National Film Board of Canada built the Labyrinth, a pavilion of five storeys made for "
    "one film, and its makers went on to create the giant-screen system first shown at Expo 70 in Osaka; dome "
    "theatres followed in 1973. Others wanted to reach every sense. In 1955 the film maker Morton Heilig wrote of a "
    "cinema of the future, and his Sensorama, patented in 1962, gave its viewer a stereoscopic colour film with stereo "
    "sound, wind, scents and a moving seat. Machines like it are the ancestors of Virtual Reality.",
    '"...apparatus to stimulate the senses of an individual to simulate an actual experience realistically." '
    '- Morton Heilig, Sensorama patent, 1962',
    "Immersive Cinema brings the Giant-Screen Cinema, the Labyrinth Pavilion and the Paris Film Archive, and it "
    "leads to Virtual Reality.",
    'A deeply curved wide cinema screen seen from behind rows of red seats, glowing with a mountain landscape that '
    'wraps around the viewer. Deep blue, white light and red.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Ritual Masks (Prehistoric, cost column 14)
B(key='HZ_MASK_DANCE_GROUND', kind='REG', name='Mask Dance Ground', tech=RM, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_MASKS')],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('CRIME', -3)], flav=[('CULTURE', 3), ('RELIGION', 2), ('GROWTH', 1)],
  summary='+1 happiness, +1 culture, -3 crime per turn; needs Masks',
  pedia="For the societies that dance them, many African masks are ancestors and spirits made visible, and the dance "
        "ground is where they come among the living. Among the Chewa of Malawi, Zambia and Mozambique the initiated "
        "members of the Nyau society dance the Gule Wamkulu, the great dance, in costumes of wood, straw and cloth that "
        "show animals, characters and the spirits of the dead, at funerals and when chiefs are installed. The Egungun "
        "of the Yoruba, ancestors in many layers of cloth with netting that hides every trace of the wearer, dance to "
        "the marketplaces at their yearly festivals, and their whirling lappets are said to fan a breeze of blessing. "
        "Such dances teach as well as delight: the masks act out good and bad conduct, give warnings and blessings, "
        "and remind the community of the rules by which it lives.",
  strategy="Masked dancers make the town happier and remind it of its rules, so crime falls. It needs Masks.",
  icon='A tall carved wooden mask with a crest of feathers and long raffia fringes, as worn by a masked dancer. '
       'Dark wood, white kaolin paint, straw yellow.',
  splash=None)

# ------------------------------------------------------------------ Puppetry (Classical, cost column 40)
B(key='HZ_SHADOW_THEATRE', kind='REG', name='Shadow Theatre', tech=PU, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_LEATHER')],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2))],
  props=[('EDUCATION', 3)], flav=[('CULTURE', 4), ('SCIENCE', 1)],
  summary='+1 happiness, +2 culture, +3 education; needs Leather',
  pedia="Shadow theatre needs only a lamp, a screen and flat figures cut from hide. In Java the dalang sits behind a "
        "stretched cloth lit by a lamp, the blencong, once fed with coconut oil, and moves carved and painted figures "
        "of buffalo and goat hide on rods of bamboo and horn while a gamelan orchestra and its singers accompany him. "
        "A performance begins after dark and ends at dawn, and its stories come from the Ramayana and the Mahabharata. "
        "Chinese shadow figures were cut at first from paper and later from coloured leather; Ottoman audiences "
        "laughed at Karagoz, played with figures of horse, buffalo or calf skin worked until light shone through them; "
        "and Cambodia's sbek thom shows great uncoloured panels of cowhide to the music of a pinpeat orchestra. "
        "Wayang was proclaimed a Masterpiece of the Oral and Intangible Heritage of Humanity in 2003.",
  strategy="Shadow plays draw the whole town to the screen: happiness and culture, and the epics they tell raise "
           "education. It needs Leather.",
  icon='A glowing white screen with the dark, lace-like shadow of a Javanese wayang figure in profile, an oil lamp '
       'flame in front. Amber, black and gold.',
  splash=None)

B(key='HZ_WATER_PUPPET_PAVILION', kind='REG', name='Water Puppet Pavilion', tech=PU, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('bFreshWater', 1)],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1)),
       ('BonusHappinessChanges', bonushappy([('BONUS_RICE', 1)]))],
  props=[('TOURISM', 1)], flav=[('CULTURE', 3), ('GROWTH', 2)],
  summary='+1 happiness, +1 culture, +1 happiness with Rice, +1 tourism; needs fresh water',
  pedia="In the villages of the Red River delta in northern Vietnam, when the rice fields were flooded, farmers made "
        "the water itself into a stage. Puppets carved from wood and lacquered, some weighing up to fifteen "
        "kilograms, glide over a pool, worked by rods and strings hidden under the water by up to eight puppeteers "
        "who stand waist-deep behind a screen of split bamboo made to look like the front of a temple. An orchestra "
        "plays and singers tell the story, and the jester Teu, a laughing boy in a loincloth, mocks greedy officials. "
        "The skits show the farming year: harvests, fishing and festivals. A stele of 1121 at the Long Doi pagoda, "
        "set up under King Ly Nhan Tong, describes a water puppet show held for the king's birthday; it is the oldest "
        "written record of the art.",
  strategy="A pond theatre for farming towns: happiness and culture, and more happiness where rice is grown. It "
           "needs fresh water.",
  icon='A small red-roofed water pavilion with a bamboo screen, a lacquered wooden puppet of a laughing boy rising '
       'from the water in front of it. Red, gold lacquer and green water.',
  splash=None)

# ------------------------------------------------------------------ Mystery Plays (Medieval, cost column 45)
B(key='HZ_PAGEANT_HOUSE', kind='REG', name='Pageant House', tech=MP, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_GUILD_HALL']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 2))],
  props=[('TOURISM', 2)], flav=[('CULTURE', 4), ('GOLD', 2), ('RELIGION', 2)],
  summary='+1 happiness, +1 gold, +2 culture, +2 tourism; needs a Guild Hall',
  pedia="A medieval mystery play needed a stage that could travel. At York each craft guild owned and decorated its "
        "own pageant, a wagon stage for its episode of the cycle, and on Corpus Christi day the wagons were drawn "
        "through the streets to twelve playing stations marked by the city's banners. Between festivals the wagons "
        "had to be kept somewhere: the city's records of the late fourteenth century already mention a house where "
        "three of the Corpus Christi pageants were stored, and later the pageant houses stood together on Toft Green "
        "inside the walls, which the people of York also called Pageant Green. In 1415 the common clerk Roger Burton "
        "wrote down the order of the "
        "pageants, guild by guild. The guilds organised and paid for the plays and acted in them, and the city let "
        "its pageant houses to them.",
  strategy="The guilds' own stage brings happiness, gold, culture and visitors. It needs a Guild Hall and opens the "
           "way to the York Mystery Plays.",
  icon='A tall plain timber shed with big double doors open, the painted front of a pageant wagon showing inside. '
       'Weathered oak, red and gold.',
  splash=None)

B(key='HZ_NOH_STAGE', kind='REG', name='Noh Stage', tech=MP, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_MASK_DANCE_GROUND']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 3)),
       ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 1)]))],
  props=[], flav=[('CULTURE', 5), ('RELIGION', 1)],
  summary='+1 happiness, +3 culture, 1 Artist slot; needs a Mask Dance Ground',
  pedia="Noh is played on a stage of unfinished Japanese cypress, almost without decoration. A roof on four pillars "
        "stands over it even when the stage is built inside a hall, a form taken from the worship and dance "
        "pavilions of Shinto shrines, and each pillar has its own name. On the back wall a single green pine tree is "
        "painted, and a narrow bridge, the hashigakari, runs off to one side; the actors enter along it. The drama "
        "was shaped in the fourteenth century by Kan'ami and his son Zeami, who drew on older song and dance, among "
        "them the dengaku of the rural harvest festivals, and whose troupe won the patronage of the shogun Ashikaga "
        "Yoshimitsu. In the Edo period the shogun, the great lords and rich townsmen kept Noh as an aristocratic art. "
        "It was inscribed as Nogaku theatre on UNESCO's list of the intangible heritage of humanity in 2008.",
  strategy="A stage for a masked and solemn drama: culture, happiness and an Artist. It needs a Mask Dance Ground in "
           "the city, for Noh grew out of older festival dances.",
  icon='A Noh stage of pale wood under its own curved temple-like roof on four pillars, a green pine painted on the '
       'back wall. Pale cypress, dark roof, pine green.',
  splash=None)

# ------------------------------------------------------------------ Stagecraft (Renaissance, cost column 51)
B(key='HZ_SCENE_PAINTERS_LOFT', kind='REG', name="Scene Painters' Loft", tech=SC, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 1, 2), gates=[('Bonus', 'BONUS_DYE'), ('PrereqInCityBuildings', blist(['BUILDING_THEATRE']))],
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[], flav=[('CULTURE', 4), ('PRODUCTION', 2)],
  summary='+3 culture, 1 Engineer slot; needs a Theatre and Dye',
  pedia="Behind the illusion of the baroque stage stood a workshop. Its painters laid out streets, palaces and "
        "forests in perspective on canvas flats and backcloths, and its carpenters built the wings and the machines "
        "that moved them. Nicola Sabbatini's handbook of 1638 taught how to change scenes with angled wings, turning "
        "prisms and sliding shutters, how to make waves and clouds and how to dim the lights of the whole stage. "
        "Giacomo Torelli, called the great magician on the stages of Venice and Paris, replaced crews of up to "
        "sixteen stagehands with one machine beneath the stage; his machines in Paris were destroyed, but his "
        "drawings survived to be printed in Diderot's Encyclopedie. In London Philip James de Loutherbourg, whom "
        "David Garrick engaged for Drury Lane in 1771, lit painted transparencies and coloured slides to make the "
        "moon rise and green trees turn russet.",
  strategy="The workshop behind the scenery adds culture and an Engineer to a city with a Theatre. It needs Dye for "
           "its paints.",
  icon='A huge painted backcloth of a perspective street hanging on a frame, a long-handled brush and a pot of paint '
       'in front. Ochre, sky blue and stone grey.',
  splash=None)

B(key='HZ_TEATRO_OLIMPICO', kind='WW', name='Teatro Olimpico', tech=SC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SCENE_PAINTERS_LOFT']))],
  eff=[('CommerceChanges', commerce(0, 0, 5))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_THEATRE', (0, 0, 1))]))],
  gp=('UNIT_ARTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 6)], flav=[('CULTURE', 6), ('SCIENCE', 2)], nuke=True,
  summary='+5 culture (doubles), every Theatre +1 culture, +10 education, +6 tourism, Great Artist points; needs pop 6 '
          "and a Scene Painters' Loft",
  pedia="The Accademia Olimpica of Vicenza, a learned society founded in 1555, commissioned its theatre from Andrea "
        "Palladio. Work began early in 1580, and Palladio died that August; his son Silla oversaw the building at "
        "first, and Vincenzo Scamozzi completed it, with the entrance arch and the stage set. Behind the arches of "
        "the richly sculpted stage front Scamozzi built seven streets of Thebes in false perspective, which seem to "
        "run far back into the city. The theatre opened on 3 March 1585 with Sophocles' Oedipus the King, with music "
        "by Andrea Gabrieli. Its seven painted streets are the oldest stage set still in existence, and since 1994 "
        "the theatre has been part of the World Heritage site of the City of Vicenza and the Palladian Villas of the "
        "Veneto.",
  strategy="The model of the perspective stage brings lasting culture, education, visitors and Great Artists, and "
           "every Theatre you own gains culture. It needs a Scene Painters' Loft.",
  icon='The sculpted classical stage front of the Teatro Olimpico with its central arch opening onto a street that '
       'runs away in steep perspective. Warm stone, white stucco, gold.',
  splash="Inside the Teatro Olimpico at Vicenza in 1585: a steep half-oval of wooden tiers under a painted sky ceiling "
         "faces a richly sculpted stage front of columns, niches and statues; through its great central arch a street "
         "of Thebes runs away in false perspective, lit by many small oil lamps. Actors in classical robes play "
         "Oedipus on the stage while gentlemen of the Academy watch. Warm stone, white stucco, gold and candle light.")

B(key=CAPSTONE, kind='NW', name='Comedie-Francaise', tech=SC, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 1, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_SCENE_PAINTERS_LOFT', 2), ('BUILDING_HZ_PAGEANT_HOUSE', 2),
                                           ('BUILDING_HZ_SHADOW_THEATRE', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 4)),
       ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 2)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SCENE_PAINTERS_LOFT', (1, 0, 1)),
                                               ('BUILDING_HZ_PAGEANT_HOUSE', (0, 0, 1)),
                                               ('BUILDING_HZ_SHADOW_THEATRE', (0, 0, 1))]))],
  gp=('UNIT_ARTIST', 1), props=[('TOURISM', 4)], flav=[('CULTURE', 6), ('GOLD', 2)], nuke=False, tradition=True,
  summary="capstone: every Scene Painters' Loft +1 gold +1 culture, every Pageant House and Shadow Theatre +1 culture; "
          "+4 culture, 2 Artist slots, Great Artist points, +4 tourism, the Tradition of the Stage for units trained "
          "here; needs 2 Scene Painters' Lofts, 2 Pageant Houses and 2 Shadow Theatres",
  pedia="After Moliere died in 1673, his actors joined those of the Theatre du Marais to play at the Hotel Guenegaud, "
        "and in 1680 a decree of Louis XIV merged that company with its rival at the Hotel de Bourgogne. The new "
        "company, still called the House of Moliere, is the oldest theatre company in the world that is still "
        "active. Its regular members, the societaires, receive a pension after twenty years of service, and the "
        "pensionnaires are salaried actors who may become societaires after some years. On 31 May 1799 the new "
        "government of France gave the company the Salle Richelieu in the rue de Richelieu in Paris, and it has "
        "played there ever since.",
  strategy="The crown of the Stage: every Scene Painters' Loft, Pageant House and Shadow Theatre you own adds culture, "
           "and units trained in its city carry the Tradition of the Stage. It needs two of each. A National Wonder.",
  icon='A theatrical laurel wreath around a pair of comic and tragic masks under a royal crown. Gold, crimson and '
       'black.',
  splash='The red-and-gold auditorium of the Salle Richelieu in Paris seen from the stage: tiers of boxes, a great '
         'chandelier, an audience in evening dress. On the stage the company in costumes of the age of Louis XIV '
         'takes its bow beside a bust of Moliere. Crimson velvet, gold and warm light.')

# ------------------------------------------------------------------ Mystery Plays wonder
B(key='HZ_YORK_MYSTERY_PLAYS', kind='WW', name='York Mystery Plays', tech=MP, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[pop_once(5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_PAGEANT_HOUSE']))],
  eff=[('CommerceChanges', commerce(0, 0, 4))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_GUILD_HALL', 1), ('BUILDING_HZ_PAGEANT_HOUSE', 1)]))],
  gp=None, props=[('TOURISM', 5)], flav=[('CULTURE', 5), ('RELIGION', 3)], nuke=True,
  summary='+4 culture (doubles), +1 happiness in every city with a Guild Hall and in every city with a Pageant House, '
          '+5 tourism; needs pop 5 and a Pageant House',
  pedia="For nearly two hundred years the city of York played the history of the world in a single day. On the feast "
        "of Corpus Christi, a Thursday between late May and late June, the craft guilds each staged one episode of a "
        "cycle of forty-eight pageants, from the Creation to the Last Judgement, on wagons that moved from one playing "
        "station to the next. The plays are on record from 1376, and a complete manuscript, written probably between "
        "1463 and 1477, is now in the British Library. After the feast was abolished in 1548 the cycle was cut to suit "
        "the reformed Church, and in 1569 the plays were suppressed. They returned in 1951, during the Festival of "
        "Britain, on a fixed stage among the ruins of St Mary's Abbey in the Museum Gardens, directed by E. Martin "
        "Browne.",
  strategy="The guild city's great festival brings lasting culture and visitors, and every city with a Guild Hall or a "
           "Pageant House is happier. It needs a Pageant House.",
  icon='A decorated pageant wagon in a narrow medieval street, the gate of Hell as a dragon mouth on its stage. Red, '
       'gold and timber brown.',
  splash='A narrow street of timber-framed houses in medieval York at dawn on Corpus Christi day: a painted pageant '
         'wagon with a Heaven of gold stars above and a stage below has stopped at a playing station marked by the '
         'city banner, guildsmen in costume play the Creation while townspeople crowd the street and lean from upper '
         'windows; the towers of the Minster rise behind. Red, gold, timber brown and morning blue.')

# ------------------------------------------------------------------ Variety Theatre (Industrial, cost column 70)
B(key='HZ_MUSIC_HALL', kind='REG', name='Music Hall', tech=VT, adv='ADVISOR_CULTURE',
  sizes=(2, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_TAVERN', 'BUILDING_PUB', 'BUILDING_SALOON']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(3, 0, 2)),
       ('SpecialistCounts', specialists([(ATHLETE, 1)])),
       ('UnitCombatFreeExperiences', ucxp([('UNITCOMBAT_ENTERTAINER', 2)]))],
  props=[('CRIME', 2)], flav=[('CULTURE', 4), ('GOLD', 4)],
  summary='+2 happiness, +3 gold, +2 culture, 1 Athlete slot, +2 experience for entertainers trained here, +2 crime; '
          'needs a Tavern, Pub or Saloon',
  pedia="The music hall grew out of the singing saloons of London's public houses. In 1849 Charles Morton bought the "
        "Canterbury Arms in Lambeth, in 1852 he built a hall for seven hundred people beside it, and the larger New "
        "Canterbury opened in 1856; Morton was called the Father of the Halls. By 1865 London had thirty-two music "
        "halls seating from five hundred to five thousand people, and in 1878 there were seventy-eight large halls "
        "and some three hundred small ones. The audience drank while comic singers, male and female "
        "impersonators, mimes, trampoline acts and strongmen such as Eugen Sandow followed one another on the bill, and the "
        "halls made stars of Marie Lloyd, Dan Leno and Little Tich. In 1914 drink was moved out of London's "
        "auditoriums, and between the wars cinema, radio and the gramophone emptied the halls.",
  strategy="A noisy, profitable house of comedy and song: happiness, gold, culture, an Athlete for the strongman's "
           "turn and seasoned entertainers, at the price of some crime. It needs a Tavern, a Pub or a Saloon.",
  icon='A gaslit Victorian music hall stage with a chairman\'s table and gavel in front and a singer in a top hat. '
       'Red plush, gold and gaslight yellow.',
  splash=None)

B(key='HZ_BIG_TOP', kind='REG', name='Big Top', tech=VT, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 1), gates=[('Bonus', 'BONUS_HORSE')],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(2, 0, 1)),
       ('SpecialistCounts', specialists([(ATHLETE, 2)]))],
  props=[('TOURISM', 3)], flav=[('CULTURE', 3), ('GOLD', 3), ('GROWTH', 1)],
  summary='+2 happiness, +2 gold, +1 culture, 2 Athlete slots, +3 tourism; needs Horses',
  pedia="The modern circus began with horses. On Easter Monday 1768 Philip Astley, a former sergeant major of light "
        "dragoons, and his wife Patty gave their first show of trick riding in an open field in Lambeth. They rode in "
        "a ring, which kept the riders in the audience's view and helped them balance, and a ring forty-two feet "
        "across became the standard. Astley added a clown, acrobats, jugglers and tightrope walkers, and in 1782 "
        "Charles Dibdin and Charles Hughes opened the Royal Circus, which gave the show its name. In 1825 the "
        "American Joshuah Purdy Brown first played under a large canvas tent, and from the middle of the century "
        "touring circuses under big tops, later carried by circus trains, travelled from town to town. On 12 November 1859 Jules "
        "Leotard swung on the first flying trapeze at the Cirque Napoleon in Paris.",
  strategy="Acrobats, riders and clowns under canvas bring happiness, gold, visitors and two Athletes. It needs Horses, "
           "for the circus began as a riding show.",
  icon='A red-and-white striped circus tent with pennants on its king poles and a white horse rearing in front. Red, '
       'white and gold.',
  splash=None)

B(key='HZ_LE_CHAT_NOIR', kind='WW', name='Le Chat Noir', tech=VT, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[pop_once(8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_MUSIC_HALL']))],
  eff=[('CommerceChanges', commerce(3, 0, 6))] + culture_doubling(1) +
      [('iGreatPeopleRateModifier', 25),
       ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_SHADOW_THEATRE', 1)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 6)], flav=[('CULTURE', 6), ('GOLD', 2)], nuke=True,
  summary='+3 gold, +6 culture (doubles), +25 percent Great People, +1 happiness in every city with a Shadow Theatre, '
          'Great Artist points, +6 tourism; needs pop 8 and a Music Hall',
  pedia="On 18 November 1881 Rodolphe Salis opened a cabaret at the foot of Montmartre in Paris and called it the Black "
        "Cat. Poets and singers performed there, with Salis and the singer Aristide Bruant as masters of ceremonies, and "
        "in June 1885 it moved into the former house of the painter Alfred Stevens, in what is now the rue Victor-Masse. Its own weekly paper, Le Chat Noir, ran from "
        "1882 to 1895. Its most famous show began late in 1885 on a small puppet stage, with a white napkin for a "
        "screen: the shadow theatre of Henri Riviere, who from 1887 used figures cut from zinc, backgrounds thrown by "
        "a double magic lantern and up to twenty assistants, and who staged more than forty shadow plays, among them "
        "Caran d'Ache's L'Epopee of 1888. Theophile Steinlen drew its black cat for a touring "
        "poster in 1896; Salis died in 1897 and the cabaret closed the same year.",
  strategy="A gathering place of artists and wits brings gold, lasting culture, faster Great People and Great "
           "Artists, and every Shadow Theatre you own cheers its town. It needs a Music Hall.",
  icon='A black cat sitting upright in profile against a round orange moon, as on a Paris cabaret poster. Black, '
       'orange and cream.',
  splash='A crowded cabaret in Montmartre in the 1880s: dark panelled walls hung with paintings, a host in a frock '
         'coat at the front, and on a small lit screen above the room the silhouettes of a marching army cut from zinc '
         'pass against a coloured lantern sky while poets and painters at little tables watch with their glasses '
         'raised. Black, deep red, gaslight gold and lantern blue.')

# ------------------------------------------------------------------ Immersive Cinema (Atomic, cost column 85)
B(key='HZ_GIANT_SCREEN_CINEMA', kind='REG', name='Giant-Screen Cinema', tech=IC, adv='ADVISOR_CULTURE',
  sizes=(2, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_MOVIE_THEATRE']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(4, 0, 2)),
       ('BonusHappinessChanges', bonushappy([('BONUS_HIT_MOVIES', 1)]))],
  props=[('TOURISM', 3), ('EDUCATION', 3)], flav=[('CULTURE', 4), ('GOLD', 4)],
  summary='+2 happiness (+1 more with Hit Movies), +4 gold, +2 culture, +3 tourism, +3 education; needs a Movie Theatre '
          'and power',
  pedia="The giant-screen cinema grew out of the many-screen Labyrinth of Expo 67 in Montreal. The Canadian film makers "
        "Roman Kroitor, Graeme Ferguson and Robert Kerr, with William Shaw, founded a company in September 1967 to "
        "build a new film system. It runs 65-millimetre film sideways through camera and projector, fifteen "
        "perforations to a frame, onto screens as large as eighteen by twenty-four metres. "
        "Their first film was shown at Expo 70 in Osaka, the first permanent theatre, the Cinesphere at Ontario Place "
        "in Toronto, opened in May 1971, and in 1973 a dome theatre at a science centre in San Diego tipped the "
        "picture over the heads of the audience with a voyage to the outer planets.",
  strategy="A screen too big for any living room keeps the crowds coming: happiness, gold, culture, visitors and "
           "education. It needs a Movie Theatre and power.",
  icon='A towering cinema screen filling the whole picture with a rocket launch, tiny silhouettes of an audience '
       'below. Night blue, flame orange and white.',
  splash=None)

B(key='HZ_LABYRINTH_PAVILION', kind='WW', name='Labyrinth Pavilion', tech=IC, adv='ADVISOR_CULTURE',
  sizes=(3, 0, 2, 3),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_GIANT_SCREEN_CINEMA']))],
  eff=[('CommerceChanges', commerce(0, 5, 8))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_GIANT_SCREEN_CINEMA', (2, 0, 1))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 10)], flav=[('CULTURE', 6), ('SCIENCE', 3)], nuke=True,
  summary='+5 research, +8 culture (doubles), every Giant-Screen Cinema +2 gold +1 culture, +10 tourism, Great '
          'Engineer points; needs pop 10 and a Giant-Screen Cinema',
  pedia="At Expo 67 in Montreal the National Film Board of Canada built the Labyrinth, a pavilion of five storeys "
        "made for a single film experience, In the Labyrinth, by Roman Kroitor, Colin Low and Hugh O'Connor. Visitors "
        "passed through three halls. In the first they looked down from eight balconies, four storeys high, at two "
        "great screens of 70-millimetre film, with five sound systems and 288 loudspeakers; the second was a maze; in "
        "the third five screens in the form of a cross surrounded them. In 1967 the pavilion gave 5,545 shows to "
        "1,324,560 people. Kroitor then joined Graeme Ferguson, Robert Kerr and William Shaw in the company that "
        "created the giant-screen film system, and the Labyrinth is remembered as its forerunner. In 2007, for the "
        "fortieth anniversary of Expo 67, the Film Board and the Cinematheque quebecoise held an exhibition about it.",
  strategy="The experiment that gave the world the giant screen brings research, lasting culture, visitors and Great "
           "Engineers, and every Giant-Screen Cinema you own earns more. It needs a Giant-Screen Cinema.",
  icon='A dark modern pavilion with sharp angular walls, light spilling from a slit entrance, the outline of a maze '
       'on its facade. Charcoal, white and electric blue.',
  splash='Inside the first hall of the Labyrinth at Expo 67: visitors in 1960s clothes lean over the rails of balconies '
         'stacked four storeys high around a deep shaft, looking at two vast glowing film screens filled with a '
         'sunlit landscape. Dark walls, film light gold and blue.')

B(key='HZ_CINEMATHEQUE_FRANCAISE', kind='NW', name='Paris Film Archive', tech=IC, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_MOVIE_THEATRE']))],
  eff=[('CommerceChanges', commerce(0, 2, 4)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_MOVIE_THEATRE', (0, 0, 1))]))],
  gp=('UNIT_ARTIST', 1), props=[('EDUCATION', 10)], flav=[('CULTURE', 5), ('SCIENCE', 2)], nuke=False,
  summary='+2 research, +4 culture, every Movie Theatre +1 culture, +10 education, Great Artist points; needs a Movie '
          'Theatre',
  pedia="In 1936 Henri Langlois, Georges Franju and Jean Mitry founded the Cinematheque Francaise in Paris to collect "
        "and show the films of the past. With Lotte Eisner, Langlois built one of the largest archives of films and "
        "film objects in the world and screened its treasures night after night. Among his audience were the young "
        "critics who became the directors of the New Wave, Truffaut, Godard, Rivette, Chabrol and Resnais among them, "
        "and they learned much of their craft in its seats. In February 1968 the government removed Langlois from "
        "its management; film makers at home and abroad, Charles Chaplin and Stanley Kubrick among them, protested, "
        "and he was reinstated in April. Since 2005 the Cinematheque has kept its cinemas and its museum of the "
        "cinema in a building by Frank Gehry in the rue de Bercy.",
  strategy="The memory of the cinema brings research, culture, education and Great Artists, and every Movie Theatre "
           "you own gains culture. It needs a Movie Theatre.",
  icon='A film reel and a strip of old nitrate film curling out of an archive can, the grey roofs of Paris '
       'behind. Silver, sepia and black.',
  splash='A small crowded screening room of the Cinematheque in the 1950s: rows of young people in raincoats and '
         'scarves lean forward toward a flickering silent film on the screen, while at the back a heavy-set man in a '
         'dark suit stands among stacked film cans. Grey, sepia and the white beam of the projector.')

# ---------------------------------------------------------------- re-home proposals
# rehome_check.py does not know round-8 technologies (exit 3, "not a technology of the game or of the round-7
# plan"); the verdicts below are the same test done by hand (notes_CS.md "Re-homes" shows the work).
REHOME = [
    ('UNIT_HZ_VAUDEVILLE_TROUPE', 'unit', 'TECH_GAS_LIGHTING', VT,
     'The Vaudeville Troupe IS the subject of Variety Theatre. VERDICT (manual; rehome_check.py cannot read round-8 '
     'technologies): SAFE-LATER (cost column 64 -> 70; no unit upgrades into it, no building, unit, project or Python '
     'file names it; it still upgrades to the Celebrity)'),
]

# Considered and NOT proposed (later moves that strand something): see notes_CS.md.

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_ARTIST', "Kan'ami", 'Japanese actor and playwright, 1333-1384; shaped Noh, patronised by the shogun Yoshimitsu from 1374'),
    ('UNIT_ARTIST', 'Zeami', 'Japanese actor, playwright and theorist of Noh, c. 1363-c. 1443; the Fushikaden'),
    ('UNIT_GREAT_ENGINEER', 'Sebastiano Serlio', 'Italian architect, 1475-c. 1554; perspective stage scenes in the second book of his treatise (Paris 1545)'),
    ('UNIT_GREAT_ENGINEER', 'Inigo Jones', 'English architect and masque designer, 1573-1652; movable scenery and the proscenium arch in England'),
    ('UNIT_GREAT_ENGINEER', 'Nicola Sabbatini', 'Italian architect, 1574-1654; Pratica di fabricar scene e macchine ne\' teatri (1638)'),
    ('UNIT_GREAT_ENGINEER', 'Giacomo Torelli', 'Italian stage engineer, 1608-1678; scene-changing machine at the Teatro Novissimo, Venice 1641'),
    ('UNIT_ARTIST', 'Philip James de Loutherbourg', 'painter and scene designer, 1740-1812; Drury Lane from 1771, the Eidophusikon 1781'),
    ('UNIT_MERCHANT', 'Charles Morton', 'English music-hall manager, 1819-1904; the Canterbury Hall (1852), "Father of the Halls"'),
    ('UNIT_MERCHANT', 'Rodolphe Salis', 'French cabaret owner, 1851-1897; founded Le Chat Noir (1881)'),
    ('UNIT_ARTIST', 'Lotte Reiniger', 'German animator, 1899-1981; silhouette film The Adventures of Prince Achmed (1926)'),
    ('UNIT_GREAT_ENGINEER', 'Fred Waller', 'American inventor, 1886-1954; Cinerama (1952)'),
    ('UNIT_ARTIST', 'Henri Langlois', 'French film archivist, 1914-1977; co-founder of the Cinematheque Francaise (1936)'),
]

HINTS = [
    "The Comedie-Francaise, the crown of the Stage, needs Scene Painters' Lofts, Pageant Houses and Shadow Theatres "
    "in your empire and makes all three earn more culture; units trained in its city carry the Tradition of the Stage.",
    "The Music Hall and the Big Top are where the Stage employs Athletes, and a Noh Stage can only be built in a city "
    "that already has a Mask Dance Ground.",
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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    # ROUND8_GUIDE 4.3 / NT capstone_tag_NT.md: FreePromoTypes immediately before MapCategoryTypes (schema order)
    if e.get('tradition') and USE_TRADITION:
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', TRADITION)])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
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
        L.append(('iConquestProb', 75))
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
    return sorted(PLAN_CS, key=lambda x: float(PLAN_CS[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CS[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CS if t not in TECHS] + [t for t in TECHS if t not in PLAN_CS]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    count = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CS (round 8 "Crescendo", thread "the Stage"): theatre and spectacle - %d ordinary '
           'buildings, %d World Wonders, %d National Wonders (capstone %s) -->' % (
               count['REG'], count['WW'], count['NW'], 'BUILDING_' + CAPSTONE),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CS, 'Modules', 'Horizons', 'Horizons_CS_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CS, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CS_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CS, 'techs_CS.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CS[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CS, 'art_CS.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CS, 'rehome_CS.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CS, 'gp_names_CS.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CS, 'hints_CS.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(text_entries()), len(art) - 1,
             len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-30s %-24s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
