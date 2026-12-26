# -*- coding: utf-8 -*-
"""gen_da.py - writes the XML of batch DA (round 8 "Crescendo") from the one table below. Never hand-edit the XML.

  Modules\\Horizons\\Horizons_DA_CIV4VictoryInfo.xml        the four victories, in the fixed order of VICTORIES
  Modules\\Horizons\\Horizons_DA_CIV4EventTriggerInfos.xml  the pulse, the Old Books 2
  Modules\\Horizons\\Horizons_DA_CIV4EventInfos.xml         their events
  XML\\GameText\\Modules\\Horizons\\Horizons_DA_CIV4GameText.xml

Stage 1 of PYTHON_SPEC_R8.md 7. Not yet here (stage 2): the concept pages "The Five Destinies"
(Horizons_DA_CIV4NewConceptInfos.xml) and the hints - they describe the destinies' finished roads.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DA))
MOD = os.path.dirname(HZ)
sys.path.insert(0, os.path.join(DA, 'Python', 'Contrib'))
sys.dont_write_bytecode = True  # no __pycache__ inside Python\Contrib (the installer copies that folder)
import HzCrescendoData as D     # the generated tables (gen_da_data.py runs first)

OUT_MOD = os.path.join(DA, 'Modules', 'Horizons')
OUT_TXT = os.path.join(DA, 'XML', 'GameText', 'Modules', 'Horizons')
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'

# ------------------------------------------------------------------------------------------------ the table
# VICTORIES: (Type, display name, pedia). Order is FIXED (saves keep the on / off switches by position): append only.
VICTORIES = [
    ('VICTORY_HZ_VOYAGE', 'The Voyage',
     'Send the first ships of humankind to other stars, and keep the daughter worlds in the story of Sol. '
     'The road has five stations: the Institute of Stellar Cartography and the Precursor Probe Program, built by '
     'your own hands; The Fleet Is Away, reached when your civilization holds the Departure Halls of four ships that '
     'have left for good (worldships and seedships alike); Word of Landfall, reached forty turns later at Normal '
     'speed (longer on slower speeds); and the Beacon of the Daughter Worlds, a World Wonder that needs the other '
     'four. The ships cross the gulf for generations at a few percent of the speed of light: the victory is not '
     'their arrival but the promise kept to them.'),
    ('VICTORY_HZ_GARDEN', 'The Garden',
     'Make dead worlds live and restore the living one. The road has five stations: the Institute of Planetary '
     'Ecology and The Great Restoration, built on Earth; The Greening of Mars, reached when at least a quarter of '
     'all Martian land on the map (and never fewer than twelve plots) is green and inside your borders; Three '
     'Living Worlds, reached when you own three of the Terraformed World Wonders; and The Garden of Worlds, a World '
     'Wonder that needs the other four. On a map without Mars this destiny cannot be completed.'),
    ('VICTORY_HZ_CONCORD', 'The Concord',
     'Bind the Solar System together by consent rather than conquest. The road has five stations: the School of '
     'Interplanetary Envoys, built by your own hands; First Speaker of Sol, reached while a player of your team is '
     'the elected head of the General Assembly of Sol; The Charter of Sol, reached while you hold the First Speaker '
     'and at least four of the six articles of the Charter are in force; Open Skies, reached while you are at '
     'war with nobody and have open borders with at least half of the civilizations you know; and The Concord of '
     'Sol, a World Wonder that needs the other four. A station once reached is kept.'),
    ('VICTORY_HZ_CHRONICLE', 'The Chronicle',
     'Keep the memory of humankind for deep time. The road has four stations: the Hall of the Ages, built by your '
     'own hands; The Crafts Remembered, reached when you own twenty different crowns of the crafts (the capstone '
     'National Wonders of the threads of knowledge); The Wonders Kept, reached when you own thirty World Wonders, '
     'two or more from each of nine different eras; and The Long Chronicle, a World Wonder that needs the other '
     'three. The victory also asks for three cities at the culture level that the Cultural victory asks for.'),
]
CHRONICLE_CULTURE_CITIES = 3

# The concept pages "The Five Destinies" (PYTHON_SPEC 1). Links name the destiny batches' own pages.
CONCEPTS = [
    ('CONCEPT_HZ_DA_DESTINIES', 'The Five Destinies',
     'In the Stellar age a civilization can choose how its story ends. Five destinies are open to it, each a road of '
     'stations that ends in one great World Wonder, the finale:[NEWLINE]'
     '[ICON_BULLET][LINK=CONCEPT_HZ_DS_SWARM]The Dyson Swarm[\\LINK] - gather the light of the Sun itself;[NEWLINE]'
     '[ICON_BULLET][LINK=CONCEPT_HZ_DV_VOYAGE]The Voyage[\\LINK] - send the first ships to other stars;[NEWLINE]'
     '[ICON_BULLET][LINK=CONCEPT_HZ_DG_GARDEN]The Garden[\\LINK] - make Mars and other worlds live, and restore the '
     'Earth;[NEWLINE]'
     '[ICON_BULLET][LINK=CONCEPT_HZ_DC_CONCORD]The Concord[\\LINK] - bind the Solar System together in the General '
     'Assembly of Sol;[NEWLINE]'
     '[ICON_BULLET][LINK=CONCEPT_HZ_DK_CHRONICLE]The Chronicle[\\LINK] - keep the memory of humankind for deep time.'
     '[PARAGRAPH:2][BOLD]Stations[\\BOLD][NEWLINE]Some stations are built: an institute, a school, a hall, each a '
     'National Wonder that usually asks for the crowns (capstones) of two threads of knowledge. Others are reached: '
     'a fleet that has left, plots of Mars made green, an election won, wonders kept. A reached station appears in '
     'your capital at the start of one of your next turns once its condition holds (the slower checks run every '
     'fifth turn), and it is never taken away. The victory '
     'screen lists every station of a destiny with your count and that of your best rival.'
     '[PARAGRAPH:2][BOLD]The finale[\\BOLD][NEWLINE]Each finale needs all the other stations of its road and can be '
     'built only once in the whole world. Completing it fulfils the destiny: where its victory is switched on, the '
     'game is won at the end of that turn; in every game an Epilogue tells how the story ended and grants a lasting '
     'reward. The Chronicle also asks for three cities at the culture level of the Cultural victory. How the '
     'destinies behave in team games, after a lost capital and in a game of Mastery, and what the Great Filters '
     'are, is told in [LINK=CONCEPT_HZ_DA_DESTINIES_2]Destinies in Practice[\\LINK].'),
    ('CONCEPT_HZ_DA_DESTINIES_2', 'Destinies in Practice',
     '[BOLD]Teams[\\BOLD][NEWLINE]A station that is reached is reached by the whole team: every member receives it in '
     'its own capital, so every member can go on to build the finale.'
     '[PARAGRAPH:2][BOLD]A lost capital[\\BOLD][NEWLINE]Reached stations, the answer to the Great Filters, their '
     'lessons and the rewards of the Epilogues stand in the capital and are destroyed when it is taken. They are not '
     'lost for good: at the start of the next turn they are given back to the new capital.'
     '[PARAGRAPH:2][BOLD]A game of Mastery[\\BOLD][NEWLINE]Where the Mastery victory is switched on, no single destiny '
     'ends the game, but a fulfilled destiny is still recorded, its Epilogue still comes, and the Mastery table of '
     'the victory screen lists every destiny, its stations and whether it is fulfilled.'
     '[PARAGRAPH:2][BOLD]The Great Filters[\\BOLD][NEWLINE]Once a civilization reaches the Atomic age it is asked, '
     'once, whether it will face the Great Filters: twelve crises of the late ages, from nuclear brinkmanship to the '
     'long quiet of the sky. Each comes first as a warning and about ten turns later as a trial; at least 25 turns '
     'pass between one trial and the next warning, and the crises of ages a civilization has long left behind are '
     'skipped. A civilization that is ready - through a technology, the crown of a thread, enough of the right '
     'buildings or the Preparedness of its largest cities - meets the trial without loss and keeps its lesson; one '
     'that is not may pay for the same lesson or endure a passing loss in its capital.'
     '[PARAGRAPH:2][BOLD]Old games[\\BOLD][NEWLINE]A game begun before these technologies existed is offered them '
     'once, as the second volume of the Old Books. Stations that are reached (not built) need events: with the game '
     'option No Events they never appear.'),
]
HINTS = [
    'Every destiny ends in a finale that can be built only once in the world - watch the victory screen to see how '
    'far your rivals have come.',
    'A station that is reached (not built) appears in your capital at the start of a turn and is never taken away; '
    'if the capital falls, it returns to the new one.',
    'Facing the Great Filters is a choice made once. Technologies, the crowns of the Wall, Bell and Shadow threads '
    'and Preparedness make a civilization ready for them.',
]

PULSE_TRIGGER = D.PULSE_TRIGGER
PULSE_EVENT = 'EVENT_HZ_DA_PULSE_1'
BOOKS_TRIGGER = D.BOOKS_TRIGGER
BOOKS_EVENTS = D.BOOKS_EVENTS

TEXTS = [
    # messages of the pulse
    ('TXT_KEY_HZ_CRESCENDO_MARKER_OWN', 'A station of our destiny is reached: %s1.'),
    # the pulse (never shown: the trigger never fires)
    ('TXT_KEY_EVENT_TRIGGER_HZ_DA_PULSE', 'The keepers of the destinies take note of the state of the world.'),
    ('TXT_KEY_EVENT_HZ_DA_PULSE_1', 'Let it be noted.'),
    # the Old Books, second volume
    ('TXT_KEY_EVENT_TRIGGER_HZ_DA_OLD_BOOKS_2',
     'The scholars have found a second volume of the old books. Again they know more than our records do: crafts '
     'of games and pictures, of inns and gardens, of weather, walls and the mind, worked out by earlier ages, on '
     'which our own later learning rests, were never written down as ours. Nothing is lost, and nothing we know is '
     'taken from us. We can enter these discoveries in the records at once (point at the first choice to see how '
     'many there are and which; in a large realm this may take a moment), or let the scholars work through them one '
     'by one: they are cheap to research. This offer is made once.'),
    ('TXT_KEY_EVENT_HZ_DA_OLD_BOOKS_2_1', 'Add the second volume to the records.'),
    ('TXT_KEY_EVENT_HZ_DA_OLD_BOOKS_2_2', 'Leave the second volume to the scholars.'),
    ('TXT_KEY_EVENT_HZ_DA_OLD_BOOKS_2_1_HELP',
     'Technologies of earlier ages entered into the records at once, without research: %d1.'),
    ('TXT_KEY_EVENT_HZ_DA_OLD_BOOKS_2_1_HELP_TIME', 'In a very large empire entering them can take up to a minute.'),
    ('TXT_KEY_EVENT_HZ_DA_OLD_BOOKS_2_2_HELP',
     'Nothing is entered now; any of these technologies that later reaches us through knowledge shared with other '
     'nations arrives in the usual way, with its own announcement.'),
    ('TXT_KEY_HZ_CRESCENDO_AND_MORE', 'and %d1 more'),
    # the Destinies block of the victory screen's Mastery table (patch_victory_screen_DA.md)
    ('TXT_KEY_HZ_CRESCENDO_DESTINIES', 'Destinies'),
    ('TXT_KEY_HZ_CRESCENDO_FULFILLED', 'Fulfilled'),
    ('TXT_KEY_HZ_CRESCENDO_STATIONS', '%d1 of %d2 stations'),
    ('TXT_KEY_HZ_CRESCENDO_REACHED', 'Reached'),
    ('TXT_KEY_HZ_CRESCENDO_OLD_BOOKS_DONE', 'Technologies of earlier ages entered into the records: %d1.'),
]


# ------------------------------------------------------------------------------------------------ writers
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('wrote', os.path.relpath(path, HZ))


def culture_level():
    return D.CULTURE_LEVEL


def victories_xml():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch DA (round 8 Crescendo): the four destinies as victories. FIXED ORDER: a save '
           'keeps the victory switches by position (CvInitCore), so nothing may ever be inserted before or between '
           'these, and no victory file whose name sorts before this one may ever be added. Each victory is carried '
           'by building thresholds (VictoryThresholds, value 1) on the stations of the destiny batches DV, DG, DC, '
           'DK; a victory without any carrier would be won by every team at once - the tools refuse to assemble this '
           'batch without them. No delay, no movie. Generated by HorizonsDev/staging/DA/_work/gen_da.py. -->',
           '<Civ4VictoryInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
           '\t<VictoryInfos>']
    lvl = culture_level()
    for t, name, pedia in VICTORIES:
        out += ['\t\t<VictoryInfo>',
                '\t\t\t<Type>%s</Type>' % t,
                '\t\t\t<Description>TXT_KEY_%s</Description>' % t,
                '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t]
        if t == 'VICTORY_HZ_CHRONICLE':
            out += ['\t\t\t<CityCulture>%s</CityCulture>' % lvl,
                    '\t\t\t<iNumCultureCities>%d</iNumCultureCities>' % CHRONICLE_CULTURE_CITIES]
        out += ['\t\t</VictoryInfo>']
    out += ['\t</VictoryInfos>', '</Civ4VictoryInfo>', '']
    return '\n'.join(out)


def triggers_xml():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch DA (round 8 Crescendo). THE PULSE: tested every turn for every player that '
           'is no NPC (iWeight -1); its PythonCanDo runs the standing logic of the destinies (markers granted when '
           'their condition holds) and always answers False, so it never fires - and, never fired, it stays '
           'possible although it is not recurring. THE OLD BOOKS 2: once per player, '
           'the round-8 technologies an old game lacks. Python: Contrib/HzCrescendo.py through the hzCrescendo* '
           'wrappers in CvRandomEventInterface.py. Generated by HorizonsDev/staging/DA/_work/gen_da.py. -->',
           '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventTriggerInfos>']
    for t, text, events, recurring, py in (
            (PULSE_TRIGGER, 'TXT_KEY_EVENT_TRIGGER_HZ_DA_PULSE', (PULSE_EVENT,), 0, 'hzCrescendoPulse'),
            (BOOKS_TRIGGER, 'TXT_KEY_EVENT_TRIGGER_HZ_DA_OLD_BOOKS_2', BOOKS_EVENTS, 0, 'hzCrescendoCanOldBooks')):
        out += ['\t\t<EventTriggerInfo>',
                '\t\t\t<Type>%s</Type>' % t,
                '\t\t\t<TriggerTexts>',
                '\t\t\t\t<TriggerText>',
                '\t\t\t\t\t<Text>%s</Text>' % text,
                '\t\t\t\t\t<Era>NONE</Era>',
                '\t\t\t\t</TriggerText>',
                '\t\t\t</TriggerTexts>',
                '\t\t\t<iPercentGamesActive>100</iPercentGamesActive>',
                '\t\t\t<iWeight>-1</iWeight>',
                '\t\t\t<Events>']
        out += ['\t\t\t\t<Event>%s</Event>' % e for e in events]
        out += ['\t\t\t</Events>',
                '\t\t\t<bRecurring>%d</bRecurring>' % recurring,
                '\t\t\t<bShowPlot>0</bShowPlot>',
                '\t\t\t<PythonCanDo>%s</PythonCanDo>' % py,
                '\t\t</EventTriggerInfo>']
    out += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>', '']
    return '\n'.join(out)


def events_xml():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch DA (round 8 Crescendo): the events of the pulse (never applied: its trigger '
           'never fires) and of the Old Books 2 (choice 1 enters the technologies in Python and is always possible; '
           'choice 2 has no effect and is offered to human players only, so an AI always takes choice 1). '
           'Generated by HorizonsDev/staging/DA/_work/gen_da.py. -->',
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for t, extra in ((PULSE_EVENT, []),
                     (BOOKS_EVENTS[0], ['<PythonCallback>hzCrescendoDoOldBooks</PythonCallback>',
                                        '<PythonHelp>hzCrescendoOldBooksHelp</PythonHelp>']),
                     (BOOKS_EVENTS[1], ['<PythonCanDo>hzCrescendoCanDefer</PythonCanDo>',
                                        '<PythonHelp>hzCrescendoOldBooksHelp</PythonHelp>'])):
        out += ['\t\t<EventInfo>',
                '\t\t\t<Type>%s</Type>' % t,
                '\t\t\t<Description>TXT_KEY_%s</Description>' % t]
        out += ['\t\t\t' + x for x in extra]
        out += ['\t\t\t<Button>%s</Button>' % BUTTON,
                '\t\t\t<iAIValue>1</iAIValue>',
                '\t\t</EventInfo>']
    out += ['\t</EventInfos>', '</Civ4EventInfos>', '']
    return '\n'.join(out)


def concepts_xml():
    out = ['<?xml version="1.0"?>',
           '<!-- Horizons module, batch DA (round 8 Crescendo): the two concept pages "The Five Destinies" (overview and '
           'practice; each destiny batch has its own two pages). Generated by HorizonsDev/staging/DA/_work/gen_da.py. -->',
           '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<NewConceptInfos>']
    for t, name, page in CONCEPTS:
        out += ['\t\t<NewConceptInfo>', '\t\t\t<Type>%s</Type>' % t, '\t\t\t<Description>TXT_KEY_%s</Description>' % t,
                '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t, '\t\t</NewConceptInfo>']
    out += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    return '\n'.join(out)


def text_xml():
    rows = []
    for t, name, pedia in VICTORIES:
        rows.append(('TXT_KEY_' + t, name))
        rows.append(('TXT_KEY_' + t + '_PEDIA', pedia))
    for t, name, page in CONCEPTS:
        rows.append(('TXT_KEY_' + t, name))
        rows.append(('TXT_KEY_' + t + '_PEDIA', page))
    rows += TEXTS
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in rows:
        for ch in v:
            assert ord(ch) < 128, (k, v)
        out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    return '\n'.join(out)


def main():
    assert [v[0] for v in VICTORIES] == list(D.VICTORIES), 'victory order differs from the data module'
    write(os.path.join(OUT_MOD, 'Horizons_DA_CIV4VictoryInfo.xml'), victories_xml())
    write(os.path.join(OUT_MOD, 'Horizons_DA_CIV4EventTriggerInfos.xml'), triggers_xml())
    write(os.path.join(OUT_MOD, 'Horizons_DA_CIV4EventInfos.xml'), events_xml())
    write(os.path.join(OUT_MOD, 'Horizons_DA_CIV4NewConceptInfos.xml'), concepts_xml())
    write(os.path.join(OUT_TXT, 'Horizons_DA_CIV4GameText.xml'), text_xml())
    import json
    for h in HINTS:
        assert all(ord(ch) < 128 for ch in h) and '%' not in h, h
    write(os.path.join(DA, 'hints_DA.json'), json.dumps(HINTS, indent=2) + '\n')


if __name__ == '__main__':
    main()
