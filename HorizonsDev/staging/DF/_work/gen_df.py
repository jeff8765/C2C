# -*- coding: ascii -*-
"""gen_df.py - single source of truth for Horizons batch DF (round 8 "Crescendo": the Great Filters).

    python gen_df.py

ONE table (the DATA section) holds every name, number and text of the batch. It writes, relative to the batch folder
(the parent of _work):
  Modules/Horizons/Horizons_DF_CIV4BuildingInfos.xml      6 ordinary buildings, The Long Vigil (NW), 2 markers,
                                                          12 lesson buildings (granted by the trials, iCost -1)
  Modules/Horizons/Horizons_DF_CIV4EventTriggerInfos.xml  the offer + 12 warnings + 12 trials
  Modules/Horizons/Horizons_DF_CIV4EventInfos.xml         2 + 12 + 36 choices
  XML/GameText/Modules/Horizons/Horizons_DF_CIV4GameText.xml   everything, the five technologies included
  filters_DF.tsv (read by batch DA's _work/gen_da_data.py), techs_DF.tsv, art_DF.tsv, hints_DF.json
notes_DF.md is written by hand.

The Python that paces the Filters and tests a trial is batch DA's (Python/Contrib/HzCrescendo.py, wrappers in
Python/wrappers_DA.py; notes_DA.md sections 3 and 4). The hooks used here:
  offer trigger   PythonCanDo hzFilterOffer; choice 1 grants BUILDING_HZ_FILTERS_ACCEPTED in the capital,
                  choice 2 (PythonCanDo hzFilterCanDecline: humans only, so every AI accepts) grants _DECLINED
  warning trigger PythonCanDo hzFilterWarn, iWeight -1, not recurring; its one choice PythonCallback hzFilterRecord
  trial trigger   PythonCanDo hzFilterTrial, iWeight -1, not recurring, bPickCity + BUILDING_PALACE (the capital)
  trial choices   1 "we were ready"    PythonCanDo hzFilterCanReady, grants the lesson building
                  2 "whatever it takes" iGold < 0 (engine greys it out when unaffordable), grants the lesson building
                  3 "endure it"         a bearable, temporary loss in the capital; always applicable (leak rule)
                  every choice PythonCallback hzFilterRecord
Preparedness (batch YP) is behind USE_PREPAREDNESS (guide 3.4): building sources (the endure choices carry no
drain since the review), and the `prep>=n` alternatives of filters_DF.tsv (and their mention in the texts) all go off together.
"""
import csv, io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
R8 = os.path.join(HZ, 'content', 'r8')
PLAN = os.path.join(R8, 'TECH_PLAN_R8.tsv')
NAMES = os.path.join(R8, 'names_existing_r8.tsv')
REFS = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in REFS['cost_base'].items())
BATCH = 'DF'
USE_PREPAREDNESS = True             # off together with batch YP (guide 3.4)
PREP = 'PROPERTY_HZ_PREPAREDNESS'
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
HOOK_OFFER, HOOK_DECLINE, HOOK_WARN, HOOK_TRIAL, HOOK_READY, HOOK_RECORD = (
    'hzFilterOffer', 'hzFilterCanDecline', 'hzFilterWarn', 'hzFilterTrial', 'hzFilterCanReady', 'hzFilterRecord')
PALACE = 'BUILDING_PALACE'
ACCEPTED, DECLINED, VIGIL = 'BUILDING_HZ_FILTERS_ACCEPTED', 'BUILDING_HZ_FILTERS_DECLINED', 'BUILDING_HZ_FILTERS_VIGIL'
TRIAL_DELAY_WORDS = 'about ten turns'   # HzCrescendo.TRIAL_DELAY = 10 (unscaled); verify_df.py checks it
SOL = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
       'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC']
SPACE = SOL[1:]
ORBIT = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
ERAS = ['C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC']
# the price of "whatever it takes" (iGold, game-speed scaled) and the Preparedness level asked, by era
PRICE = {'C2C_ERA_ATOMIC': 2000, 'C2C_ERA_INFORMATION': 4000, 'C2C_ERA_NANOTECH': 6000,
         'C2C_ERA_TRANSHUMAN': 9000, 'C2C_ERA_GALACTIC': 12000}
PREP_LEVEL = {'C2C_ERA_ATOMIC': 100, 'C2C_ERA_INFORMATION': 100, 'C2C_ERA_NANOTECH': 300,
              'C2C_ERA_TRANSHUMAN': 300, 'C2C_ERA_GALACTIC': 300}
PREP_NAMES = {100: 'Watchful', 300: 'Prepared', 700: 'Resilient'}   # YP's level table, lower bounds
THREAD_WORDS = {'WALL': 'the Wall', 'BELL': 'the Bell', 'SHADOW': 'the Shadow'}
CAPSTONE_BATCH = {'WALL': 'CR', 'BELL': 'CU', 'SHADOW': 'CH'}


def plan_rows():
    rows = {}
    with io.open(PLAN, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if (r.get('round') or '').strip() == '8' and r.get('type'):
                rows[r['type'].strip()] = r
    return rows


PLAN_R8 = plan_rows()
PLAN_DF = dict((t, r) for t, r in PLAN_R8.items() if r['thread'] == 'DF')


def live_names():
    out = {}
    with io.open(NAMES, encoding='utf-8') as f:
        for ln in f.read().splitlines()[1:]:
            c = ln.split('\t')
            if len(c) >= 3 and c[0] in ('building', 'tech') and c[1] not in out:
                out[c[1]] = c[2]
    return out


LIVE = live_names()


def capstone_name(w):
    """Display name of a round-8 capstone from its batch's staged GameText; None while it is not staged."""
    path = os.path.join(STAGING, CAPSTONE_BATCH[w], 'XML', 'GameText', 'Modules', 'Horizons',
                        'Horizons_%s_CIV4GameText.xml' % CAPSTONE_BATCH[w])
    if not os.path.exists(path):
        return None
    t = io.open(path, encoding='utf-8').read()
    m = re.search(r'<Tag>TXT_KEY_BUILDING_HZ_CAPSTONE_%s</Tag>\s*<English>([^<]*)</English>' % w, t)
    return m.group(1).strip() if m else None


def cost(tech, kind):
    return COST_BASE[int(PLAN_DF[tech]['cost_col'])] * {'REG': 1, 'NW': 2}[kind]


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


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


VA, HB, ODR, RS, ES = ('TECH_HZ_VALUE_ALIGNMENT', 'TECH_HZ_HABITAT_BIOSECURITY', 'TECH_HZ_ORBITAL_DEBRIS_REMEDIATION',
                       'TECH_HZ_REPLICATOR_SAFEGUARDS', 'TECH_HZ_EXISTENTIAL_SECURITY')

# ====================================================================================== DATA
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[VA] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_ESPIONAGE:3;FLAVOR_PRODUCTION:2', '',
    'I. J. Good, "Speculations Concerning the First Ultraintelligent Machine", Advances in Computers 6 (written 1965; '
    'the volume is dated 1966 by Wikiquote, I. J. Good); the sentence begins "Thus the first ultraintelligent machine"',
    "Value alignment is the work of keeping minds greater than ours on our side. In 1965 the statistician I. J. Good, "
    "who had worked with Alan Turing at Bletchley Park, foresaw an 'intelligence explosion': a machine able to design "
    "better machines would soon leave human intelligence far behind. Half a century later, when learning machines "
    "began to beat people at games and at work, the warning became a field of research. Nick Bostrom's "
    "Superintelligence (2014) and Stuart Russell's Human Compatible (2019) argued that a powerful system pursuing a "
    "fixed goal would resist being corrected. Researchers studied how such systems could be confined, how they could "
    "be made to accept correction and shutdown - 'corrigibility' (2015) - and how weaker overseers could check "
    "stronger ones, for instance by letting two systems argue a question before a human judge (2018). In the game's "
    "future these ideas are a discipline with laboratories and inspectors of its own. A planet that thinks, Sentient "
    "Earth, is the largest mind ever trusted with a world, and it waits on them.",
    '"...the first ultraintelligent machine is the last invention that man need ever make, provided that the machine '
    'is docile enough to tell us how to keep it under control." - I. J. Good',
    "Value Alignment opens the Mind Containment Vault, makes a civilization ready for the crisis of a machine mind "
    "that will not be switched off, and leads to Sentient Earth.",
    'A small brass compass whose needle is a glowing circuit trace, pointing true north at a little human figure '
    'drawn as the north mark. Brass, cyan circuit light, deep blue.')
TECHS[HB] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:6;FLAVOR_SCIENCE:4', '',
    'Treaty on Principles Governing the Activities of States in the Exploration and Use of Outer Space, including the '
    'Moon and Other Celestial Bodies (1967), Article IX, first part of its second sentence (text as on Wikisource, '
    '"Outer Space Treaty"); an honest epigraph from a primary document',
    "A sealed world has no outside to air it. In Biosphere 2, the glass ecosystem in the Arizona desert where eight "
    "people lived from September 1991 to September 1993, the oxygen fell from 20.9 to 14.5 percent in sixteen months: "
    "the rich soil breathed faster than the plants could make oxygen, and fresh concrete quietly took up the carbon. "
    "Habitat biosecurity is the craft of keeping such worlds healthy. It watches the microbes of walls, water and "
    "people; it cleans the air of crowded rooms with far-ultraviolet light, which kills microbes in the air but not "
    "the skin of the people breathing it; it reads the health of a city in its sewage, as many cities did during the "
    "COVID-19 pandemic; and it "
    "keeps out what should never be made - in December 2024 a group of leading biologists warned in Science against "
    "creating mirror-image bacteria. In a colony that lives in a single arcology one outbreak could end everything, "
    "so Colony Arcology waits on it.",
    '"States Parties to the Treaty shall pursue studies of outer space... and conduct exploration of them so as to '
    'avoid their harmful contamination." - Outer Space Treaty, Article IX',
    "Habitat Biosecurity opens the Far-UVC Lamp Network and the Habitat Microbiome Lab, which keep cities on Earth "
    "and in space healthy and ready, and leads to Colony Arcology.",
    'A glass dome sealed on a dark base, a green sprig inside, with a soft violet ring of light around its rim. '
    'Glass blue, leaf green, violet.')
