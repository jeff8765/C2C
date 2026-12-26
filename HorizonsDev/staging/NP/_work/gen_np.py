# -*- coding: ascii -*-
"""Generator for Horizons batch NP (round 14 "Cavalcade"): the thread "the Blue Helmet" - peacekeeping.

    python gen_np.py

ONE table (below) holds every name, number and text of the batch. It writes (through emit_r14t.py):
  Modules\\Horizons\\Horizons_NP_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_NP_CIV4GameText.xml   buildings and the four texts of the 3 technologies
  techs_NP.tsv, _work\\art_NP.tsv
Rule 7 / the coordinator's brief: no living organisation names an item; items are named for the practice or the
place, the texts tell the history soberly. Sources: _work\\notes_NP.md. Edit here and re-run; never hand-edit output.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_r14t import commerce, yields, blist, gbec, amount, specialists, report  # noqa: E402

BATCH, TITLE = 'NP', 'the Blue Helmet'
ROOT = os.path.dirname(HERE)

PK, PB, HD = 'TECH_HZ_PEACEKEEPING', 'TECH_HZ_PEACEBUILDING', 'TECH_HZ_HUMANITARIAN_DEMINING'
ORDER = [PK, PB, HD]
STATESMAN = 'UNIT_GREAT_STATESMAN'

# ====================================================================================== THE TABLE
TECHS = {}
TECHS[PK] = dict(
    adv='ADVISOR_MILITARY', flavors='FLAVOR_MILITARY:3;FLAVOR_CULTURE:3;FLAVOR_GROWTH:2', effects='',
    quote_source='Charter of the United Nations (San Francisco, 26 June 1945), Preamble; text of '
                 'www.un.org/en/about-us/un-charter/preamble, read 2026-12-05',
    pedia="Peacekeeping began as watching. In the spring of 1948, at the request of the mediator for Palestine, Count "
          "Folke Bernadotte, the Secretary-General sent fifty guards of the new world organisation from Lake Success to "
          "help supervise a truce, and on 29 May 1948 the Security Council created the truce supervision that became "
          "the first peacekeeping operation: unarmed officers who observed a ceasefire and reported its breaches. In "
          "1956, after the Suez Crisis, the Canadian foreign minister Lester Pearson and Secretary-General Dag "
          "Hammarskjold proposed something new, an armed force placed between the armies with the consent of the host "
          "state. The General Assembly approved it on 7 November 1956; the first troops landed in Cairo on 15 "
          "November and the force reached 6,000 soldiers by February 1957. Pearson received the "
          "Nobel Peace Prize in 1957. Peacekeepers came to be called blue helmets after the light blue berets and "
          "helmets they wear.",
    quote='"...to save succeeding generations from the scourge of war, which twice in our lifetime has brought untold '
          'sorrow to mankind..." - Charter of the United Nations, 1945',
    strategy="Peacekeeping brings the Truce Observers' Post, the Peacekeepers' Barracks and the other buildings that "
             "hold a ceasefire, and the wonder of the first truce supervision in Jerusalem.",
    icon='A plain light blue helmet with no lettering or emblem resting on a folded white cloth beside a pair of '
         'binoculars. Sky blue, white and olive.')
TECHS[PB] = dict(
    adv='ADVISOR_CULTURE', flavors='FLAVOR_CULTURE:4;FLAVOR_GROWTH:3;FLAVOR_GOLD:2', effects='',
    quote_source='Boutros Boutros-Ghali, An Agenda for Peace: Preventive diplomacy, peacemaking and peace-keeping, report '
                 'of the Secretary-General, 17 June 1992 (UN document A/47/277), paragraph 21; verified by the reviewer '
                 'against the UN scan, documents.un.org A/47/277, read 2026-12-05',
    pedia="A ceasefire is not yet a peace. A Norwegian sociologist coined the word peacebuilding in 1975 for the work "
          "of removing the causes of war, and the idea reached the world organisation through the report An Agenda "
          "for Peace of 1992, in which Secretary-General Boutros Boutros-Ghali defined post-conflict peace-building "
          "as action to strengthen and solidify peace so that a country does not fall back into war. The missions of "
          "the years around it had already begun the work: in Namibia in 1989-90 soldiers, police monitors and "
          "election staff from dozens of countries saw a territory through a ceasefire, an election and independence, "
          "and in Cambodia in 1992-93 a transitional authority ran ministries, a radio station and a jail and "
          "organised the election in which about 90 percent of the voters took part. Between 1988 and 1998 "
          "thirty-five operations were set up, against thirteen in the forty years before.",
    quote='"...action to identify and support structures which will tend to strengthen and solidify peace in order to '
          'avoid a relapse into conflict." - Boutros Boutros-Ghali, An Agenda for Peace, 1992',
    strategy="Peacebuilding brings the Disarmament Depot, the Truth Commission and the other buildings that turn a "
             "truce into a settled peace, the Namibia Transition Mission and the Peacekeeping Training Centre, the "
             "thread's crowning institution.",
    icon='A small olive seedling growing from a cracked steel helmet filled with earth. Green, steel grey and brown.')
TECHS[HD] = dict(
    adv='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:4;FLAVOR_PRODUCTION:3;FLAVOR_MILITARY:2', effects='',
    quote_source='United Nations General Assembly, resolution 49/75 D "Moratorium on the export of anti-personnel '
                 'land-mines", 15 December 1994, preambular paragraph "Recognizing that States can move most effectively ..."; '
                 'verified by the reviewer against documents.un.org A/RES/49/75, read 2026-12-05',
    pedia="An army clears a minefield to pass through it and accepts that some mines are missed. Humanitarian demining "
          "has the opposite aim: to remove every mine and every piece of unexploded ordnance from a piece of land to "
          "a given depth, so that farmers, children and herds can use it again. In the 1990s the world organisation "
          "required deminers to clear 99.6 percent of all mines; the later International Mine Action Standards ask "
          "for all of them. The work is slow: deminers search with metal detectors and prodders, trained dogs and "
          "rats narrow down the search, and machines with flails or excavators break up the ground where they can. "
          "Cambodia alone may hold four to six million mines and other explosive remnants. The convention banning "
          "anti-personnel mines, concluded at Oslo on 18 September 1997, binds its parties to destroy their stocks "
          "and clear their land; 162 states had joined it by August 2025.",
    quote='"...the ultimate goal of the eventual elimination of anti-personnel land-mines..." - United Nations General '
          'Assembly, resolution 49/75 D, 1994',
    strategy="Humanitarian Demining brings the Demining Centre and the Mine Detection Kennel, which make a land safe to "
             "work and to walk again.",
    icon='A red-and-white marker stake beside a hand-held metal detector lying on cleared brown earth. Red, white and '
         'earth brown.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    SPEC.append(k)


POST, BARR, MAC, BUFFER = ('BUILDING_HZ_TRUCE_OBSERVERS_POST', 'BUILDING_HZ_PEACEKEEPERS_BARRACKS',
                           'BUILDING_HZ_MIXED_ARMISTICE_COMMISSION', 'BUILDING_HZ_BUFFER_ZONE_HEADQUARTERS')
DEPOT, TAO, TRUTH, MONITOR = ('BUILDING_HZ_DISARMAMENT_DEPOT', 'BUILDING_HZ_TRANSITIONAL_ADMINISTRATION_OFFICE',
                              'BUILDING_HZ_TRUTH_COMMISSION', 'BUILDING_HZ_MONITORING_CENTRE')
DEMINE, KENNEL = 'BUILDING_HZ_DEMINING_CENTRE', 'BUILDING_HZ_MINE_DETECTION_KENNEL'

# ------------------------------------------------------------------ Peacekeeping (Atomic, cost_col 85)
B(key='HZ_TRUCE_OBSERVERS_POST', kind='REG', name="Truce Observers' Post", tech=PK, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1), gates=[], replaced_by=[MONITOR],
  eff=[('CommerceChanges', commerce(1, 0, 1, 3)), ('iWarWearinessModifier', -10)],
  props=[], flav=[('MILITARY', 2), ('CULTURE', 2)],
  summary='+1 gold, +1 culture, +3 espionage, -10 percent war weariness; replaced by the Monitoring Centre',
  pedia="A truce observer carries no weapon. From the first supervision of 1948 onwards, small teams of officers lent "
        "by many countries lived in posts on hills and road junctions along the armistice lines, watched through "
        "binoculars, patrolled and wrote down every shot, crossing and new trench. Their "
        "reports went to the commissions on which both sides sat, and their presence alone made many incidents less "
        "likely. After the war of 1973 eight posts were abandoned, but most still stand where they were, "
        "and in the Sinai the observers moved to new posts on vantage points across the peninsula. Observers have been "
        "killed at their posts, among them four unarmed officers by a landmine outside Beirut in September 1982.",
  strategy="A post of unarmed observers on the line lowers war weariness and brings a little espionage and culture. "
           "The Monitoring Centre replaces it.",
  icon='A small white prefabricated hut with a lookout platform on a bare hilltop, a plain light blue pennant with no '
       'emblem above it. White, sky blue and sand.',
  splash=None)

B(key='HZ_PEACEKEEPERS_BARRACKS', kind='REG', name="Peacekeepers' Barracks", tech=PK, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 2)), ('iExperience', 3), ('iHappiness', 1)],
  props=[], flav=[('MILITARY', 3), ('PRODUCTION', 1)],
  summary='+2 production, +3 experience for units trained here, +1 happiness',
  pedia="A peacekeeping force is assembled from national contingents, each trained, equipped and flown out by its own "
        "country. For the emergency force of 1956, eleven countries offered troops; the first arrived in Cairo eight "
        "days after the vote, and three months later the force numbered 6,000. Such speed needs barracks at home "
        "where a battalion is kept ready to go, trained in the rules of a mission, above all that most "
        "missions may act only with the consent of the parties and must leave if that consent is lost. Before a deployment the soldiers learn "
        "the history of the conflict, the language of patrol reports and the handling of crowds, and they change "
        "their helmets and berets for the light blue of the world organisation.",
  strategy="A barracks for a contingent ready to serve abroad trains more experienced units and adds production and "
           "contentment. Two of them are needed for the Peacekeeping Training Centre.",
  icon='A row of plain light blue berets and white helmets, no badges or lettering, hanging on pegs above neat army '
       'cots. Sky blue, white and khaki.',
  splash=None)

B(key='HZ_MIXED_ARMISTICE_COMMISSION', kind='REG', name='Mixed Armistice Commission', tech=PK, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('iWarWearinessModifier', -20)],
  props=[], flav=[('MILITARY', 2), ('CULTURE', 3)],
  summary='+3 culture, -20 percent war weariness',
  pedia="The armistice agreements of 1949 between Israel and its four neighbours each set up a mixed armistice "
        "commission: officers of both parties at one table under a chairman from the truce supervision, the senior "
        "observer present. The commissions with Jordan and Syria had five members, those with Egypt and Lebanon "
        "seven, each party naming two or three. Every complaint about a shot, a raid or a crossing of the line was "
        "brought before them, investigated by observers regardless of which side had lodged it, and voted on. "
        "Their meetings were often bitter, and for long years they reflected the hostility of the states that sat "
        "on them, but they kept the parties talking about the line instead of only shooting across it.",
  strategy="A standing commission where both sides of a truce meet greatly lowers war weariness and adds culture. Two "
           "of them are needed for the Peacekeeping Training Centre.",
  icon='A long plain table with two rows of empty chairs facing each other and a single chair at its head, a plain '
       'light blue cloth on the wall behind it. Wood brown, sky blue and grey.',
  splash=None)

B(key='HZ_BUFFER_ZONE_HEADQUARTERS', kind='REG', name='Buffer Zone Headquarters', tech=PK, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 2)],
  props=[('CRIME', -5)], flav=[('MILITARY', 2), ('GROWTH', 2)],
  summary='+2 happiness, +2 culture, crime -5 per turn',
  pedia="A buffer zone keeps two armies apart by a strip of land that neither may enter. The best known runs across "
        "Cyprus: on 30 December 1963 a British general drew the agreed ceasefire line through Nicosia on a map in "
        "green pencil, and after the fighting of 1974 the zone grew to 180 kilometres from coast to coast, between "
        "less than 20 metres and more than 7 kilometres wide. Peacekeepers patrol it from posts and a headquarters "
        "on the line and keep watch over the walled-off streets of the capital, the last divided capital "
        "in Europe. Some 10,000 people still live and farm in villages inside the zone, and in Pyla Greek and "
        "Turkish Cypriots live side by side.",
  strategy="A headquarters for the strip between two armies keeps a city calmer, safer and a little more cultured.",
  icon='Two lines of barrels and sandbags facing each other across an empty street, a white watchtower between them. '
       'Sand, white and sky blue.',
  splash=None)

B(key='HZ_JERUSALEM_TRUCE_SUPERVISION', kind='WW', name='Jerusalem Truce Supervision', tech=PK, adv='ADVISOR_MILITARY',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqOrBuildings', blist([POST, MONITOR]))],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(6, 0, 8, 8)), ('iHappiness', 3),
       ('iWarWearinessModifier', -25), ('iEspionageDefense', 25),
       ('GlobalBuildingExtraCommerces', gbec([(POST, (0, 0, 2))]))],
  gp=(STATESMAN, 3), props=[], flav=[('CULTURE', 4), ('MILITARY', 3), ('GOLD', 2)], nuke=True,
  summary='+4 production, +6 gold, +8 culture, +8 espionage, +3 happiness, -25 percent war weariness, +25 percent '
          'espionage defence, every Truce Observers\' Post +2 culture, Great Statesman points; needs pop 10 and a Truce '
          'Observers\' Post (or Monitoring Centre)',
  pedia="The first peacekeeping operation was founded on 29 May 1948, in the middle of the war that followed the end "
        "of the British mandate in Palestine. Officers from the United States, Belgium and France made up the first "
        "groups of unarmed observers, and on 17 September 1948 the mediator Count Folke Bernadotte and the French "
        "colonel Andre Serot were murdered in Jerusalem. On 7 October 1948 the truce supervision moved its "
        "headquarters for the last time, into the former headquarters of the British High Commissioner in "
        "Jerusalem. From there it chaired the mixed armistice commissions of 1949 and later watched the "
        "ceasefires at Suez in 1956 and on the Golan after 1967 and 1973. Its observers, from dozens of countries, "
        "still serve along the old lines.",
  strategy="The headquarters of the first truce supervision brings culture, espionage, contentment and Great "
           "Statesmen, lowers war weariness, and makes every Truce Observers' Post you own more valuable. It needs a "
           "Truce Observers' Post in the city.",
  icon='A long pale stone mansion with a square tower on a ridge under a clear sky, white jeeps at its gate; no '
       'flags. Jerusalem stone cream, sky blue and olive green.',
  splash='A stone mansion with a square tower on a ridge south of Jerusalem in 1948: white jeeps and a few officers '
         'in mixed uniforms with light blue armbands gather at the gate, a map is spread on a jeep bonnet, and beyond '
         'the valley the walls and domes of the Old City glow in evening light; no flags or emblems. Jerusalem stone, sky '
         'blue, olive green and dusk gold.')

# ------------------------------------------------------------------ Peacebuilding (Atomic, cost_col 85)
B(key='HZ_DISARMAMENT_DEPOT', kind='REG', name='Disarmament Depot', tech=PB, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 2)), ('iHappiness', 1)],
  props=[('CRIME', -15)], flav=[('GROWTH', 2), ('PRODUCTION', 2)],
  summary='+2 production, +1 happiness, crime -15 per turn',
  pedia="When a war ends, its weapons remain. Disarmament, demobilisation and reintegration is the work of taking "
        "the means of fighting away from former combatants, sending the fighters home and helping them back into "
        "ordinary life. At a disarmament depot rifles, grenades and ammunition are handed in, counted, recorded and "
        "destroyed: cut up with torches, crushed, or burned in public bonfires so that each armed group can see "
        "the others giving up their arms too. In Namibia in 1989-90 the peacekeepers confirmed the disarmament of "
        "a territorial force of 22,000 and 11,000 local militia; in Cambodia in 1992-93 the transitional authority "
        "was charged with gathering the factions in cantonments and disarming them, but the forces of the Khmer "
        "Rouge were never disarmed.",
  strategy="A depot where weapons are handed in and destroyed sharply lowers crime and adds a little production and "
           "contentment.",
  icon='A heap of old rifles being sawn apart by a worker with a cutting torch, sparks flying. Gunmetal grey, '
       'orange sparks and khaki.',
  splash=None)

B(key='HZ_TRANSITIONAL_ADMINISTRATION_OFFICE', kind='REG', name='Transitional Administration Office', tech=PB,
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(3, 1)), ('iMaintenanceModifier', -10)],
  props=[('CRIME', -5)], flav=[('GOLD', 3), ('GROWTH', 2)],
  summary='+3 gold, +1 research, -10 percent maintenance, crime -5 per turn',
  pedia="Sometimes a peace agreement hands the running of a country for a while to outsiders. Under the Paris accords "
        "of October 1991 a transitional authority took charge in Cambodia from 1992 to 1993: the first time the "
        "world organisation directly assumed the administration of an independent state. It ran its own radio "
        "station and its own jail, was charged with keeping law and order, bringing refugees home and protecting "
        "human rights, and organised the elections. In May 1993 over four "
        "million Cambodians, about 90 percent of those entitled, voted in the election it organised. A transitional "
        "office keeps the courts, the payroll and the public services of a broken state running until its own "
        "government can take them back.",
  strategy="An office that keeps courts, payroll and services running lowers upkeep and crime and adds gold.",
  icon='A plain office desk piled with stamped forms, ledgers and a payroll box under a ceiling fan. White, pale blue '
       'and wood brown.',
  splash=None)

B(key='HZ_TRUTH_COMMISSION', kind='REG', name='Truth Commission', tech=PB, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 4)), ('iHappiness', 2)],
  props=[], flav=[('CULTURE', 4), ('GROWTH', 2)],
  summary='+4 culture, +2 happiness',
  pedia="A truth commission records what was done during a dictatorship or a war, so that it cannot be denied. "
        "Uganda set up the first known one in 1974 to inquire into disappearances; the first effective one was "
        "Argentina's national commission on the disappeared, created on 15 December 1983, whose report Nunca Mas, "
        "Never Again, was delivered on 20 September 1984 and opened the way to the trial of the juntas. South "
        "Africa's Truth and Reconciliation Commission, founded by an act of 1995 and chaired by Archbishop Desmond "
        "Tutu, began its hearings in 1996: victims gave statements, some in public hearings, and perpetrators who "
        "told the whole truth could ask for amnesty. Truth commissions have since sat in dozens of countries.",
  strategy="A commission that records the crimes of the past makes a city calmer and adds culture. The Namibia "
           "Transition Mission makes every one of them more valuable.",
  icon='A thick bound report lying open on a lectern under a single spotlight, a microphone bent over its pages. Warm '
       'brown, white and muted gold.',
  splash=None)

B(key='HZ_MONITORING_CENTRE', kind='REG', name='Monitoring Centre', tech=PB, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(2, 1, 1, 5)), ('iWarWearinessModifier', -15), ('iEspionageDefense', 4)],
  props=[], flav=[('MILITARY', 3), ('CULTURE', 1)],
  summary='+2 gold, +1 research, +1 culture, +5 espionage, -15 percent war weariness, +4 percent espionage defence; '
          'needs power; replaces the Truce Observers\' Post',
  pedia="A monitoring centre gathers what the observers of a peace see into one picture. Reports from patrols and "
        "posts, sightings from aircraft, the radio logs of the parties and, in later missions, technical sensors "
        "come together on its maps, and every reported breach of a ceasefire or a "
        "disarmament agreement is checked, numbered and passed to both sides and to the mission's headquarters. "
        "Its strength is that both parties trust its records more than they trust each other. The watching posts "
        "of the first truce supervision were the beginning; the later missions in Namibia and Cambodia already "
        "joined soldiers, police monitors and civilian staff in one command.",
  strategy="A centre that gathers every report of the observers lowers war weariness, guards against spies and adds "
           "espionage. It replaces the Truce Observers' Post.",
  icon='A wall map covered with pins and colour-coded markers, a radio set and a desk lamp in front of it. Olive, '
       'red pins and lamp yellow.',
  splash=None)

B(key='HZ_NAMIBIA_TRANSITION_MISSION', kind='WW', name='Namibia Transition Mission', tech=PB, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqOrBuildings', blist([TRUTH, TAO]))],
  eff=[('CommerceChanges', commerce(8, 6, 10)), ('CommerceModifiers', commerce(0, 0, 20)), ('iHappiness', 3),
       ('GlobalBuildingExtraCommerces', gbec([(TRUTH, (0, 0, 2))]))],
  gp=(STATESMAN, 3), props=[('TOURISM', 3)], flav=[('CULTURE', 5), ('GOLD', 3), ('GROWTH', 2)], nuke=True,
  summary='+8 gold, +6 research, +10 culture, +20 percent culture, +3 happiness, every Truth Commission +2 culture, '
          'Great Statesman points, tourism 3; needs pop 10 and a Truth Commission (or Transitional Administration '
          'Office)',
  pedia="South West Africa, administered by South Africa under a mandate that the General Assembly revoked "
        "in 1966, waited decades for its independence. A Security Council resolution of 1978 laid down a plan for elections under international "
        "supervision, and it finally began on 1 April 1989. The transition mission, based in Windhoek under Martti "
        "Ahtisaari, brought soldiers from 28 countries, civilian police monitors who watched the local police, and "
        "election staff from more than 25 states. It monitored the ceasefire and the withdrawal of the South African "
        "forces, brought refugees home, registered ten parties and opened over 350 polling stations for the "
        "election of a constituent assembly in November 1989. The assembly wrote a constitution, and Namibia became "
        "independent on 21 March 1990.",
  strategy="The mission that saw a country from war to its first free vote brings culture, a bonus to culture, gold, "
           "contentment and Great Statesmen, and every Truth Commission you own earns more. It needs a Truth "
           "Commission in the city.",
  icon='A long queue of voters under a wide blue sky waiting at a simple polling tent on dry savanna. Sky blue, '
       'ochre and white.',
  splash='The Namibian savanna in November 1989: a long patient line of voters in bright clothes stretches across the '
         'red earth towards a canvas polling tent, a white truck and a few peacekeepers in light blue berets stand '
         'nearby (no flags, no emblems), and a camel thorn tree throws shade under a vast sky. Ochre, sky blue, white and '
         'acacia green.')

B(key='HZ_CAPSTONE_BLUE_HELMET', kind='NW', name='Peacekeeping Training Centre', tech=PB, adv='ADVISOR_MILITARY',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(BARR, 2), (MAC, 2)])), ('bForceNoPrereqScaling', 1)],
  # capstone pass (DECISIONS_R14 23 / 25): investment counting copies = 3370 + 2 x 1685 + 2 x 1685 = 10110,
  # bar 1.5 x 5.24 x 10.110 = 79.5; per-copy rewards raised (gold x4, culture x3), Great Statesman 2
  eff=[('iExperience', 3),
       ('GlobalBuildingExtraCommerces', gbec([(BARR, (4,)), (MAC, (0, 0, 3)), (BUFFER, (0, 0, 3)), (DEPOT, (4,)),
                                               (TRUTH, (0, 0, 3))]))],
  gp=(STATESMAN, 2), props=[], flav=[('MILITARY', 3), ('CULTURE', 3)],
  summary='capstone: every Peacekeepers\' Barracks and Disarmament Depot +4 gold, every Mixed Armistice Commission, '
          'Buffer Zone Headquarters and Truth Commission +3 culture; +3 experience for units trained here, Great '
          'Statesman points; needs 2 Peacekeepers\' Barracks and 2 Mixed Armistice Commissions (not scaled by map size)',
  pedia="Peacekeeping is not ordinary soldiering, and from the 1990s countries founded schools to teach it. Canada, "
        "whose foreign minister had proposed the first peacekeeping force, established a peacekeeping centre in "
        "1994 on the grounds of a closed military base at Cornwallis in Nova Scotia; it ran courses for soldiers, "
        "police and civilians from around the world, and the international association of peacekeeping training "
        "centres was founded there on 2 July 1995. In Ghana a training centre established in 1998 began operations "
        "in 2002 and its first full annual cycle in March 2004, one of the centres of excellence of the West "
        "African states. Such a school teaches negotiation, the protection of civilians, the law of armed conflict "
        "and the work of soldiers, police and civilians in one mission.",
  strategy="The national school of peacekeeping trains more experienced units, brings Great Statesmen and makes "
           "every barracks, commission, buffer zone, depot and truth commission you own more valuable. It needs two "
           "Peacekeepers' Barracks and two Mixed Armistice Commissions in your empire.",
  icon='A low modern brick-and-glass campus building behind a round lawn, a sand-table model of hills and roads on '
       'trestles before its door; no flags. Sky blue, white and green lawn.',
  splash='A classroom at a peacekeeping training centre in the 1990s: officers, police and civilians of many nations '
         'in different uniforms sit around a sand table model of hills, roads and checkpoints, while an instructor '
         'points at a buffer line marked with small plain light blue markers; a world map hangs on the wall; no flags, '
         'badges or emblems. Sky blue, khaki, sand and white.')

# ------------------------------------------------------------------ Humanitarian Demining (Atomic, cost_col 85)
B(key='HZ_DEMINING_CENTRE', kind='REG', name='Demining Centre', tech=HD, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(3)), ('iHealth', 1)],
  props=[], flav=[('GROWTH', 4), ('PRODUCTION', 3)],
  summary='+4 production, +3 gold, +1 health',
  pedia="A demining centre plans and checks the clearance of a whole country's minefields. It keeps the survey of "
        "suspected areas, sends teams to them in order of need, records every mine found and destroyed, and "
        "releases the land to its owners only when the area has been cleared to the agreed depth and checked "
        "again. Cambodia founded its national mine action centre in 1992, when estimates of the mines and "
        "unexploded shells left by three decades of war ran into the millions and the country had more than "
        "40,000 amputees. Over the years the centres mark the cleared fields with signs, and roads, rice paddies, "
        "schools and markets return to places that had been empty for a generation.",
  strategy="A centre that clears and returns the land adds production, gold and health. A Mine Detection Kennel can "
           "only be built beside it.",
  icon='A field of green rice shoots behind a row of red-topped marker stakes with a white sign on a post. Green, '
       'red and white.',
  splash=None)

B(key='HZ_MINE_DETECTION_KENNEL', kind='REG', name='Mine Detection Kennel', tech=HD, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist([DEMINE]))],
  eff=[('CommerceChanges', commerce(1, 2)), ('iHealth', 2)],
  props=[], flav=[('GROWTH', 4), ('SCIENCE', 1)],
  summary='+1 gold, +2 research, +2 health; needs a Demining Centre',
  pedia="Explosives have a smell, and animals can find it. Specially trained dogs narrow down the search on a "
        "suspected minefield and confirm that a cleared area is really clean, and they work in thick vegetation "
        "where machines cannot go. From 1997 a Belgian project trained a different animal: the southern giant "
        "pouched rat, long-lived, native to Africa and, like other small animals, able to cross a minefield safely. Its training centre moved in "
        "2000 to the agricultural university at Morogoro in Tanzania, where the rats are bred and trained; the same rats were later trained to find tuberculosis in sputum "
        "samples. A kennel of such animals lets a team search a field far faster than with detectors alone.",
  strategy="Dogs and rats that smell explosives make a city healthier and add research. It needs a Demining Centre "
           "in the city.",
  icon='A large brown pouched rat in a small harness sniffing the ground on a cleared strip, a handler\'s line behind '
       'it. Brown, red and dusty yellow.',
  splash=None)

# ---------------------------------------------------------------- plan rows changed (shown by the coverage check)
PLAN_CHANGES = {
    'BUILDING_HZ_UNTSO_OBSERVER_MISSION': 'renamed BUILDING_HZ_JERUSALEM_TRUCE_SUPERVISION "Jerusalem Truce '
                                          'Supervision": the plan name carries a living organisation (rule 7)',
    'BUILDING_HZ_UNTAG_NAMIBIA_MISSION': 'renamed BUILDING_HZ_NAMIBIA_TRANSITION_MISSION "Namibia Transition '
                                         'Mission": named for the practice and the place (rule 7)',
    'BUILDING_HZ_JERUSALEM_TRUCE_SUPERVISION': 'replaces the plan row BUILDING_HZ_UNTSO_OBSERVER_MISSION',
    'BUILDING_HZ_NAMIBIA_TRANSITION_MISSION': 'replaces the plan row BUILDING_HZ_UNTAG_NAMIBIA_MISSION',
}

if __name__ == '__main__':
    report(sys.modules[__name__])
