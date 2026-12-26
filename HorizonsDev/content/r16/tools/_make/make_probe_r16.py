# -*- coding: utf-8 -*-
"""The tools' throw-away probe batch ZZ of round 16 (Stage A proof).

    python -B make_probe_r16.py            writes the CLEAN probe  content\\r16\\staging\\_probe\\ZZ
                                           and the FAULTED copy    content\\r16\\tools\\_proof\\stage\\_probe\\ZZ
Then:
    python -B ..\\validate_r16.py ..\\..\\staging\\_probe\\ZZ                                       expect ERRORS: 0
    HZ_R16_STAGING=<tools>\\_proof\\stage python -B ..\\validate_r16.py <tools>\\_proof\\stage\\_probe\\ZZ  expect the
                                           faults F1-F13 below, each by its rule
The clean probe holds what round 16 stages that the base did not see before: an ordinary building at Swarm
Orchestration, a capital marker and a space effect building (ST form), a gated story on hzSunwardStory, the two sparse
cost entries (DY form) and a sparse unit merge entry (MF form). Both folders are deleted by prove_r16.py.
"""
import io
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
T16 = os.path.dirname(HERE)
R16 = os.path.dirname(T16)
CLEAN = os.path.join(R16, 'staging', '_probe', 'ZZ')
FAULT = os.path.join(T16, '_proof', 'stage', '_probe', 'ZZ')

BTN = '\t\t\t<Button>,Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5</Button>\n'
HEAD = "<?xml version='1.0' encoding='UTF-8'?>\n<!-- tools probe ZZ of round 16 (throw-away) -->\n"
PEDIA = ('A probe entry written by the tools to prove the round-16 validator. It stands for an ordinary building of the '
         'swarm road: a yard where engineers fold thin reflective films into the frames that will carry them sunward, '
         'and test how each frame turns its face to the light. The text has no meaning in the game and is deleted after '
         'the proof. It is long enough to sit inside the word window of the house rules for buildings, which asks '
         'for between ninety and one hundred and sixty words, so that the word count rule stays quiet here while '
         'the other rules are proven, one by one, against this small folder and its faulted copy, which carries '
         'one deliberate mistake for every rule that the authors of this round must keep.')
SPACE = ('CISLUNAR', 'LUNAR', 'MARTIAN', 'VENUSIAN', 'JOVIAN', 'SOLAR_SYSTEM', 'TITANIC')


def cats(names):
    return ('\t\t\t<MapCategoryTypes>\n' + ''.join('\t\t\t\t<MapCategoryType>MAPCATEGORY_%s</MapCategoryType>\n' % c
                                                for c in names) + '\t\t\t</MapCategoryTypes>\n')


def building(t, tech, cost, extra='', mapcats=('EARTH',)):
    return ('\t\t<BuildingInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<Description>TXT_KEY_%s</Description>\n'
            '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>\n\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>\n'
            '\t\t\t<Advisor>ADVISOR_SCIENCE</Advisor>\n\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>\n'
            '%s\t\t\t<iCost>%d</iCost>\n%s'
            '\t\t\t<CommerceChanges>\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t\t<iCommerce>20</iCommerce>\n'
            '\t\t\t</CommerceChanges>\n%s\t\t</BuildingInfo>\n'
            % (t, t, t, t, t, ('\t\t\t<PrereqTech>%s</PrereqTech>\n' % tech) if tech else '', cost, cats(mapcats), extra))