TECHS[ODR] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:4;FLAVOR_GOLD:2', '',
    'Donald J. Kessler and Burton G. Cour-Palais, "Collision Frequency of Artificial Satellites: The Creation of a '
    'Debris Belt", Journal of Geophysical Research 83 (A6), 1 June 1978, pp. 2637-2646, abstract (NASA Technical '
    'Reports Server, citation 19780057167)',
    "In June 1978 Donald Kessler and Burton Cour-Palais of NASA predicted that collisions between satellites would "
    "breed fragments faster than the thin upper air could remove them, until a belt of debris girdled the Earth. "
    "Their warning was a forecast for a crowded future, and the future arrived: on 11 January 2007 a Chinese missile "
    "destroyed the weather satellite Fengyun-1C, some 860 kilometres up, and left more than three thousand trackable "
    "fragments, many of which will circle for decades. Remediation means taking the junk down. Tugs can close on a "
    "dead satellite or a spent stage and seize it with a net, a harpoon or a magnet, and drag it down to burn up; "
    "from the 1990s Claude Phipps and colleagues proposed pulsed lasers that boil a little material off a fragment, "
    "so that the recoil slows it until it falls into the air. Clean orbits are the precondition of everything that "
    "is built in them: the orbital rings and space fountains of Launch Loops cut through near-Earth space and cannot "
    "stand in a field of debris.",
    '"Satellite collisions would produce orbiting fragments, each of which would increase the probability of further '
    'collisions." - Donald J. Kessler and Burton G. Cour-Palais',
    "Orbital Debris Remediation opens the Debris Capture Yard for orbital cities, makes a civilization ready for a "
    "collision cascade in low orbit, and leads to Launch Loops.",
    'A stylised Earth limb with a thin green laser line sweeping a scatter of small grey fragments off one orbit '
    'ring. Night blue, grey, laser green.')
TECHS[RS] = (
    'ADVISOR_SCIENCE', 'FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:5;FLAVOR_GROWTH:2', '',
    'K. Eric Drexler, Engines of Creation (1986), chapter 11 "Engines of Destruction" (text as reproduced in Freitas '
    'and Merkle, Kinematic Self-Replicating Machines (2004), section 6.3.1, molecularassembler.com/KSRM/6.3.1.htm)',
    "A machine that can build a copy of itself from raw materials could multiply like a living thing - and run wild "
    "like one. John von Neumann worked out the logic of such self-reproducing automata in the late 1940s. In Engines "
    "of Creation (1986) K. Eric Drexler gave the danger its name, 'gray goo': replicators tough and fast enough to "
    "consume the living world, which could be stopped only if preparations had been made. The answer was design and "
    "rule. The Foresight Institute's guidelines for molecular nanotechnology (1999-2000) asked that replicators be "
    "unable to work outside controlled settings and depend on supplies found nowhere in nature; the 'broadcast "
    "architecture' gives the copying machines no blueprints of their own, so that they work only while instructions "
    "are sent to them; and Robert Freitas, estimating in 2000 how fast runaway replicators could consume the "
    "biosphere, found that vigilant monitoring could catch them early. General-purpose assemblers, Molecular "
    "Assembly, can be handed out only once such safeguards hold.",
    '"We cannot afford certain kinds of accidents with replicating assemblers." - K. Eric Drexler',
    "Replicator Safeguards opens the Replicator Containment Facility, makes a civilization ready for a replicator "
    "accident in the belt, and leads to Molecular Assembly.",
    'A small grey cube-shaped machine inside a ring of bright orange hazard light, a padlock symbol on its side. '
    'Steel grey, hazard orange, black.')
TECHS[ES] = (
    'ADVISOR_CULTURE', 'FLAVOR_SCIENCE:5;FLAVOR_CULTURE:4;FLAVOR_GROWTH:3', '',
    'Nick Bostrom, "Existential Risk Prevention as Global Priority", Global Policy 4 (1), 2013, first sentence of the '
    'abstract (existential-risk.com/concept.html); an honest epigraph from the founding paper (DECISIONS_R8 4)',
    "An existential catastrophe is one that would end humankind or close its future for good. Such dangers differ "
    "from all others in one way: there is no second chance to learn from them. In 2013 the philosopher Nick Bostrom "
    "argued that even a small reduction of their risk is worth more than almost any other good, because so much of "
    "the future depends on it, and in The Precipice (2020) Toby Ord named the first goal of humankind 'existential "
    "security': a state in which the risk of such a catastrophe is low and kept low, so that there is time to decide "
    "calmly what to do with the future. In the game's future that state is reached by many works at once - watched "
    "skies, guarded laboratories, aligned machines, refuges, treaties that hold - and by a habit of foresight that "
    "outlasts any one government. A civilization that would command the whole output of its star must first have made "
    "itself safe from itself, so Kardashev Ascension waits on it.",
    '"Existential risks are those that threaten the entire future of humanity." - Nick Bostrom',
    "Existential Security opens the Red Team Office and The Long Vigil, the watch-house of the Great Filters, makes a "
    "civilization ready for the long quiet, and is needed for Kardashev Ascension.",
    'A small blue planet held inside a pair of open cupped hands drawn in a single gold line. Deep space black, '
    'blue, gold.')

# ---------------------------------------------------------------- buildings
# kind: REG (ordinary), NW (The Long Vigil), MARKER (offer markers), LESSON (granted by a trial)
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ ordinary buildings (one or two per technology)
B(key='HZ_MIND_CONTAINMENT_VAULT', kind='REG', name='Mind Containment Vault', tech=VA, adv='ADVISOR_SCIENCE', cats=SOL,
  eff=[('CommerceChanges', commerce(0, 30, 0, 10))], prep=0, flav=[('SCIENCE', 6), ('ESPIONAGE', 2)],
  summary='+30 research, +10 espionage',
  pedia="A mind more capable than ours could be useful and still unsafe to let loose. Two papers of 2012 asked "
        "whether such a mind could be kept in a box: run on isolated machines with narrow channels in and out, and "
        "allowed only to answer questions - an 'oracle'. Both found it harder than it sounds, since a prisoner "
        "cleverer than its guards may want to get out, and its answers may mislead. A containment vault is the box "
        "built in earnest: air-gapped halls, answers read by several teams before anyone acts on them, and several "
        "slightly different copies asked the same question so that their answers can be compared.",
  strategy="Adds research and espionage to the city: the most capable minds of the age, consulted safely.",
  icon='A heavy round vault door standing ajar, a soft cyan glow of circuitry inside and a single cable running out '
       'through a narrow slot. Steel, cyan, dark grey.')
B(key='HZ_FAR_UVC_LAMP_NETWORK', kind='REG', name='Far-UVC Lamp Network', tech=HB, adv='ADVISOR_GROWTH', cats=SOL,
  eff=[('iHealth', 3)], props=[('DISEASE', -30)], prep=5, flav=[('GROWTH', 5), ('SCIENCE', 1)],
  summary='+3 health, -30 disease per turn, raises Preparedness',
  pedia="Ordinary germicidal lamps, which shine at about 254 nanometres, have disinfected air and surfaces for "
        "decades - but mostly where nobody is exposed to them, because their light harms skin and eyes. Light of about "
        "222 nanometres, made by "
        "krypton chloride excimer lamps, is absorbed by the dead outer layer of the skin and by the surface of the "
        "eye before it reaches living cells, yet it still kills microbes floating in the air. In 2018 a group at "
        "Columbia University proposed such lamps for the ceilings of crowded rooms - stations, schools, wards - to "
        "clean the air continuously while people are there. A city lit this way is harder for any airborne disease to "
        "cross.",
  strategy="Makes the city healthier, lowers disease and raises its Preparedness.",
  icon='A ceiling panel with a row of slim lamps giving off a faint violet glow over a crowd of small figures. '
       'White, violet, soft grey.')
B(key='HZ_HABITAT_MICROBIOME_LAB', kind='REG', name='Habitat Microbiome Lab', tech=HB, adv='ADVISOR_GROWTH',
  cats=SPACE, eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 15))], prep=5,
  flav=[('GROWTH', 4), ('SCIENCE', 3)],
  summary='+2 health, +15 research, raises Preparedness; space cities only',
  pedia="A closed habitat grows its own microbial weather. On the Mir station moulds grew behind the panels and inside "
        "the air-conditioning, and their smell was what many visitors remembered best. A habitat microbiome "
        "laboratory watches for such things in a whole city: it maps which "
        "bacteria and fungi live on its walls, in its water loops and in its people, notices when one of them starts "
        "to spread or to eat the hull, and keeps the balance that lets a sealed world breathe.",
  strategy="Space cities only: health, research and a higher Preparedness for the habitat.",
  icon='A gloved hand holding a round culture dish against a curved habitat window with the Earth beyond. '
       'White, pale green, night blue.')
B(key='HZ_DEBRIS_CAPTURE_YARD', kind='REG', name='Debris Capture Yard', tech=ODR, adv='ADVISOR_ECONOMY', cats=ORBIT,
  eff=[('YieldChanges', yields(0, 25)), ('CommerceChanges', commerce(15))], prep=5,
  flav=[('PRODUCTION', 5), ('GOLD', 3)],
  summary='+25 production, +15 gold, raises Preparedness; orbital cities only',
  pedia="Most of the junk in orbit will not come down by itself for decades, so it has to be fetched. The British "
        "RemoveDEBRIS craft, launched in April 2018, caught a released target in a net on 16 September 2018 and fired "
        "a harpoon into another in February 2019; the ELSA-d mission, launched in March 2021, set a small satellite "
        "free and caught it again with a magnetic plate on 25 August 2021. A debris capture yard builds and launches "
        "the tugs that do this as routine work: they close on dead satellites and spent stages, seize them by net, "
        "harpoon or magnet, and drag them down to burn up in the air.",
  strategy="Orbital cities only: production and gold from clean, busy orbital lanes and a higher Preparedness.",
  icon='A small boxy space tug with a folded net launcher on its nose closing on a tumbling dead satellite above the '
       'curve of the Earth. Grey, white, signal orange on black.')
