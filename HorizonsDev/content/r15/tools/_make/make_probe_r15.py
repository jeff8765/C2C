# -*- coding: utf-8 -*-
"""The tools' throw-away probe batch ZZ of round 15 (Stage A proof).

    python -B make_probe_r15.py            writes the CLEAN probe  content\\r15\\staging\\_probe\\ZZ
                                           and the FAULTED copy    content\\r15\\tools\\_proof\\stage\\_probe\\ZZ
Then:
    python -B ..\\validate_r15.py ..\\..\\staging\\_probe\\ZZ                                       expect ERRORS: 0
    HZ_R15_STAGING=<tools>\\_proof\\stage python -B ..\\validate_r15.py <tools>\\_proof\\stage\\_probe\\ZZ  expect the
                                           faults F1-F10 below, each by its rule
Both folders are deleted by the proof runner when done (prove_r15.py); nothing here is content.
"""
import io
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
T15 = os.path.dirname(HERE)
R15 = os.path.dirname(T15)
CLEAN = os.path.join(R15, 'staging', '_probe', 'ZZ')
FAULT = os.path.join(T15, '_proof', 'stage', '_probe', 'ZZ')

BTN = '\t\t\t<Button>,Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5</Button>\n'
HEAD = "<?xml version='1.0' encoding='UTF-8'?>\n<!-- tools probe ZZ of round 15 (throw-away) -->\n"
PEDIA = ('A probe entry written by the tools to prove the round-15 validator. It stands for an ordinary building of the '
         'interstellar programme: a hall where engineers test the software that lets a craft decide for itself when '
         'the answer from home would take years to arrive. The text has no meaning in the game and is deleted after '
         'the proof. It is long enough to sit inside the word window of the house rules for buildings, which asks '
         'for between ninety and one hundred and sixty words, so that the word count rule stays quiet here while '
         'the other rules are proven, one by one, against this small folder and its faulted copy, which carries '
         'one deliberate mistake for every rule that the authors of this round must keep.')


def building(t, tech, cost, extra=''):
    return ('\t\t<BuildingInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<Description>TXT_KEY_%s</Description>\n'
            '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>\n\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>\n'
            '\t\t\t<Advisor>ADVISOR_SCIENCE</Advisor>\n\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>\n'
            '\t\t\t<PrereqTech>%s</PrereqTech>\n\t\t\t<iCost>%d</iCost>\n'
            '\t\t\t<MapCategoryTypes>\n\t\t\t\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>\n'
            '\t\t\t</MapCategoryTypes>\n'
            '\t\t\t<CommerceChanges>\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t\t<iCommerce>20</iCommerce>\n'
            '\t\t\t</CommerceChanges>\n%s\t\t</BuildingInfo>\n' % (t, t, t, t, t, tech, cost, extra))