def marker(t, cost=-1, mapcats=('EARTH',) + SPACE, never=True):
    return ('\t\t<BuildingInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<Description>TXT_KEY_%s</Description>\n'
            '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>\n\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>\n'
            '\t\t\t<Advisor>ADVISOR_SCIENCE</Advisor>\n\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>\n%s'
            '\t\t\t<bNukeImmune>1</bNukeImmune>\n\t\t\t<iCost>%d</iCost>\n%s'
            '\t\t\t<CommerceChanges>\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t\t<iCommerce>600</iCommerce>\n'
            '\t\t\t</CommerceChanges>\n\t\t</BuildingInfo>\n'
            % (t, t, t, t, t, '\t\t\t<bNeverCapture>1</bNeverCapture>\n' if never else '', cost, cats(mapcats)))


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
    B, M, R = 'BUILDING_HZ_SW_ZZ_HALL', 'BUILDING_HZ_SW_ZZ_STAGE_1', 'BUILDING_HZ_SW_ZZ_RECTENNA_B1'
    blds = [building(B, 'TECH_HZ_SWARM_ORCHESTRATION', 9105), marker(M), marker(R, mapcats=SPACE, never=False)]
    tx = []
    for t, n in ((B, 'Zeta Probe Yard'), (M, 'Zeta Probe Marker'), (R, 'Zeta Probe Receiver')):
        tx += [('TXT_KEY_' + t, n), ('TXT_KEY_%s_PEDIA' % t, PEDIA), ('TXT_KEY_%s_STRATEGY' % t, 'A probe building.')]
    trig = ('\t\t<EventTriggerInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<WorldNewsTexts>\n\t\t\t\t<Text>TXT_KEY_%s</Text>\n'
            '\t\t\t</WorldNewsTexts>\n\t\t\t<TriggerTexts>\n\t\t\t\t<TriggerText>\n\t\t\t\t\t<Text>TXT_KEY_EVENT_TRIGGER_%s_1</Text>\n'
            '\t\t\t\t\t<Era>NONE</Era>\n\t\t\t\t</TriggerText>\n\t\t\t</TriggerTexts>\n'
            '\t\t\t<EventArt>Art/Event_Images/Horizons/hz_age_ancient.dds</EventArt>\n'
            '\t\t\t<iPercentGamesActive>100</iPercentGamesActive>\n\t\t\t<iWeight>-1</iWeight>\n%s'
            '\t\t\t<Events>\n\t\t\t\t<Event>EVENT_HZ_SW_ZZ_PROBE_1</Event>\n\t\t\t\t<Event>EVENT_HZ_SW_ZZ_PROBE_2</Event>\n'
            '\t\t\t</Events>\n\t\t\t<bPickCity>1</bPickCity>\n\t\t\t<bShowPlot>0</bShowPlot>\n%s\t\t</EventTriggerInfo>\n')
    gate = ('\t\t\t<BuildingsRequired>\n\t\t\t\t<Building>%s</Building>\n\t\t\t</BuildingsRequired>\n'
            '\t\t\t<iNumBuildings>1</iNumBuildings>\n' % M)
    T = 'EVENTTRIGGER_HZ_SW_ZZ_PROBE'
    trigs = [trig % (T, T, T[len('EVENTTRIGGER_'):], gate, '\t\t\t<PythonCanDo>hzSunwardStory</PythonCanDo>\n')]
    tx += [('TXT_KEY_' + T, 'A probe story fired in [CITY_NAME].'),
           ('TXT_KEY_EVENT_TRIGGER_HZ_SW_ZZ_PROBE_1', 'A probe story of the tools. Nothing happens.'),
           ('TXT_KEY_EVENT_HZ_SW_ZZ_PROBE_1', 'Hold a small feast.'), ('TXT_KEY_EVENT_HZ_SW_ZZ_PROBE_2', 'Let it pass.')]
    evs = ('\t\t<EventInfo>\n\t\t\t<Type>EVENT_HZ_SW_ZZ_PROBE_1</Type>\n\t\t\t<Description>TXT_KEY_EVENT_HZ_SW_ZZ_PROBE_1</Description>\n'
           '\t\t\t<bPickCity>1</bPickCity>\n\t\t\t<iHappyTurns>5</iHappyTurns>\n' + BTN + '\t\t\t<iAIValue>1</iAIValue>\n\t\t</EventInfo>\n'
           '\t\t<EventInfo>\n\t\t\t<Type>EVENT_HZ_SW_ZZ_PROBE_2</Type>\n\t\t\t<Description>TXT_KEY_EVENT_HZ_SW_ZZ_PROBE_2</Description>\n'
           + BTN + '\t\t\t<iAIValue>1</iAIValue>\n\t\t</EventInfo>\n')
    tech_entry = '\t\t<TechInfo>\n\t\t\t<Type>TECH_KARDASHEV_ASCENSION</Type>\n\t\t\t<iCost>650000</iCost>\n%s\t\t</TechInfo>\n'
    coord = '\t\t<BuildingInfo>\n\t\t\t<Type>BUILDING_DYSON_SWARM_COORDINATOR</Type>\n\t\t\t<iCost>80000</iCost>\n\t\t</BuildingInfo>\n'
    unit = ('\t\t<UnitInfo>\n\t\t\t<Type>UNIT_HZ_SWARM_RIGGER</Type>\n\t\t\t<Builds>\n'
            '\t\t\t\t<BuildType>BUILD_HZ_MIRROR_SWARM</BuildType>\n\t\t\t</Builds>\n'
            '\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>\n\t\t</UnitInfo>\n')
    unit_file = 'Modules/Horizons/zDepend_Horizons_ZZ_CIV4UnitInfos.xml'
    tech_extra = ''
    coord_file = 'Modules/Horizons/zDepend_Horizons_ZZ_CIV4BuildingInfos.xml'
    extra = {}
    if faults:
        # F1 cut-off (Writing); F2 the doubling tag; F3 a wrong price
        blds.append(building('BUILDING_HZ_SW_ZZ_EARLY', 'TECH_WRITING', 5000))
        blds.append(building('BUILDING_HZ_SW_ZZ_EVERY', 'TECH_HZ_SWARM_ORCHESTRATION', 9105,
                             '\t\t\t<GlobalBuildingExtraCommerces>\n\t\t\t\t<GlobalBuildingExtraCommerce>\n'
                             '\t\t\t\t\t<BuildingType>%s</BuildingType>\n'
                             '\t\t\t\t\t<CommerceType>COMMERCE_RESEARCH</CommerceType>\n\t\t\t\t\t<iChange>1</iChange>\n'
                             '\t\t\t\t</GlobalBuildingExtraCommerce>\n\t\t\t</GlobalBuildingExtraCommerces>\n' % B))
        blds.append(building('BUILDING_HZ_SW_ZZ_PRICE', 'TECH_HZ_SWARM_ORCHESTRATION', 9999))
        # F5 an effect building that Earth cities would get; F7 a marker with a price; F12 a Type without the prefix
        blds.append(marker('BUILDING_HZ_SW_ZZ_RECTENNA_B2', never=False))
        blds.append(marker('BUILDING_HZ_SW_ZZ_STAGE_2', cost=500))
        blds.append(building('BUILDING_HZ_ZZ_NOPREFIX', 'TECH_HZ_SWARM_ORCHESTRATION', 9105))
        for t, n in (('BUILDING_HZ_SW_ZZ_EARLY', 'Zeta Early Hall'), ('BUILDING_HZ_SW_ZZ_EVERY', 'Zeta Every Hall'),
                     ('BUILDING_HZ_SW_ZZ_PRICE', 'Zeta Price Hall'), ('BUILDING_HZ_SW_ZZ_RECTENNA_B2', 'Zeta Receiver Two'),
                     ('BUILDING_HZ_SW_ZZ_STAGE_2', 'Zeta Marker Two'), ('BUILDING_HZ_ZZ_NOPREFIX', 'Zeta Noprefix Hall')):
            tx += [('TXT_KEY_' + t, n), ('TXT_KEY_%s_PEDIA' % t, PEDIA), ('TXT_KEY_%s_STRATEGY' % t, 'Probe.')]
        # F4 an unknown hook; F10 an ungated trigger
        T2, T3 = 'EVENTTRIGGER_HZ_SW_ZZ_HOOK', 'EVENTTRIGGER_HZ_SW_ZZ_LOOSE'
        trigs.append(trig % (T2, T2, T2[len('EVENTTRIGGER_'):], gate, '\t\t\t<PythonCanDo>hzSunwardNoSuchHook</PythonCanDo>\n'))
        trigs.append(trig % (T3, T3, T3[len('EVENTTRIGGER_'):], '', ''))
        for t in (T2, T3):
            tx += [('TXT_KEY_' + t, 'Probe.'), ('TXT_KEY_EVENT_TRIGGER_%s_1' % t[len('EVENTTRIGGER_'):], 'Probe.')]
        # F11 a sparse cost entry with a second tag; F13 a unit merge entry outside the zDepend file
        tech_extra = '\t\t\t<iGridX>188</iGridX>\n'
        unit_file = 'Modules/Horizons/Horizons_ZZ_CIV4UnitInfos.xml'
        # F14 a sparse cost entry outside the zDepend file (section C of R16_TOOLS.md)
        coord_file = 'Modules/Horizons/Horizons_ZZ_CIV4BuildingInfos.xml'
        # F6 a Python file outside _work
        extra['Python/stray_probe.py'] = '# a stray Python file (fault F6)\n'
        # F8 a non-ASCII byte; F9 a colon in a Description
        tx = [(k, (v + ' café') if k == 'TXT_KEY_BUILDING_HZ_SW_ZZ_PRICE_STRATEGY' else v) for k, v in tx]
        tx = [(k, 'Zeta: Price Hall' if k == 'TXT_KEY_BUILDING_HZ_SW_ZZ_PRICE' else v) for k, v in tx]
    bhead = HEAD + '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">\n\t<BuildingInfos>\n'
    bfoot = '\t</BuildingInfos>\n</Civ4BuildingInfos>\n'
    if coord_file.endswith('/Horizons_ZZ_CIV4BuildingInfos.xml'):
        write(root, coord_file, bhead + ''.join(blds) + coord + bfoot)
    else:
        write(root, 'Modules/Horizons/Horizons_ZZ_CIV4BuildingInfos.xml', bhead + ''.join(blds) + bfoot)
        write(root, coord_file, bhead + coord + bfoot)
    write(root, 'Modules/Horizons/zDepend_Horizons_ZZ_CIV4TechInfos.xml',
          HEAD + '<Civ4TechInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TechnologiesSchema.xml">\n\t<TechInfos>\n'
          + tech_entry % tech_extra + '\t</TechInfos>\n</Civ4TechInfos>\n')
    write(root, unit_file,
          HEAD + '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">\n\t<UnitInfos>\n'
          + unit + '\t</UnitInfos>\n</Civ4UnitInfos>\n')
    write(root, 'Modules/Horizons/Horizons_ZZ_CIV4EventTriggerInfos.xml',
          HEAD + '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">\n\t<EventTriggerInfos>\n'
          + ''.join(trigs) + '\t</EventTriggerInfos>\n</Civ4EventTriggerInfos>\n')
    write(root, 'Modules/Horizons/Horizons_ZZ_CIV4EventInfos.xml',
          HEAD + '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">\n\t<EventInfos>\n'
          + evs + '\t</EventInfos>\n</Civ4EventInfos>\n')
    # MF form: one FeatureChange build, its placeholder improvement and the feature, taken at run time from round 12's
    # installed batch KS (the model batch of MF) with probe Types and the round-16 technology
    ks = os.path.join(os.path.dirname(os.path.dirname(R16)), 'staging', 'KS', 'Modules', 'Horizons')
    ren = (('BUILD_HZ_THAW_GROUND', 'BUILD_HZ_SW_ZZ_LAY'), ('IMPROVEMENT_HZ_THAW_WORKS', 'IMPROVEMENT_HZ_SW_ZZ_SITE'),
           ('FEATURE_HZ_THAW_FIELDS', 'FEATURE_HZ_SW_ZZ_FILMS'), ('ART_DEF_FEATURE_HZ_SW_ZZ_FILMS', 'ART_DEF_FEATURE_HZ_THAW_FIELDS'),
           ('TECH_HZ_SOLID_STATE_GREENHOUSE', 'TECH_HZ_SWARM_ORCHESTRATION'))
    for kind, fn in (('BuildInfo', 'BuildInfos'), ('ImprovementInfo', 'ImprovementInfos'), ('FeatureInfo', 'FeatureInfos')):
        src = io.open(os.path.join(ks, 'Horizons_KS_CIV4%s.xml' % fn), encoding='utf-8').read()
        a = src.index('<%s>' % kind)
        z = src.index('</%s>' % kind, a) + len('</%s>' % kind)
        body = src[a:z]
        for x, y in ren:
            body = body.replace(x, y)
        root_tag = src[src.index('<Civ4'):].split()[0][1:]
        write(root, 'Modules/Horizons/Horizons_ZZ_CIV4%s.xml' % fn,
              HEAD + '<%s xmlns="x-schema:../../XML/Schema/C2C_CIV4%sSchema.xml">\n\t<%ss>\n\t\t%s\n\t</%ss>\n</%s>\n'
              % (root_tag, 'Terrain' if kind != 'BuildInfo' else 'Units', kind, body, kind, root_tag))
    tx += [('TXT_KEY_BUILD_HZ_SW_ZZ_LAY', 'Zeta Lay Probe'), ('TXT_KEY_BUILD_HZ_SW_ZZ_LAY_HELP', 'A probe build.'),
           ('TXT_KEY_IMPROVEMENT_HZ_SW_ZZ_SITE', 'Zeta Probe Site'), ('TXT_KEY_FEATURE_HZ_SW_ZZ_FILMS', 'Zeta Probe Films'),
           ('TXT_KEY_FEATURE_HZ_SW_ZZ_FILMS_PEDIA', 'A probe feature of the tools.')]
    for rel, s in extra.items():
        write(root, rel, s)
    write(root, 'XML/GameText/Modules/Horizons/Horizons_ZZ_CIV4GameText.xml', texts(tx))


if __name__ == '__main__':
    make(CLEAN, False)
    make(FAULT, True)
    print('wrote %s and %s' % (CLEAN, FAULT))