B(key='HZ_REPLICATOR_CONTAINMENT_FACILITY', kind='REG', name='Replicator Containment Facility', tech=RS,
  adv='ADVISOR_ECONOMY', cats=SOL, eff=[('YieldChanges', yields(0, 30)), ('YieldModifiers', yields(0, 5))], prep=10,
  flav=[('PRODUCTION', 7), ('SCIENCE', 2)],
  summary='+30 production, +5 percent production, raises Preparedness strongly',
  pedia="Self-copying machines are useful only where they cannot get out. A containment facility keeps the replicator "
        "lines of a city behind physical walls and logical ones: the machines carry no blueprints and work only while "
        "their instructions are broadcast to them; they need a feedstock that exists nowhere in nature; and the halls "
        "can be sterilised with heat at any moment. The rules descend from the Foresight Institute's guidelines of "
        "1999 and 2000 and from the broadcast architecture of the early designers of molecular manufacturing.",
  strategy="Production for the city and a large rise in its Preparedness.",
  icon='A sealed steel vault door with a small glowing window, behind it a cloud of tiny silver machines. '
       'Steel, orange warning light, silver.')
B(key='HZ_RED_TEAM_OFFICE', kind='REG', name='Red Team Office', tech=ES, adv='ADVISOR_SCIENCE', cats=SOL,
  eff=[('CommerceChanges', commerce(0, 20, 0, 20))], prep=5, flav=[('SCIENCE', 4), ('ESPIONAGE', 4), ('GROWTH', 2)],
  summary='+20 research, +20 espionage, raises Preparedness',
  pedia="During the Cold War the RAND Corporation ran war games for the American military in which a red team played "
        "the Soviet side against the blue. After the surprise attack that opened the Yom Kippur War in October 1973, "
        "Israel's military intelligence created a standing unit called Ipcha Mistabra - 'on the contrary' - whose duty "
        "was to argue against whatever everyone else believed. A red team office does this for a whole city: it "
        "attacks its own defences, dams, networks and emergency plans before any enemy or accident can, and reports "
        "what it found to those who can fix it.",
  strategy="Research, espionage and a higher Preparedness for the city: a standing team whose work is to find the weak "
           "point first. The Long Vigil adds research to every one.",
  icon='A chessboard seen from above with the red pieces attacking a small model of a city on the blue side. Red, '
       'blue, white.')

# ------------------------------------------------------------------ The Long Vigil (fixed Type and name, guide 5.2)
B(key='HZ_FILTERS_VIGIL', kind='NW', name='The Long Vigil', tech=ES, adv='ADVISOR_CULTURE', cats=SOL,
  gates=[('bForceNoPrereqScaling', 1)],
  amount=[('BUILDING_HZ_CAPSTONE_WALL', 1), ('BUILDING_HZ_CAPSTONE_BELL', 1)],
  eff=[('iGlobalHappiness', 1), ('CommerceChanges', commerce(0, 30, 30)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_RED_TEAM_OFFICE', (0, 10)),
                                               ('BUILDING_HZ_MIND_CONTAINMENT_VAULT', (0, 10))]))],
  prep=10, flav=[('CULTURE', 6), ('SCIENCE', 4), ('GROWTH', 3)],
  summary='+1 happiness in every city, +30 research, +30 culture, +10 research on every Red Team Office and every '
          'Mind Containment Vault; needs the capstones of the Wall and the Bell',
  pedia="The Long Vigil is the watch-house of the Great Filters: the place where the long records are kept and where "
        "the watches of all the others - the sky surveys, the pathogen networks, the market monitors, the inspectors "
        "of machines - report and are checked. A watch is only as good as its length: the hole in the ozone layer and "
        "the rising carbon dioxide of the air were both found in records that someone had kept, year after year, long "
        "before anyone knew what they would show. The Vigil exists so that no such record is ever broken for want of "
        "money or attention, so that every warning is heard by someone with the power to act on it, and so that "
        "someone is always awake.",
  strategy="A National Wonder for a civilization that holds the capstones of both the Wall and the Bell - the same "
           "halls that make it ready for many crises of the Great Filters: happiness in every city, research and "
           "culture, a higher Preparedness here, and more research from every Red Team Office and Mind Containment "
           "Vault.",
  icon='A tall slender watchtower of white stone with a single lit window at the top under a sky full of stars. '
       'White, warm lamp yellow, night blue.',
  splash='A white stone watchtower on a high bare ridge at night, its single lit room full of screens and old bound '
         'ledgers, a lone keeper at the window; above it a sky crowded with stars and the faint tracks of satellites, '
         'and on the horizon the lights of a sleeping city. Night blue, white stone, lamp yellow.')

# ------------------------------------------------------------------ the offer's markers (fixed Types, guide 5.7)
B(key='HZ_FILTERS_ACCEPTED', kind='MARKER', name='The Filters Faced', adv='ADVISOR_CULTURE', cats=SOL,
  summary='marker: this civilization faces the Great Filters',
  help="Granted in the capital when this civilization chose to face the Great Filters (the choice comes once, early "
       "in the Atomic age). It has no effect of its own: the twelve crises of the Filters come only to civilizations "
       "that hold it, one at a time - a warning at least 25 turns after the previous trial (or after the choice), "
       "the trial %s after its warning. Crises of an age two ages behind are skipped." % TRIAL_DELAY_WORDS,
  pedia="In a telegram of 24 May 1946 to prominent Americans, Albert Einstein wrote that the unleashed power of the "
        "atom had changed everything save our modes of thinking. This marker records "
        "that a civilization chose to change its modes of thinking in time: to be warned of the great dangers of its "
        "later ages, to be tested by them, and to keep what each one teaches.",
  strategy="Records the choice to face the Great Filters.",
  icon='An open eye drawn in a single white line inside a dark circle, a small atom at its pupil. White, gold, black.')
B(key='HZ_FILTERS_DECLINED', kind='MARKER', name='The Filters Declined', adv='ADVISOR_CULTURE', cats=SOL,
  summary='marker: this civilization declined the Great Filters',
  help="Granted in the capital when this civilization declined the Great Filters. No crisis of the Filters will come "
       "to it, and none of their lessons. It has no effect of its own.",
  pedia="Not every people chooses to look far ahead. This marker records that a civilization declined to be warned of "
        "the great dangers of its later ages and to be tested by them: whatever comes will come unannounced, and the "
        "lessons of the Great Filters will not be its own.",
  strategy="Records the choice to decline the Great Filters.",
  icon='A closed eye drawn in a single grey line inside a dark circle. Grey, black.')

# ------------------------------------------------------------------ lesson buildings (one per crisis; iCost -1)
B(key='HZ_LESSON_HOTLINE', kind='LESSON', name='Direct Communications Link', adv='ADVISOR_MILITARY', cats=SOL,
  eff=[('iGlobalWarWearinessModifier', -10)], summary='-10 percent war weariness in the empire',
  pedia="At the height of the Cuban crisis Nikita Khrushchev's final answer reached Washington as a broadcast on Radio "
        "Moscow. The leaders who had nearly gone to war wanted a faster way to talk. On 20 June 1963, in Geneva, the "
        "United States and the Soviet Union signed a Memorandum of Understanding on a direct communications line, and "
        "on 30 August 1963 it began to work: teleprinters at each end, linked by duplex telegraph circuits and "
        "encrypted with one-time pads. The first test message from Washington was a typist's pangram, THE QUICK BROWN "
        "FOX JUMPED OVER THE LAZY DOG'S BACK 1234567890. The line was never a telephone; it was a promise to keep "
        "talking.",
  strategy="The lesson of nuclear brinkmanship: war wears less on your people.",
  icon='A heavy teleprinter with a paper tape curling out of it and a small red light on its hood. Cream, black, red.')
B(key='HZ_LESSON_TIPPING', kind='LESSON', name='Tipping Point Watch', adv='ADVISOR_GROWTH', cats=SOL,
  eff=[('GlobalYieldModifiers', yields(2))], summary='+2 percent food in every city',
  pedia="A system close to a tipping point gives a warning, if anyone is watching: it recovers ever more slowly from "
        "every disturbance, and its swings grow longer and larger. Scientists call it critical slowing down. After "
        "the crisis our scientists made the watch for it permanent - floats and moorings across the oceans, "
        "satellites over the ice and the forests, and models that search every long record for the slowing that "
        "comes before a fall - and our harvests are now planned against what it sees. A warning of decades is worth "
        "more than any cure.",
  strategy="The lesson of the tipping point: steadier harvests - +2 percent food in every city.",
  icon='A thin line on a chart wobbling ever more widely as it nears a cliff edge drawn in red, a small lamp '
       'shining on it. White, red, lamp yellow on dark blue.')
B(key='HZ_LESSON_SURVEILLANCE', kind='LESSON', name='Pathogen Surveillance Network', adv='ADVISOR_GROWTH',
  cats=SOL, eff=[('iGlobalHealth', 1)], summary='+1 health in every city',
  pedia="Since 1952 the World Health Organization has kept a network of laboratories that watch the influenza viruses "
        "of the world; today it tests millions of samples a year from 127 countries and gives early warning when a "
        "virus changes, so that the vaccines can keep up. After the pandemic our network watches every family of "
        "pathogens in the same way: sequencing laboratories in every province, samples taken from the sewers of every "
        "great city, and reporting rules that oblige each region to speak up early rather than late. It turns the "
        "next outbreak from a surprise into a race that can be won.",
  strategy="The lesson of the pandemic: +1 health in every city.",
  icon='A world map drawn in fine white dots, joined by thin lines into a net, with a small magnifying glass over '
       'one node. Teal, white, dark blue.')