def texts(rows):
    out = ['<?xml version=\'1.0\' encoding=\'UTF-8\'?>\n<Civ4GameText xmlns="http://www.firaxis.com">\n']
    for k, v in rows:
        out.append('\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (k, v))
    out.append('</Civ4GameText>\n')
    return ''.join(out)


def write(root, rel, s):
    p = os.path.join(root, *rel.split('/'))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


def make(root, faults):
    if os.path.isdir(root):
        shutil.rmtree(root)
    B = 'BUILDING_HZ_ZZ_PROBE_HALL'
    blds = [building(B, 'TECH_HZ_MISSION_AUTONOMY', 7805)]
    tx = [('TXT_KEY_' + B, 'Zeta Probe Hall'), ('TXT_KEY_%s_PEDIA' % B, PEDIA),
          ('TXT_KEY_%s_STRATEGY' % B, 'A probe building: plus twenty research.')]
    trig = ('\t\t<EventTriggerInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<WorldNewsTexts>\n\t\t\t\t<Text>TXT_KEY_%s</Text>\n'
            '\t\t\t</WorldNewsTexts>\n\t\t\t<TriggerTexts>\n\t\t\t\t<TriggerText>\n\t\t\t\t\t<Text>TXT_KEY_EVENT_TRIGGER_%s_1</Text>\n'
            '\t\t\t\t\t<Era>NONE</Era>\n\t\t\t\t</TriggerText>\n\t\t\t</TriggerTexts>\n'
            '\t\t\t<EventArt>Art/Event_Images/Horizons/hz_age_ancient.dds</EventArt>\n'
            '\t\t\t<iPercentGamesActive>100</iPercentGamesActive>\n\t\t\t<iWeight>-1</iWeight>\n%s'
            '\t\t\t<Events>\n\t\t\t\t<Event>EVENT_HZ_ZZ_PROBE_1</Event>\n\t\t\t\t<Event>EVENT_HZ_ZZ_PROBE_2</Event>\n'
            '\t\t\t</Events>\n\t\t\t<bPickCity>1</bPickCity>\n\t\t\t<bShowPlot>0</bShowPlot>\n%s\t\t</EventTriggerInfo>\n')
    gate = ('\t\t\t<BuildingsRequired>\n\t\t\t\t<Building>BUILDING_HZ_DEPARTURE_ALPHA_CENTAURI</Building>\n'
            '\t\t\t</BuildingsRequired>\n\t\t\t<iNumBuildings>1</iNumBuildings>\n')
    T = 'EVENTTRIGGER_HZ_ZZ_PROBE'
    trigs = [trig % (T, T, T[len('EVENTTRIGGER_'):], gate, '\t\t\t<PythonCanDo>hzVoyagesStory</PythonCanDo>\n')]
    tx += [('TXT_KEY_' + T, 'A probe story fired in [CITY_NAME].'),
           ('TXT_KEY_EVENT_TRIGGER_HZ_ZZ_PROBE_1', 'A probe story of the tools. Nothing happens.'),
           ('TXT_KEY_EVENT_HZ_ZZ_PROBE_1', 'Hold a small feast.'), ('TXT_KEY_EVENT_HZ_ZZ_PROBE_2', 'Let it pass.')]
    evs = ('\t\t<EventInfo>\n\t\t\t<Type>EVENT_HZ_ZZ_PROBE_1</Type>\n\t\t\t<Description>TXT_KEY_EVENT_HZ_ZZ_PROBE_1</Description>\n'
           '\t\t\t<bPickCity>1</bPickCity>\n\t\t\t<iHappyTurns>5</iHappyTurns>\n' + BTN + '\t\t\t<iAIValue>1</iAIValue>\n\t\t</EventInfo>\n'
           '\t\t<EventInfo>\n\t\t\t<Type>EVENT_HZ_ZZ_PROBE_2</Type>\n\t\t\t<Description>TXT_KEY_EVENT_HZ_ZZ_PROBE_2</Description>\n'
           + BTN + '\t\t\t<iAIValue>1</iAIValue>\n\t\t</EventInfo>\n')
    P = 'PROJECT_HZ_ZZ_PROBE'
    proj = ('\t\t<ProjectInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<Description>TXT_KEY_%s</Description>\n'
            '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>\n\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>\n'
            '\t\t\t<MapCategoryTypes>\n\t\t\t\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>\n\t\t\t</MapCategoryTypes>\n'
            '\t\t\t<TechPrereq>TECH_HZ_EXOCARTOGRAPHY</TechPrereq>\n\t\t\t<iMaxTeamInstances>1</iMaxTeamInstances>\n'
            '\t\t\t<iCost>90840</iCost>\n\t\t\t<CommerceModifiers>\n\t\t\t\t<iCommerce>0</iCommerce>\n'
            '\t\t\t\t<iCommerce>2</iCommerce>\n\t\t\t</CommerceModifiers>\n\t\t</ProjectInfo>\n' % (P, P, P, P))
    tx += [('TXT_KEY_' + P, 'Zeta Probe Survey'), ('TXT_KEY_%s_PEDIA' % P, PEDIA),
           ('TXT_KEY_%s_STRATEGY' % P, 'A probe project.')]
    extra = {}
    if faults:
        # F1 cut-off (Writing, live column far before 171); F2 the doubling tag; F3 a wrong price
        blds.append(building('BUILDING_HZ_ZZ_EARLY', 'TECH_WRITING', 5000))
        blds.append(building('BUILDING_HZ_ZZ_EVERY', 'TECH_HZ_MISSION_AUTONOMY', 7805,
                             '\t\t\t<GlobalBuildingExtraCommerces>\n\t\t\t\t<GlobalBuildingExtraCommerce>\n'
                             '\t\t\t\t\t<BuildingType>BUILDING_HZ_ZZ_PROBE_HALL</BuildingType>\n'
                             '\t\t\t\t\t<CommerceType>COMMERCE_RESEARCH</CommerceType>\n\t\t\t\t\t<iChange>1</iChange>\n'
                             '\t\t\t\t</GlobalBuildingExtraCommerce>\n\t\t\t</GlobalBuildingExtraCommerces>\n'))
        blds.append(building('BUILDING_HZ_ZZ_PRICE', 'TECH_HZ_MISSION_AUTONOMY', 9999))
        # F5 a stage marker outside LK
        blds.append(building('BUILDING_HZ_LV_ALPHA_CENTAURI_S1', 'TECH_HZ_MISSION_AUTONOMY', 7805))
        for t, n in (('BUILDING_HZ_ZZ_EARLY', 'Zeta Early Hall'), ('BUILDING_HZ_ZZ_EVERY', 'Zeta Every Hall'),
                     ('BUILDING_HZ_ZZ_PRICE', 'Zeta Price Hall'), ('BUILDING_HZ_LV_ALPHA_CENTAURI_S1', 'Zeta Marker')):
            tx += [('TXT_KEY_' + t, n), ('TXT_KEY_%s_PEDIA' % t, PEDIA), ('TXT_KEY_%s_STRATEGY' % t, 'Probe.')]
        # F4 an unknown hook; F10 an ungated trigger
        T2, T3 = 'EVENTTRIGGER_HZ_ZZ_HOOK', 'EVENTTRIGGER_HZ_ZZ_LOOSE'
        trigs.append(trig % (T2, T2, T2[len('EVENTTRIGGER_'):], gate, '\t\t\t<PythonCanDo>hzVoyagesNoSuchHook</PythonCanDo>\n'))
        trigs.append(trig % (T3, T3, T3[len('EVENTTRIGGER_'):], '', ''))
        for t in (T2, T3):
            tx += [('TXT_KEY_' + t, 'Probe.'), ('TXT_KEY_EVENT_TRIGGER_%s_1' % t[len('EVENTTRIGGER_'):], 'Probe.')]
        # F7 a TechInfo; F6 a Python file outside _work
        extra['Modules/Horizons/Horizons_ZZ_CIV4TechInfos.xml'] = (
            HEAD + '<Civ4TechInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TechnologiesSchema.xml">\n\t<TechInfos>\n'
            '\t\t<TechInfo>\n\t\t\t<Type>TECH_HZ_ZZ_PROBE</Type>\n\t\t\t<Description>TXT_KEY_TECH_HZ_ZZ_PROBE</Description>\n'
            '\t\t\t<iCost>1000</iCost>\n\t\t</TechInfo>\n\t</TechInfos>\n</Civ4TechInfos>\n')
        tx += [('TXT_KEY_TECH_HZ_ZZ_PROBE', 'Zeta Probe Technology')]
        extra['Python/stray_probe.py'] = '# a stray Python file (fault F6)\n'
        # F8 a non-ASCII byte; F9 a colon in a Description
        tx = [(k, (v + ' café') if k == 'TXT_KEY_BUILDING_HZ_ZZ_PRICE_STRATEGY' else v) for k, v in tx]
        tx = [(k, 'Zeta: Price Hall' if k == 'TXT_KEY_BUILDING_HZ_ZZ_PRICE' else v) for k, v in tx]
    write(root, 'Modules/Horizons/Horizons_ZZ_CIV4BuildingInfos.xml',
          HEAD + '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">\n\t<BuildingInfos>\n'
          + ''.join(blds) + '\t</BuildingInfos>\n</Civ4BuildingInfos>\n')
    write(root, 'Modules/Horizons/Horizons_ZZ_CIV4EventTriggerInfos.xml',
          HEAD + '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">\n\t<EventTriggerInfos>\n'
          + ''.join(trigs) + '\t</EventTriggerInfos>\n</Civ4EventTriggerInfos>\n')
    write(root, 'Modules/Horizons/Horizons_ZZ_CIV4EventInfos.xml',
          HEAD + '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">\n\t<EventInfos>\n'
          + evs + '\t</EventInfos>\n</Civ4EventInfos>\n')
    write(root, 'Modules/Horizons/Horizons_ZZ_CIV4ProjectInfo.xml',
          HEAD + '<Civ4ProjectInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">\n\t<ProjectInfos>\n'
          + proj + '\t</ProjectInfos>\n</Civ4ProjectInfo>\n')
    for rel, s in extra.items():
        write(root, rel, s)
    write(root, 'XML/GameText/Modules/Horizons/Horizons_ZZ_CIV4GameText.xml', texts(tx))


if __name__ == '__main__':
    make(CLEAN, False)
    make(FAULT, True)
    print('wrote %s and %s' % (CLEAN, FAULT))