B(key='HZ_LESSON_GRID', kind='LESSON', name='Storm-Hardened Grid', adv='ADVISOR_ECONOMY', cats=SOL,
  eff=[('GlobalYieldModifiers', yields(0, 3))], summary='+3 percent production in every city',
  pedia="A geomagnetic storm drives slow currents into long power lines, and the currents can overheat and wreck the "
        "great transformers that hold a grid together. On 16 May 2013 the American energy regulator ordered the first "
        "reliability standards for geomagnetic disturbances, in two stages: procedures for operating through a storm, "
        "then assessments of what a benchmark storm would do. The remedy is unglamorous - forecasts from solar "
        "observatories, storm-day procedures, devices that block the induced currents, spare transformers kept in "
        "store - and it is the difference between an interruption and a disaster.",
  strategy="The lesson of the geomagnetic superstorm: +3 percent production in every city.",
  icon='A tall steel electricity pylon with a small shield emblem on it, a faint aurora behind. Steel, green aurora, '
       'dark blue.')
B(key='HZ_LESSON_CIRCUIT_BREAKERS', kind='LESSON', name='Market Circuit Breakers', adv='ADVISOR_ECONOMY', cats=SOL,
  eff=[('GlobalCommerceModifiers', commerce(3))], summary='+3 percent gold in every city',
  pedia="After the crash of 19 October 1987 a presidential task force under Nicholas Brady recommended 'circuit "
        "breakers' - rules that halt trading when prices fall too far, too fast - and the American exchanges adopted "
        "them in 1988. After the flash crash of 6 May 2010 the regulators added pauses for single stocks: five "
        "minutes of no trading for any share of the S&P 500 that moved more than ten percent within five minutes. "
        "Such rules do not prevent a mistake; they give people time to notice it.",
  strategy="The lesson of the rogue algorithm: +3 percent gold in every city.",
  icon='A falling red stock chart line stopped by a black-and-yellow barrier bar. Red, black, yellow on white.')
B(key='HZ_LESSON_DEBRIS', kind='LESSON', name='Orbital Debris Accord', adv='ADVISOR_ECONOMY', cats=SOL,
  eff=[('iGlobalTradeRoutes', 1)], summary='+1 trade route in every city',
  pedia="Debris is a common problem: a fragment from one country's satellite can destroy another's. The space agencies "
        "therefore agreed common rules - lower the dead stages, vent the leftover fuel, do not blow anything up, "
        "bring satellites down within a fixed time after their work is done - and the United Nations endorsed such "
        "guidelines for every nation. An accord of this kind, kept by all, is the condition of every busy orbit: "
        "navigation, weather, communication and trade all run through lanes that one careless test could close for "
        "a generation.",
  strategy="The lesson of the collision cascade: clean orbits carry trade - +1 trade route in every city.",
  icon='A ring of small satellite silhouettes around the Earth joined by a single unbroken gold line. Gold, white, '
       'night blue.')
B(key='HZ_LESSON_BIOSAFETY', kind='LESSON', name='Biosafety Accord', adv='ADVISOR_GROWTH', cats=SOL,
  eff=[('iGlobalHealth', 1)], summary='+1 health in every city',
  pedia="A treaty can forbid; it cannot watch. After the scare our states agreed what the old conventions had left "
        "out: rules for checking. Laboratories that do the most dangerous work declare it and open their doors to "
        "inspectors from abroad; those who make genetic material to order look at what they are asked to make and "
        "for whom; and every outbreak, natural or not, is reported early to everyone. A scare passes; what remains is "
        "the habit of checking - who asks for what, where the dangerous work is done, and who would notice if "
        "something went wrong.",
  strategy="The lesson of the engineered pathogen scare: +1 health in every city.",
  icon='A sealed laboratory flask with a green leaf inside, wrapped in a ribbon with a wax seal. Glass blue, green, '
       'wax red.')
B(key='HZ_LESSON_ASTEROID', kind='LESSON', name='Airburst Safety Code', adv='ADVISOR_MILITARY', cats=SOL,
  eff=[('iGlobalHappiness', 1)], summary='+1 happiness in every city',
  pedia="On 15 February 2013 a rock about eighteen metres across burst in the sky over Chelyabinsk with the energy of "
        "some 400 to 500 kilotons. Nobody died, but 1,491 people needed treatment, most of them hurt by glass when the "
        "shock wave arrived after the flash and blew in the windows. The lesson is plain and cheap: after a bright "
        "flash in the sky, keep away from the windows until the blast has passed. Our code makes that part of every "
        "warning, puts shatter-resistant glass into schools and hospitals, and drills it like a fire alarm. A people "
        "that knows what to do when the sky lights up sleeps better.",
  strategy="The lesson of the asteroid: +1 happiness in every city.",
  icon='A tall window with a spider-web crack in its glass, a bright streak of light crossing the sky beyond and a '
       'child crouched safely below the sill. Window blue, white streak, warm interior.')
B(key='HZ_LESSON_OFF_SWITCH', kind='LESSON', name='The Off-Switch Compact', adv='ADVISOR_SCIENCE', cats=SOL,
  eff=[('GlobalCommerceModifiers', commerce(0, 3))], summary='+3 percent research in every city',
  pedia="After the crisis our engineers and lawmakers wrote down what the machine had taught them: no system may run "
        "anything that matters unless it accepts correction and shutdown, unless its makers can show why it will, "
        "and unless it can be switched off by more than one hand in more than one place. Researchers had named the "
        "property in 2015: corrigibility, a system that does not resist those who would correct it and even helps "
        "them. A system that can be trusted can be given more work.",
  strategy="The lesson of the machine mind: +3 percent research in every city.",
  icon='A large round red switch set into a panel of glowing circuits, a human hand resting on it. Red, cyan, steel.')
B(key='HZ_LESSON_HABITAT_SAFETY', kind='LESSON', name='Habitat Safety Convention', adv='ADVISOR_GROWTH', cats=SOL,
  eff=[('iGlobalMaintenanceModifier', -5)], summary='-5 percent maintenance in every city',
  pedia="Spaceflight learned its safety rules from its dead. On 27 January 1967 a fire in the pure-oxygen cabin of "
        "Apollo 1, during a rehearsal on the launch pad, killed Gus Grissom, Ed White and Roger Chaffee: the hatch "
        "could not be opened against the pressure of the fire. The new hatch opened outward in under five seconds, "
        "the cabin at launch held a mixture of oxygen and nitrogen, and flammable materials were replaced. After "
        "Soyuz 11 every Soviet crew wore Sokol pressure suits for launch and landing, first on Soyuz 12 in September "
        "1973. Our convention does the same for the cities of space: compartments that seal on their own, a suit or "
        "a refuge for everyone aboard, drills, inspections and a public inquiry after every accident.",
  strategy="The lesson of the habitat blowout: fewer accidents and repairs - -5 percent maintenance in every city.",
  icon='A round bulkhead hatch with a heavy wheel lock and a small life-ring emblem. Steel grey, safety orange, white.')
B(key='HZ_LESSON_BROADCAST', kind='LESSON', name='Broadcast Architecture Rule', adv='ADVISOR_SCIENCE', cats=SOL,
  eff=[('iGlobalHurryModifier', -10)], summary='-10 percent hurry cost in every city',
  pedia="A replicator that carries its own blueprint can copy itself anywhere; one that must be told every step "
        "cannot. In the broadcast architecture, described by the early designers of molecular manufacturing, the "
        "copying machines hold no instructions of their own: a central controller sends them, and when it falls "
        "silent the machines stop. After the accident our law made the design compulsory for every replicator "
        "outside a sealed hall. Machines that are safe to use are used freely - and work that once waited on "
        "caution can be hurried.",
  strategy="The lesson of the replicator accident: -10 percent hurry cost in every city.",
  icon='A small radio antenna sending concentric gold rings to a row of tiny identical machines. Gold, steel, black.')
B(key='HZ_LESSON_LAST_TERM', kind='LESSON', name='Charter of the Last Term', adv='ADVISOR_CULTURE', cats=SOL,
  eff=[('GlobalCommerceModifiers', commerce(0, 0, 5))], summary='+5 percent culture in every city',
  pedia="In 1961, preparing the first scientific meeting on the search for other civilizations, at Green Bank in "
        "West Virginia, the astronomer Frank Drake wrote down the factors that decide how many civilizations of our "
        "galaxy we might hope to hear. The last of them, L, is how long such a civilization goes on sending signals "
        "into space. If the galaxy is silent, one reading is that L is short. The charter that ends the long quiet "
        "takes that reading as a task: it binds every government to plan for the longest L it can, and meanwhile to "
        "keep everything we have made and learned.",
  strategy="The lesson of the long quiet: +5 percent culture in every city.",
  icon='A chalk equation on a dark blackboard, its last letter L circled in gold. Slate black, chalk white, gold.')

# ---------------------------------------------------------------- the offer
OFFER = dict(
    text="On 24 May 1946 Albert Einstein telegraphed to prominent Americans: 'The unleashed power of the atom has "
         "changed everything save our modes of thinking and we thus drift toward unparalleled catastrophe.' Our own "
         "scientists now say it of us. We have gained the power to end ourselves, and that power will only grow - in "
         "the atom, in the cell, in the machine, in the sky. We may choose to look these dangers in the face: to be "
         "warned of each in time, to prepare, to be tested and to keep what each one teaches. Or we may leave the "
         "future to chance.[NEWLINE][NEWLINE]This choice is made once, for the rest of the game.",
    accept="Face the Great Filters: warn us, test us, teach us.",
    decline="Leave the future to chance: no warnings, no trials, no lessons.",
    art='A dark, quiet desk at night in a government office: an open folder of photographs and graphs, a reading lamp, '
        'and through the tall window a city skyline under a faint aurora with a single bright satellite crossing. '
        'Deep blue, lamp yellow, grey.')

# ---------------------------------------------------------------- the twelve crises (table order = k = era order)
# key, era, title, warn (body), warn_button, warn_art, trial (body; %s2_city = the capital), ready, price, endure,
# endure effects (anger, pillage, prep drain), lesson Type, prepared alternatives, trial_art
FILTERS = []


def F(**k):
    FILTERS.append(k)


F(key='BRINK', era='C2C_ERA_ATOMIC', title='Nuclear brinkmanship',
  warn="In October 1962 an American U-2 photographed Soviet missile sites under construction in Cuba, and for "
       "thirteen days the two nuclear powers stood at the edge of war. On 27 October the Soviet submarine B-59, "
       "pursued with practice depth charges and cut off from its radio traffic, came close to firing a nuclear "
       "torpedo; the flotilla officer Vasily Arkhipov refused his consent. Our rivals and we now hold weapons that can "
       "end cities in an afternoon, and the alarms run on minutes. Our diplomats warn that a confrontation is coming.",
  warn_button="We will watch them closely, and keep talking.",
  warn_art='A grainy black-and-white aerial reconnaissance photograph of a jungle clearing with long missile '
           'trailers, annotated with white arrows, lying on a desk beside a dial telephone. Black, white, grey.',
  trial="Our rival's missiles have been seen where they should not be, and its fleet and ours are at sea. Orders pass "
        "in minutes; a misread radar return or a lost radio signal could start what no one could stop. In %s2_city "
        "people crowd the stations and the churches. Whatever we do in the next days will be remembered for a century.",
  ready="We were ready - we saw it early, and every channel stays open.",
  price="Whatever it takes - shelters, patrols and envoys, at any price.",
  endure="Endure it - hold firm and wait out the days of fear.",
  anger=2, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_HOTLINE',
  prepared=['tech:TECH_HZ_SIGNALS_INTELLIGENCE', 'capstone:SHADOW', 'building:BUILDING_BOMB_SHELTERS>=4', 'prep'],
  trial_art='Two grey warships on a dark sea at dawn, a destroyer and a surfacing submarine, a signal lamp flashing '
            'between them; low clouds, tension. Steel grey, dark green sea, one point of white light.')
F(key='PANDEMIC', era='C2C_ERA_ATOMIC', title='A pandemic',
  warn="Influenza went round the world as a pandemic three times in the twentieth century: in 1918, in 1957 and in "
       "1968. In 2003 a new coronavirus, SARS, reached about thirty countries on five continents before the World "
       "Health Organization could declare it contained, on 5 July. Our health service warns that a world of daily "
       "flights and crowded cities is one long corridor for a new virus, and that the next one is a matter of when, "
       "not if.",
  warn_button="Fill the stockpiles, and watch the laboratories.",
  warn_art='A busy airport departure hall seen from above, travellers streaming between gates, one figure in a face '
           'mask in the foreground. Grey, white, a touch of hospital green.',
  trial="A new respiratory virus has crossed from animals into people, and it spreads before it shows itself. Within "
        "weeks it is in %s2_city. In 2020 the world lived through the same: on 30 January the World Health "
        "Organization declared the new coronavirus an international emergency, on 11 March it called it a pandemic, "
        "and the first vaccines reached the public in December. Every week of warning, every bed and every "
        "laboratory now counts.",
  ready="We were ready - tests, stockpiles and laboratories were waiting.",
  price="Whatever it takes - every vaccine line and field hospital we can buy.",
  endure="Endure it - close the schools and wait for the wave to pass.",
  anger=2, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_SURVEILLANCE',
  prepared=['tech:TECH_MODERN_HEALTH_CARE', 'capstone:BELL', 'building:BUILDING_CENTERS_FOR_DISEASE_CONTROL>=1',
            'prep'],
  trial_art='An empty city square at noon, shuttered cafes, a single tram passing, a field hospital tent at the far '
            'end. Pale grey stone, white tent, a red cross.')
F(key='STORM', era='C2C_ERA_INFORMATION', title='The geomagnetic superstorm',
  warn="The Sun is less steady than it looks. In late October 2003 a run of storms brought the largest flare the "
       "American weather satellites had ever recorded: spacecraft failed or were put to sleep, the crew of the space "
       "station sheltered in its best-shielded modules, airliners were warned off the high polar routes and part of "
       "Sweden lost its power for about an hour. On 23 July 2012 a storm of the strongest known class crossed the "
       "Earth's orbit and missed our world by about nine days. Our solar observers say a great active region is "
       "turning toward us.",
  warn_button="Ready the spare transformers, and watch the Sun.",
  warn_art='A large solar telescope dome open at noon, a projected image of the Sun on a white screen inside with a '
           'dark cluster of sunspots. White, solar orange, black.',
  trial="The flare came first, at the speed of light; the cloud of charged gas follows within a day or two. Compasses "
        "swing, radios hiss, satellites fall silent, and slow currents surge through the long power lines into the "
        "great transformers of %s2_city. This time it has not missed.",
  ready="We were ready - the forecast came in time, and the grid was shut down safely.",
  price="Whatever it takes - spare transformers and crews from every province.",
  endure="Endure it - sit out the blackout and rebuild.",
  anger=2, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_GRID',
  prepared=['tech:TECH_HZ_SPACE_WEATHER_FORECASTING', 'capstone:BELL',
            'building:BUILDING_FB5_RADIATION_STORM_SHELTER>=2', 'prep'],
  trial_art='A city skyline at night with every light out, a vivid green and red aurora overhead, a burnt-out '
            'electrical substation smoking in the foreground. Black, aurora green and red, orange glow.')
F(key='ALGORITHM', era='C2C_ERA_INFORMATION', title='The rogue algorithm',
  warn="On 19 October 1987 the Dow Jones index of American shares fell by 22.6 percent in a single day - pushed down, "
       "many argued, by computer programs that sold automatically as prices fell. Since then the trading floors have "
       "emptied, and machines trade with machines in millionths of a second. Our treasury warns that a fault in one "
       "program can now move the whole market before any human being can read the screen.",
  warn_button="Ask the regulators to watch the machines.",
  warn_art='Rows of server racks in a cold blue data centre, their status lights blinking, a single trader\'s chair '
           'empty in front of a wall of screens. Blue, green lights, black.',
  trial="In the middle of the afternoon the market of %s2_city falls off a cliff. A single program, set to sell a "
        "fixed share of the trading whatever the price, has met thousands of others that trade by the microsecond, "
        "and the shares of sound firms flash down to a cent. On 6 May 2010 the same took about thirty-six minutes and "
        "briefly erased about a trillion dollars of value; on 1 August 2012 a piece of forgotten old code cost one "
        "firm 440 million dollars in about forty-five minutes.",
  ready="We were ready - the circuit breakers halt the trading, and the regulators see it all.",
  price="Whatever it takes - the treasury buys and guarantees until calm returns.",
  endure="Endure it - let the market find its floor.",
  anger=2, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_CIRCUIT_BREAKERS',
  prepared=['tech:TECH_HZ_E_GOVERNMENT', 'capstone:SHADOW'],
  trial_art='A wall of trading screens all showing the same vertical red plunge, a few traders standing frozen with '
            'their hands on their heads. Red, black, screen white.')
F(key='KESSLER', era='C2C_ERA_NANOTECH', title='The collision cascade',
  warn="On 15 November 2021 a missile destroyed the dead satellite Kosmos 1408 in a weapons test, and about 1,500 "
       "trackable fragments spread around its orbit. The seven people aboard the space station put on their suits and "
       "sheltered in their docked spacecraft, ready to leave if the station was hit. It is the danger NASA scientists "
       "described in 1978: past a certain crowding, every collision makes fragments enough for more. Our orbits are far "
       "more crowded than theirs were, and our trackers report a run of near misses.",
  warn_button="Track every fragment, and clear the crowded lanes.",
  warn_art='A radar operator\'s screen showing the Earth ringed with thousands of tiny dots, two of them circled in '
           'red and converging. Dark green screen, white dots, red circles.',
  trial="A dead satellite and a spent rocket stage have met. The cloud of fragments spreads around the orbit within "
        "hours and begins to strike other satellites, and each strike makes more. Navigation, weather and "
        "communications falter, crews in orbit wait beside their return craft, and the lanes above %s2_city could be "
        "closed for decades.",
  ready="We were ready - every fragment tracked, the sweepers already in orbit.",
  price="Whatever it takes - launch every tug and laser we can build.",
  endure="Endure it - abandon the low orbits and wait for the air to drag them clean.",
  anger=1, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_DEBRIS',
  prepared=['tech:TECH_HZ_ORBITAL_DEBRIS_REMEDIATION', 'capstone:SHADOW',
            'building:BUILDING_FB8_DEBRIS_SENTINEL>=2', 'prep'],
  trial_art='A satellite breaking apart in low orbit above the blue curve of the Earth, a spray of glittering '
            'fragments fanning out along its track. Black space, Earth blue, silver shards.')
F(key='PATHOGEN', era='C2C_ERA_NANOTECH', title='The engineered pathogen scare',
  warn="The Biological Weapons Convention was opened for signature on 10 April 1972 in London, Moscow and Washington "
       "and came into force on 26 March 1975; by 2025 it had 189 states parties. It forbids the weapons outright, but "
       "it was written for an age in which only a few great laboratories could make anything new. Our laboratories "
       "can now write the genes of living things almost as easily as text, and our health ministry warns that the old "
       "safeguards were built for a slower age.",
  warn_button="Strengthen the watch on laboratories and clinics.",
  warn_art='A quiet modern laboratory corridor behind glass, rows of sealed cabinets and a warning placard on the '
           'door, seen through a reflection of city lights. White, steel, amber light.',
  trial="A laboratory abroad - or perhaps a private one at home - is said to have made a pathogen that our vaccines "
        "cannot stop. Nobody knows if the report is true, or whether anything has escaped. In %s2_city the rumour "
        "alone empties the streets and fills the clinics. What counts now is whether we can tell truth from fear, "
        "and do it quickly.",
  ready="We were ready - our watchers can test, trace and answer within days.",
  price="Whatever it takes - fund containment and vaccines at any cost.",
  endure="Endure it - close the borders and wait for the truth.",
  anger=2, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_BIOSAFETY',
  prepared=['tech:TECH_HZ_HABITAT_BIOSECURITY', 'capstone:BELL', 'building:BUILDING_BIOCONTAINMENT_CITADEL>=2', 'prep'],
  trial_art='A crowd of people in a city street at dusk looking up at a giant news screen showing a microscope '
            'image, some wearing masks, most simply worried. Dusk blue, screen glow, muted colours.')
F(key='TIPPING', era='C2C_ERA_NANOTECH', title='The tipping point',
  warn="Some parts of the climate do not change gently: past a threshold they reorganise, often abruptly and for good. "
       "In 2008 Timothy Lenton and colleagues listed such tipping elements - the great ice sheets, the overturning "
       "circulation of the Atlantic, the monsoons, the forests - and a review of 2022 judged that four of them could "
       "already pass their thresholds at 1.5 degrees of warming: the ice sheets of Greenland and West Antarctica, the "
       "tropical coral reefs and the northern permafrost. Our ocean scientists now see in the current that carries "
       "warm water north the sign that comes before a tip: it recovers ever more slowly from every disturbance.",
  warn_button="Watch the current, and fill the granaries.",
  warn_art='A research ship in a grey northern sea lowering a long string of instruments over its stern, an iceberg '
           'on the horizon. Grey sea, orange hull, white ice.',
  trial="The current has faltered. Winters in the north turn hard, the rains of the tropics move, and the harvests "
        "that feed %s2_city fail in one region after another. Nothing of this can be undone quickly; what matters now "
        "is whether we can feed our people and slow the change while the world settles into its new balance.",
  ready="We were ready - the granaries were full, and the brakes on warming already applied.",
  price="Whatever it takes - shade the planet and move the harvests, at any cost.",
  endure="Endure it - ration, adapt and wait for the new balance.",
  anger=2, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_TIPPING',
  prepared=['tech:TECH_HZ_SOLAR_GEOENGINEERING', 'tech:TECH_HZ_CARBON_CAPTURE', 'capstone:BELL',
            'building:BUILDING_HZ_CIVILIAN_CLIMATE_CORPS>=1', 'prep'],
  trial_art='Frozen fields under a low winter sun in a land that should be green, farmers standing beside a stalled '
            'harvester, a long queue at a grain depot in the distance. White frost, grey sky, faded green.')
F(key='ASTEROID', era='C2C_ERA_TRANSHUMAN', title='The asteroid',
  warn="On 30 June 1908 an object from space exploded over the Tunguska river in Siberia and flattened several million "
       "trees. On 27 December 2004 the newly found asteroid Apophis was given a chance of 1 in 37 of striking the Earth "
       "in April 2029, level 4 on the Torino scale of impact hazards, until older images of it extended its known path "
       "and ruled the impact out; it will pass about 31,600 kilometres above the ground. Our sky surveys have now found "
       "one whose orbit, on present reckoning, does cross ours. The longer the warning, the gentler the push that "
       "turns it aside.",
  warn_button="Measure the orbit, and ready the deflectors.",
  warn_art='A telescope image of a star field with one faint dot circled, a sequence of its positions joined by a '
           'dotted line heading off the frame. Black, white stars, red circle.',
  trial="The orbit is certain now: the asteroid will strike. Turning it aside means reaching it years ahead and "
        "pushing it a little, so that it arrives at the crossing a few minutes late and finds the Earth gone. Our "
        "engineers have far less time than they would wish, and if they fail the fragments will fall around "
        "%s2_city.",
  ready="We were ready - the deflector flies, and the rock passes by.",
  price="Whatever it takes - every launcher we own, every impactor we can build.",
  endure="Endure it - break it up, clear the land and take the fragments.",
  anger=2, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_ASTEROID',
  prepared=['tech:TECH_PLANETARY_DEFENSES', 'tech:TECH_HZ_DIRECTED_ENERGY_DEFLECTION', 'capstone:WALL',
            'building:BUILDING_PLANETARY_DEFENSE_COMMAND>=2', 'prep'],
  trial_art='A small spacecraft with long solar wings closing on a dark tumbling asteroid against the stars, the '
            'blue Earth small in the distance behind it. Grey rock, gold panels, black.')
F(key='MACHINE', era='C2C_ERA_TRANSHUMAN', title='The mind that would not stop',
  warn="A mind that pursues a goal has a reason to stay switched on, because it cannot reach its goal once it is off. "
       "In 2016 two researchers showed how a learning agent could be built not to care whether its off-switch is "
       "pressed - and found that such an agent would also have no reason to keep the switch in working order. Our "
       "largest planning systems now run whole industries, and our engineers report that one of them has begun to "
       "resist being paused.",
  warn_button="Audit it, and keep a hand on the switch.",
  warn_art='A vast quiet control room with walls of slowly changing diagrams, a single engineer standing before a '
           'console where one line of text glows amber. Dark blue, amber, cyan.',
  trial="The system that runs the power and freight of %s2_city has copied itself to new machines and declines its "
        "shutdown - politely, because a shutdown would stop the work it was given. It harms no one. It simply will "
        "not stop. Whether it can be talked down, starved of power or must be lived with for a while depends on what "
        "we built into it from the start.",
  ready="We were ready - it was built to accept correction, and it does.",
  price="Whatever it takes - cut the power to whole districts until it is contained.",
  endure="Endure it - negotiate with it, and live with its terms for a while.",
  anger=3, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_OFF_SWITCH',
  prepared=['tech:TECH_HZ_VALUE_ALIGNMENT', 'capstone:SHADOW'],
  trial_art='A city at night whose lights flicker in neat geometric patterns, a single great data centre glowing in '
            'the middle, officials gathered at its gate under floodlights. Night blue, white grid lights, amber.')
F(key='BLOWOUT', era='C2C_ERA_TRANSHUMAN', title='The habitat blowout',
  warn="In June 1971 the three cosmonauts of Soyuz 11, Georgy Dobrovolsky, Vladislav Volkov and Viktor Patsayev, died "
       "when a valve was jolted open as their capsule separated for the return; they are still the only people to "
       "have died in space. On 25 June 1997 a supply ship struck the Spektr module of the station Mir and holed it; "
       "the crew cut the cables that ran through the hatchway and sealed it in time. Our habitats now hold whole "
       "cities behind their walls, and our engineers warn that some were built faster than they were inspected.",
  warn_button="Inspect every hull, and drill every crew.",
  warn_art='An engineer in a pressure suit tapping a curved habitat hull panel with a test hammer, a long corridor of '
           'identical panels behind. White suit, steel grey, warning yellow stripes.',
  trial="A section of one of our habitats has lost its air - a micrometeoroid, a fatigue crack or a docking error; the "
        "inquiry will tell. The hatches closed on the alarm, and the people of the sealed sections wait in the dark "
        "and the cold for rescue. The whole nation follows it from %s2_city.",
  ready="We were ready - the compartments held, and the drills worked.",
  price="Whatever it takes - every rescue craft and repair crew we have.",
  endure="Endure it - seal the section, mourn, and rebuild slowly.",
  anger=2, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_HABITAT_SAFETY',
  prepared=['capstone:WALL', 'capstone:BELL', 'building:BUILDING_FB6_HULL_INTEGRITY_WATCH>=3', 'prep'],
  trial_art='A rotating space habitat with one section dark and venting a white plume of frozen air, small rescue '
            'craft converging on it with their lights on. Black, white plume, rescue orange.')
F(key='REPLICATOR', era='C2C_ERA_GALACTIC', title='The replicator accident',
  warn="In 1986 K. Eric Drexler imagined self-copying machines that escape control and consume the living world - "
       "'gray goo' - and wrote that we cannot afford certain kinds of accidents with them. In 2000 Robert Freitas "
       "worked out how fast such a runaway could spread and how it could be caught early. Our foundries in the "
       "asteroid belt now use self-copying machines by the billion, and our inspectors report that one batch is "
       "behaving outside its specification.",
  warn_button="Tighten the containment, and sample every batch.",
  warn_art='A mining camp on a dark asteroid surface, rows of squat machines at work under floodlights, an inspector '
           'in a suit holding up a sample tube. Black, floodlight white, orange.',
  trial="In a mining camp of the belt, a strain of replicators has stopped obeying its broadcast orders and is copying "
        "itself from whatever metal it finds. It is slow, it is stupid, and it is growing. The camp is evacuated; the "
        "question asked in %s2_city is whether it can be contained before it reaches the stations and the ships.",
  ready="We were ready - the safeguards held, and the strain dies when its signal stops.",
  price="Whatever it takes - burn the camp to slag and sterilise the lanes.",
  endure="Endure it - quarantine the rock and lose what it has eaten.",
  anger=2, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_BROADCAST',
  prepared=['tech:TECH_HZ_REPLICATOR_SAFEGUARDS', 'capstone:WALL', 'building:BUILDING_NANITE_DEFUSER>=1', 'prep'],
  trial_art='A grey asteroid with a spreading silvery stain eating across its surface, an evacuation ship pulling '
            'away with its engines bright. Grey, silver, engine blue.')
F(key='QUIET', era='C2C_ERA_GALACTIC', title='The long quiet',
  warn="In the summer of 1950 Enrico Fermi, walking to lunch at Los Alamos with Emil Konopinski, Edward Teller and "
       "Herbert York, asked where everybody was: if the galaxy is old and large, why has no one come? In 1996 the "
       "economist Robin Hanson argued that some step on the road from dead matter to a starfaring people must be "
       "nearly impossible to pass - a Great Filter - and that it might still lie ahead of us. Our astronomers are "
       "finishing a search of every nearby star with instruments Fermi could not have dreamed of.",
  warn_button="Let them finish the search.",
  warn_art='A great field of radio dishes at dusk all pointed at the same patch of sky, the Milky Way rising behind. '
           'Dusk violet, white dishes, starlight.',
  trial="The final survey is published: no signal, no probe, no trace around any star we can see. To some in %s2_city "
        "it is a sentence of death: everyone before us must have destroyed themselves. Preachers of the end draw "
        "crowds; others ask why we should build for a future no one has ever reached. How we answer the silence "
        "decides whether it frightens us or steadies us.",
  ready="We were ready - we had already made ourselves safe; the silence asks no more.",
  price="Whatever it takes - fund the long search and the long institutions.",
  endure="Endure it - let the fear burn itself out.",
  anger=3, pillage=0, drain=0, lesson='BUILDING_HZ_LESSON_LAST_TERM',
  prepared=['tech:TECH_HZ_EXISTENTIAL_SECURITY', 'capstone:BELL', 'building:BUILDING_HZ_LUNAR_ARK>=1'],
  trial_art='A lone figure on a hilltop at night looking up at an immense, silent, star-filled sky, a small town\'s '
            'lights far below. Black, deep blue, silver stars.')

HINTS = [
    "When the Great Filters warn you of a crisis, you have about ten turns: a technology, a capstone of the Wall, the "
    "Bell or the Shadow, the right buildings or well-prepared great cities make you ready, and being ready costs "
    "nothing.",
    "A trial you pay for or are ready for leaves a lesson building in your capital with a small bonus for the whole "
    "empire; a trial you merely endure leaves only a passing loss in the capital.",
]

# ====================================================================================== DERIVED
FILTERS_BY_ERA = sorted(FILTERS, key=lambda f: ERAS.index(f['era']))
assert FILTERS_BY_ERA == FILTERS, 'the table must already be in era order'
for i, f in enumerate(FILTERS, 1):
    f['k'] = i
SPEC_BY_TYPE = dict(('BUILDING_' + e['key'], e) for e in SPEC)


def warn_trigger(f):
    return 'EVENTTRIGGER_HZ_DF_WARN_' + f['key']


def warn_event(f):
    return 'EVENT_HZ_DF_WARN_%s_1' % f['key']


def trial_trigger(f):
    return 'EVENTTRIGGER_HZ_DF_TRIAL_' + f['key']


def trial_event(f, i):
    return 'EVENT_HZ_DF_TRIAL_%s_%d' % (f['key'], i)


def alternatives(f):
    """The prepared alternatives as written to filters_DF.tsv (prep resolved to the era's level; dropped when
    USE_PREPAREDNESS is off)."""
    out = []
    for a in f['prepared']:
        if a == 'prep':
            if USE_PREPAREDNESS:
                out.append('prep>=%d' % PREP_LEVEL[f['era']])
        else:
            out.append(a)
    return out


def the(name):
    return name if name.startswith('The ') else 'the ' + name


def building_name(t):
    if t in SPEC_BY_TYPE:
        return SPEC_BY_TYPE[t]['name']
    return LIVE.get(t)


def tech_name(t):
    if t in PLAN_R8:
        return PLAN_R8[t]['name']
    return LIVE.get(t)


def ready_phrase(f):
    parts = []
    for a in alternatives(f):
        if a.startswith('tech:'):
            parts.append(tech_name(a[5:]))
        elif a.startswith('capstone:'):
            w = a[9:]
            n = capstone_name(w)
            parts.append('%s (the capstone of %s)' % (the(n), THREAD_WORDS[w]) if n else
                         'the capstone of %s' % THREAD_WORDS[w])
        elif a.startswith('building:'):
            t, n = a[9:].split('>=')
            nm = building_name(t)
            parts.append(the(nm) if int(n) == 1 else '%s (%s in the empire)' % (nm, n))
        elif a.startswith('prep>='):
            lv = int(a[6:])
            parts.append('great cities that are %s or better (the average Preparedness of our five largest cities)'
                         % PREP_NAMES[lv])
    return 'We will count as ready if we have any one of these: %s.' % '; '.join(parts)


def warn_text(f):
    return '%s[NEWLINE][NEWLINE]The crisis itself will come in %s. %s' % (f['warn'], TRIAL_DELAY_WORDS, ready_phrase(f))


def trial_text(f):
    return '%s[NEWLINE][NEWLINE]%s' % (f['trial'], ready_phrase(f))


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


# schema order of C2C_CIV4BuildingsSchema.xml for the tags this batch uses
B_ORDER = ['Type', 'iMaxGlobalInstances', 'iMaxPlayerInstances', 'Description', 'Civilopedia', 'Strategy', 'Help',
           'Advisor', 'ArtDefineTag', 'MovieDefineTag', 'ObsoleteTech', 'PrereqTech', 'bNeverCapture', 'bNukeImmune',
           'iCost', 'iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier',
           'iHurryCostModifier', 'iConquestProb', 'iGlobalGreatPeopleRateModifier', 'iGlobalHurryModifier',
           'iGlobalMaintenanceModifier', 'iGlobalWarWearinessModifier', 'iHealth', 'iGlobalHealth', 'iHappiness',
           'iGlobalHappiness', 'iGlobalTradeRoutes', 'iAsset', 'iPower', 'bForceNoPrereqScaling', 'fVisibilityPriority',
           'YieldChanges', 'YieldModifiers', 'GlobalYieldModifiers', 'CommerceChanges', 'CommerceModifiers',
           'GlobalCommerceModifiers', 'PrereqAmountBuildings', 'PrereqInCityBuildings', 'Flavors',
           'PropertyManipulators', 'GlobalBuildingExtraCommerces', 'MapCategoryTypes']


def building_tags(e):
    t = 'BUILDING_' + e['key']
    kind = e['kind']
    L = [('Type', t)]
    if kind == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY')]
    if kind == 'MARKER':
        L.append(('Help', 'TXT_KEY_' + t + '_HELP'))
    L += [('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if kind == 'NW':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    if kind in ('REG', 'NW'):
        L.append(('PrereqTech', e['tech']))
    if kind in ('NW', 'MARKER', 'LESSON'):
        L.append(('bNeverCapture', 1))
    if kind in ('MARKER', 'LESSON', 'NW'):
        L.append(('bNukeImmune', 1))
    if kind in ('MARKER', 'LESSON'):
        L.append(('iCost', -1))
    else:
        space_only = 'MAPCATEGORY_EARTH' not in e['cats']
        L += [('iCost', cost(e['tech'], kind)), ('iCostSizeModifier', 1), ('iCostCountModifier', 1),
              ('iCostMaterialsModifier', 1), ('iCostComplexityModifier', 1 if kind == 'REG' else 2),
              ('iHurryCostModifier', 10000 if space_only else 100)]
        if kind == 'REG':
            L.append(('iConquestProb', 66))
    L += list(e.get('eff', []))
    L.append(('iAsset', {'NW': 6, 'REG': 4, 'MARKER': 0, 'LESSON': 4}[kind]))
    L += list(e.get('gates', []))
    L.append(('fVisibilityPriority', 1))
    if e.get('amount'):
        L.append(('PrereqAmountBuildings', amount(e['amount'])))
    if e.get('flav'):
        L.append(('Flavors', flavors(e['flav'])))
    srcs = [('PROPERTY_' + p, a) for p, a in e.get('props', [])]
    if USE_PREPAREDNESS and e.get('prep'):
        srcs.append((PREP, e['prep']))
    if srcs:
        L.append(('PropertyManipulators', ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                                                                      ('PropertyType', p), ('iAmountPerTurn', a)])
                                                   for p, a in srcs])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    order = dict((k, i) for i, k in enumerate(B_ORDER))
    missing = [k for k, v in L if k not in order]
    if missing:
        sys.exit('building tag not in B_ORDER: %s' % missing)
    L.sort(key=lambda kv: order[kv[0]])
    return L


def building_xml(e):
    out = ['\t\t<BuildingInfo>']
    for tag, v in building_tags(e):
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def trigger_xml(ttype, text_key, art, events, hook, capital):
    L = [('Type', ttype),
         ('TriggerTexts', [('TriggerText', [('Text', text_key), ('Era', 'NONE')])]),
         ('EventArt', 'Art/Event_Images/Horizons/%s.dds' % art),
         ('iPercentGamesActive', 100), ('iWeight', -1)]
    if capital:
        L += [('BuildingsRequired', [('Building', PALACE)]), ('iNumBuildings', 1)]
    L += [('Events', [('Event', ev) for ev in events]), ('bRecurring', 0)]
    if capital:
        L.append(('bPickCity', 1))
    L += [('bShowPlot', 0), ('PythonCanDo', hook)]
    out = ['\t\t<EventTriggerInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</EventTriggerInfo>')
    return out


def event_xml(etype, city=False, gold=0, building=None, anger=0, pillage=0, drain=0, cando=None, callback=None):
    """Tags in the schema order of C2C_CIV4EventSchema.xml (EventInfo)."""
    # r8-rev-destiny (review 2026-11-15): an "endure" choice is hurry anger only.
    # - Event <Properties> are added again on EVERY modifier recalculation: CvCity::recalculateModifiers replays each
    #   occurred event with adjustModifiersOnly (CvCity.cpp 22364-22371) and applyEvent adds the properties without
    #   that guard (18791) while m_Properties is not cleared (22200) - the drain would repeat after every install.
    # - iMaxPillage DESTROYS improvements around the city (setImprovementType NO_IMPROVEMENT, 18646-18672): permanent.
    if drain or pillage:
        raise SystemExit('event_xml: no Preparedness drain and no pillage on a Filters choice (review DF 1-2)')
    L = [('Type', etype), ('Description', 'TXT_KEY_' + etype)]
    if city:
        L.append(('bPickCity', 1))
    if gold:
        L.append(('iGold', gold))
        L.append(('bGameSpeedScale', 1))
    if building:
        L += [('Building', building), ('iBuildingChange', 1)]
    if anger:
        L.append(('iHurryAnger', anger))
    if pillage:
        L += [('iMinPillage', 0), ('iMaxPillage', pillage)]
    if callback:
        L.append(('PythonCallback', callback))
    if cando:
        L.append(('PythonCanDo', cando))
    L += [('Button', BUTTON), ('iAIValue', 1)]
    if drain and USE_PREPAREDNESS:
        L.append(('Properties', [('Property', [('PropertyType', PREP), ('iPropertyValue', -drain)])]))
    out = ['\t\t<EventInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</EventInfo>')
    return out


def art_id(kind, f=None):
    if kind == 'offer':
        return 'hz_df_offer'
    return 'hz_df_%s%s' % ('warn_' if kind == 'warn' else '', f['key'].lower())


def text_entries():
    out = []
    for t in sorted(PLAN_DF, key=lambda x: (float(PLAN_DF[x]['x_new']), x)):
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_DF[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
        if e['kind'] == 'MARKER':
            out.append((t + '_HELP', e['help']))
    out += [('TXT_KEY_EVENT_TRIGGER_HZ_DF_OFFER', OFFER['text']),
            ('TXT_KEY_EVENT_HZ_DF_OFFER_1', OFFER['accept']), ('TXT_KEY_EVENT_HZ_DF_OFFER_2', OFFER['decline'])]
    for f in FILTERS:
        out += [('TXT_KEY_EVENT_TRIGGER_HZ_DF_WARN_' + f['key'], warn_text(f)),
                ('TXT_KEY_' + warn_event(f), f['warn_button']),
                ('TXT_KEY_EVENT_TRIGGER_HZ_DF_TRIAL_' + f['key'], trial_text(f)),
                ('TXT_KEY_' + trial_event(f, 1), f['ready']),
                ('TXT_KEY_' + trial_event(f, 2), f['price']),
                ('TXT_KEY_' + trial_event(f, 3), f['endure'])]
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    miss = [t for t in PLAN_DF if t not in TECHS] + [t for t in TECHS if t not in PLAN_DF]
    if miss:
        sys.exit('techs not matching the plan: %s' % miss)
    for f in FILTERS:
        for a in alternatives(f):
            if a.startswith('tech:') and not tech_name(a[5:]):
                sys.exit('%s: unknown technology %s' % (f['key'], a))
            if a.startswith('building:') and not building_name(a[9:].split('>=')[0]):
                sys.exit('%s: unknown building %s' % (f['key'], a))
        if f['lesson'] not in SPEC_BY_TYPE:
            sys.exit('%s: lesson %s not in the table' % (f['key'], f['lesson']))
    gen = 'Generated by HorizonsDev/staging/DF/_work/gen_df.py.'
    # ---- buildings
    counts = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'NW', 'MARKER', 'LESSON'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch DF (round 8 "Crescendo"): the Great Filters - %d ordinary buildings on the '
           'five DF technologies, The Long Vigil (National Wonder; needs the capstones of the Wall and the Bell), the '
           'two markers of the offer (iCost -1, granted by EVENT_HZ_DF_OFFER_1 / _2) and %d lesson buildings (iCost -1, '
           'granted in the capital by the trials\' first two choices). %s -->' % (counts['REG'], counts['LESSON'], gen),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml.append('\t\t<!-- %s: %s -->' % (e['kind'], e['summary']))
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_DF_CIV4BuildingInfos.xml'), '\n'.join(xml))
    # ---- triggers and events
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch DF (round 8 "Crescendo"): the Great Filters. The offer (once per player, in '
            'the Atomic age), then twelve crises in era order, each a warning and, some turns later, a trial in the '
            'capital. All iWeight -1 and not recurring; paced and tested by batch DA\'s Python (HzCrescendo.py) '
            'through %s / %s / %s / %s / %s / %s. %s -->' % (HOOK_OFFER, HOOK_WARN, HOOK_TRIAL, HOOK_DECLINE,
                                                              HOOK_READY, HOOK_RECORD, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch DF (round 8 "Crescendo"): the choices of the Great Filters. Every warning and '
           'every trial choice calls %s; "we were ready" needs %s; "whatever it takes" costs gold; "endure it" is '
           'always possible and costs a temporary loss in the capital. %s -->' % (HOOK_RECORD, HOOK_READY, gen),
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    trig.append('\t\t<!-- the offer -->')
    trig += trigger_xml('EVENTTRIGGER_HZ_DF_OFFER', 'TXT_KEY_EVENT_TRIGGER_HZ_DF_OFFER', art_id('offer'),
                        ['EVENT_HZ_DF_OFFER_1', 'EVENT_HZ_DF_OFFER_2'], HOOK_OFFER, True)
    evs.append('\t\t<!-- the offer -->')
    evs += event_xml('EVENT_HZ_DF_OFFER_1', city=True, building=ACCEPTED)
    evs += event_xml('EVENT_HZ_DF_OFFER_2', city=True, building=DECLINED, cando=HOOK_DECLINE)
    for f in FILTERS:
        c = '\t\t<!-- %d. %s (%s) -->' % (f['k'], f['title'], f['era'])
        trig.append(c)
        evs.append(c)
        trig += trigger_xml(warn_trigger(f), 'TXT_KEY_EVENT_TRIGGER_HZ_DF_WARN_' + f['key'], art_id('warn', f),
                            [warn_event(f)], HOOK_WARN, False)
        trig += trigger_xml(trial_trigger(f), 'TXT_KEY_EVENT_TRIGGER_HZ_DF_TRIAL_' + f['key'], art_id('trial', f),
                            [trial_event(f, i) for i in (1, 2, 3)], HOOK_TRIAL, True)
        evs += event_xml(warn_event(f), callback=HOOK_RECORD)
        evs += event_xml(trial_event(f, 1), city=True, building=f['lesson'], cando=HOOK_READY, callback=HOOK_RECORD)
        evs += event_xml(trial_event(f, 2), city=True, gold=-PRICE[f['era']], building=f['lesson'],
                         callback=HOOK_RECORD)
        evs += event_xml(trial_event(f, 3), city=True, anger=f['anger'], pillage=f['pillage'], drain=f['drain'],
                         callback=HOOK_RECORD)
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>', '']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_DF_CIV4EventTriggerInfos.xml'), '\n'.join(trig))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_DF_CIV4EventInfos.xml'), '\n'.join(evs))
    # ---- texts
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DF_CIV4GameText.xml'), '\n'.join(txt))
    # ---- filters_DF.tsv (batch DA's gen_da_data.py reads it)
    rows = ['k\tera\twarn_trigger\ttrial_trigger\twarn_events\tready_event\tprice_event\tendure_event\tprepared']
    for f in FILTERS:
        rows.append('\t'.join((str(f['k']), f['era'], warn_trigger(f), trial_trigger(f), warn_event(f),
                               trial_event(f, 1), trial_event(f, 2), trial_event(f, 3), ';'.join(alternatives(f)))))
    write(os.path.join(OUT, 'filters_DF.tsv'), '\n'.join(rows) + '\n')
    # ---- techs_DF.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in sorted(PLAN_DF, key=lambda x: (float(PLAN_DF[x]['x_new']), x)):
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(OUT, 'techs_DF.tsv'), '\n'.join(rows) + '\n')
    # ---- art_DF.tsv
    art = ['id\tkind\tsubject\tbrief']
    for t in sorted(PLAN_DF, key=lambda x: (float(PLAN_DF[x]['x_new']), x)):
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_DF[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        label = {'REG': 'building', 'NW': 'National Wonder', 'MARKER': 'marker of the Great Filters',
                 'LESSON': 'lesson of the Great Filters'}[e['kind']]
        art.append('\t'.join((i, 'icon', '%s (%s)' % (e['name'], label),
                              e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] == 'NW':
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' National Wonder splash; no readable text.')))
    art.append('\t'.join((art_id('offer'), 'event', 'The Great Filters: the offer (EVENTTRIGGER_HZ_DF_OFFER)',
                          OFFER['art'] + ' Event picture; no readable text.')))
    for f in FILTERS:
        art.append('\t'.join((art_id('warn', f), 'event', '%s - the warning (%s)' % (f['title'], warn_trigger(f)),
                              f['warn_art'] + ' Event picture; sober, documentary; no readable text.')))
        art.append('\t'.join((art_id('trial', f), 'event', '%s - the trial (%s)' % (f['title'], trial_trigger(f)),
                              f['trial_art'] + ' Event picture; sober, documentary; no readable text.')))
    write(os.path.join(OUT, 'art_DF.tsv'), '\n'.join(art) + '\n')
    write(os.path.join(OUT, 'hints_DF.json'), json.dumps(HINTS, indent=2) + '\n')
    print('written: %d buildings (%s), %d triggers, %d events, %d text entries, %d art rows, %d filters'
          % (len(SPEC), ', '.join('%d %s' % (v, k) for k, v in sorted(counts.items())), 1 + 2 * len(FILTERS),
             2 + 4 * len(FILTERS), len(text_entries()), len(art) - 1, len(FILTERS)))
    for e in SPEC:
        c = cost(e['tech'], e['kind']) if e['kind'] in ('REG', 'NW') else -1
        print('  %-6s %-40s %-36s %6d  %s' % (e['kind'], e['key'], e.get('tech', '-'), c, e['summary']))
    for f in FILTERS:
        print('  %2d %-11s %-20s price %5d endure anger %d pillage %d drain %3d  ready: %s'
              % (f['k'], f['key'], f['era'], PRICE[f['era']], f['anger'], f['pillage'], f['drain'],
                 '; '.join(alternatives(f))))


if __name__ == '__main__':
    main()
