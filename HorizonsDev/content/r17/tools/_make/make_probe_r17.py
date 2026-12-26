# -*- coding: utf-8 -*-
"""Writes round 17's throw-away probe batch ZZ: the clean probe (content\\r17\\staging\\_probe\\ZZ), a faulted copy
(content\\r17\\tools\\_proof\\stage\\_probe\\ZZ) and the proof plan (content\\r17\\tools\\_proof\\plan_zz.tsv, ZZ's own rows,
so R17-NEED can be proven). Writes only inside content\\r17. Run by prove_r17.py."""
import io
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
T17 = os.path.dirname(HERE)
R17 = os.path.dirname(T17)
CLEAN = os.path.join(R17, 'staging', '_probe', 'ZZ')
ALT = os.path.join(T17, '_proof', 'stage')
FAULT = os.path.join(ALT, '_probe', 'ZZ')
PLAN = os.path.join(T17, '_proof', 'plan_zz.tsv')

PEDIA = ('This probe entry exists only to test the round seventeen author tools and is deleted again within the same '
         'run. It stands for an ordinary building of the era, written in the shape of the round fourteen infill '
         'batches, with a name, a strategy line, a civilopedia text of the house length and one button. Nothing here '
         'is history; the text only fills the word window the validator asks for, so that the clean probe shows what '
         'a sound batch looks like and the faulted copy shows that every round seventeen rule catches its own fault. '
         'The tools agent writes it, runs the checks and removes it, and the claims file keeps no row of it afterwards.')

# (Type tail, name, kind, tech, iCost, extra XML inside the entry)
CLEAN_ITEMS = [
    ('ZZ_KNAPPING_FLOOR', 'Zeta Knapping Floor', 'REG', 'TECH_TRAILS', 20,
     '<YieldChanges><iYield>0</iYield><iYield>1</iYield></YieldChanges><YieldModifiers><iYield>0</iYield><iYield>5</iYield></YieldModifiers>'),
    ('ZZ_CANDLE_HALL', 'Zeta Candle Hall', 'WW', 'TECH_CANDLE_MAKING', 1008,
     '<CommerceChanges><iCommerce>2</iCommerce><iCommerce>0</iCommerce><iCommerce>5</iCommerce></CommerceChanges>'
     '<iHappiness>3</iHappiness><YieldChanges><iYield>0</iYield><iYield>6</iYield></YieldChanges>'),
    ('ZZ_THINKERS_SEAT', 'Zeta Thinkers Seat', 'NW', 'TECH_PHILOSOPHY', 504,
     '<CommerceChanges><iCommerce>0</iCommerce><iCommerce>7</iCommerce><iCommerce>3</iCommerce></CommerceChanges>'
     '<iHappiness>1</iHappiness>'),
]
# faults: (id, Type tail, name, kind, tech, iCost, extra XML, how to break the entry)
FAULT_ITEMS = [
    ('F2', 'ZZ_OFFPLAN', 'Zeta Off Plan', 'REG', 'TECH_AGRICULTURE', None, '', {}),
    ('F3', 'ZZ_LATE_TT', 'Zeta Late Tech Types', 'REG', 'TECH_LANGUAGE', 10, '<TechTypes><PrereqTech>TECH_BREAD_MAKING</PrereqTech></TechTypes>', {}),
    ('F4', 'ZZ_GLOBAL_TT', 'Zeta Global Tech', 'REG', 'TECH_CANDLE_MAKING', 168, '<TechTypes><PrereqTech>TECH_CONFUCIANISM</PrereqTech></TechTypes>', {}),
    ('F5', 'ZZ_FAITH', 'Zeta Faith Gate', 'REG', 'TECH_CANDLE_MAKING', 168, '<PrereqReligion>RELIGION_BUDDHISM</PrereqReligion>', {}),
    ('F6', 'ZZ_CULTURE_ZETA', 'Zeta Culture Unit', 'REG', 'TECH_CANDLE_MAKING', 168, '', {}),
    ('F7', 'ZZ_OIL_GATE', 'Zeta Oil Gate', 'REG', 'TECH_CANDLE_MAKING', 168, '<Bonus>BONUS_OIL</Bonus>', {}),
    ('F8', 'ZZ_NO_MAP', 'Zeta No Map', 'REG', 'TECH_CANDLE_MAKING', 168, '', {'nomap': 1}),
    ('F9', 'ZZ_SHORT_LIFE', 'Zeta Short Life', 'REG', 'TECH_LANGUAGE', 10, '<ObsoleteTech>TECH_SCRAPING</ObsoleteTech>', {}),
    ('F11', 'ZZ_EVERY', 'Zeta Every', 'REG', 'TECH_CANDLE_MAKING', 168,
     '<GlobalBuildingExtraCommerces><BuildingCommerce><BuildingType>BUILDING_BAKERY</BuildingType><CommerceChanges>'
     '<iCommerce>1</iCommerce></CommerceChanges></BuildingCommerce></GlobalBuildingExtraCommerces>', {}),
    ('F12', 'ZZ_PRICE', 'Zeta: Price', 'REG', 'TECH_CANDLE_MAKING', 170, '', {}),
    ('F13', 'ZZ_ARTTAG', 'Zeta Art Tag', 'REG', 'TECH_CANDLE_MAKING', 168, '', {'art': 'ART_DEF_BUILDING_HZ_ZZ_OTHER'}),
    # value faults (value_r17): V1 OVERPOWERED + ABOVE-P75, V2 ABOVE-1.6, V3 NEAR-DUPLICATE (of ZZ_THINKERS_SEAT),
    # V4 DOMINATED (a plain +1 hammer at column 28), V5 NET-NEGATIVE; ZZ_PRICE has no effect (FOR-SHOW, BELOW-MEDIAN),
    # ZZ_SHORT_LIFE is SHORT-LIVED
    ('V1', 'ZZ_HUGE', 'Zeta Huge', 'REG', 'TECH_CANDLE_MAKING', 168,
     '<YieldChanges><iYield>0</iYield><iYield>40</iYield></YieldChanges>', {}),
    ('V2', 'ZZ_BIG_WONDER', 'Zeta Big Wonder', 'WW', 'TECH_CANDLE_MAKING', 1008,
     '<YieldChanges><iYield>0</iYield><iYield>60</iYield></YieldChanges>', {}),
    ('V3', 'ZZ_TWIN_SEAT', 'Zeta Twin Seat', 'NW', 'TECH_PHILOSOPHY', 504,
     '<CommerceChanges><iCommerce>0</iCommerce><iCommerce>7</iCommerce><iCommerce>3</iCommerce></CommerceChanges>'
     '<iHappiness>1</iHappiness>', {}),
    ('V4', 'ZZ_PLAIN', 'Zeta Plain', 'REG', 'TECH_CANDLE_MAKING', 168,
     '<YieldChanges><iYield>0</iYield><iYield>1</iYield></YieldChanges>', {}),
    ('V5', 'ZZ_SMOKE', 'Zeta Smoke', 'REG', 'TECH_CANDLE_MAKING', 168, '<iHappiness>-2</iHappiness>', {}),
    ('F15', 'ZZ_DISABLED_TT', 'Zeta Disabled Tech', 'REG', 'TECH_CANDLE_MAKING', 168, '<TechTypes><PrereqTech>TECH_INTERSTELLAR_TRAVEL</PrereqTech></TechTypes>', {}),
]
# F1 KIND (zDepend merge file + a .py file + a UnitInfo), F10 ASCII, F14 PREFIX (BUILDING_ZZ_NOPREFIX), F16 NEED (cap)


def entry(t, kind, tech, cost, extra, opts):
    head = '\t\t<BuildingInfo>\n\t\t\t<Type>%s</Type>\n' % t
    if opts.get('nomap') is None:
        head += '\t\t\t<MapCategoryTypes>\n\t\t\t\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>\n\t\t\t</MapCategoryTypes>\n'
    if kind == 'WW':
        head += '\t\t\t<iMaxGlobalInstances>1</iMaxGlobalInstances>\n'
    if kind == 'NW':
        head += '\t\t\t<iMaxPlayerInstances>1</iMaxPlayerInstances>\n'
    body = ('\t\t\t<Description>TXT_KEY_%s</Description>\n\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>\n'
            '\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>\n\t\t\t<Advisor>ADVISOR_ECONOMY</Advisor>\n'
            '\t\t\t<ArtDefineTag>%s</ArtDefineTag>\n' % (t, t, t, opts.get('art') or 'ART_DEF_' + t))
    if kind == 'WW':
        body += '\t\t\t<MovieDefineTag>ART_DEF_MOVIE_%s</MovieDefineTag>\n' % t[len('BUILDING_'):]
    body += '\t\t\t<PrereqTech>%s</PrereqTech>\n' % tech
    body += '\t\t\t<iCost>%d</iCost>\n\t\t\t<iHurryCostModifier>100</iHurryCostModifier>\n' % (cost if cost else 168)
    if extra:
        body += '\t\t\t%s\n' % extra
    if kind == 'WW':
        body += '\t\t\t<bNukeImmune>1</bNukeImmune>\n\t\t\t<iConquestProb>100</iConquestProb>\n'
    elif kind == 'NW':
        body += '\t\t\t<bNeverCapture>1</bNeverCapture>\n\t\t\t<iConquestProb>0</iConquestProb>\n'
    else:
        body += '\t\t\t<iConquestProb>66</iConquestProb>\n'
    return head + body + '\t\t</BuildingInfo>\n'


def write(folder, items, extra_texts=None):
    shutil.rmtree(folder, ignore_errors=True)
    mod = os.path.join(folder, 'Modules', 'Horizons')
    txt = os.path.join(folder, 'XML', 'GameText', 'Modules', 'Horizons')
    os.makedirs(mod)
    os.makedirs(txt)
    os.makedirs(os.path.join(folder, '_work'))
    ents, arts, texts = [], [], []
    for t, name, kind, tech, cost, extra, opts in items:
        ents.append(entry(t, kind, tech, cost, extra, opts))
        arts.append('\t\t<BuildingArtInfo>\n\t\t\t<Type>ART_DEF_%s</Type>\n\t\t\t<LSystem/>\n\t\t\t<bAnimated>0</bAnimated>\n'
                    '\t\t\t<fScale>0</fScale>\n\t\t\t<fInterfaceScale>0</fInterfaceScale>\n\t\t\t<NIF/>\n\t\t\t<KFM/>\n'
                    '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_%s.dds</Button>\n\t\t</BuildingArtInfo>\n'
                    % (t, t[len('BUILDING_HZ_'):].lower() if t.startswith('BUILDING_HZ_') else t.lower()))
        for key, val in (('', name), ('_PEDIA', PEDIA), ('_STRATEGY', 'A probe entry that adds a little to the city.')):
            texts.append('\t<TEXT>\n\t\t<Tag>TXT_KEY_%s%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (t, key, val))
    io.open(os.path.join(mod, 'Horizons_ZZ_CIV4BuildingInfos.xml'), 'w', encoding='utf-8', newline='\n').write(
        "<?xml version='1.0' encoding='UTF-8'?>\n<!-- Horizons module, batch ZZ: round 17 tools probe (deleted after the "
        "proof) -->\n<Civ4BuildingInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml\">\n\t<BuildingInfos>\n"
        + ''.join(ents) + '\t</BuildingInfos>\n</Civ4BuildingInfos>\n')
    io.open(os.path.join(mod, 'Horizons_ZZ_CIV4ArtDefines_Building.xml'), 'w', encoding='utf-8', newline='\n').write(
        '<?xml version="1.0"?>\n<!-- Horizons module, batch ZZ: buttons of the probe -->\n<Civ4ArtDefines '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\'
        'Caveman2Cosmos.xsd">\n\t<BuildingArtInfos>\n' + ''.join(arts) + '\t</BuildingArtInfos>\n</Civ4ArtDefines>\n')
    io.open(os.path.join(txt, 'Horizons_ZZ_CIV4GameText.xml'), 'w', encoding='utf-8', newline='\n').write(
        "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4GameText xmlns=\"http://www.firaxis.com\" "
        "xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\" xsi:schemaLocation=\"http://www.firaxis.com "
        "../../../Schema/Civ4Gametext.xsd\">\n" + ''.join(texts) + (extra_texts or '') + '</Civ4GameText>\n')
    return mod


def main():
    clean = [('BUILDING_HZ_' + a, b, c, d, e, f, {}) for a, b, c, d, e, f in CLEAN_ITEMS]
    write(CLEAN, clean)
    faults = list(clean)
    for fid, a, b, c, d, e, f, o in FAULT_ITEMS:
        faults.append(('BUILDING_HZ_' + a, b, c, d, e, f, o))
    faults.append(('BUILDING_ZZ_NOPREFIX', 'Zeta No Prefix', 'REG', 'TECH_CANDLE_MAKING', 168, '', {}))       # F14
    mod = write(FAULT, faults)
    # F1 KIND: a zDepend_ merge entry of a live building, a UnitInfo, a Python file outside _work
    io.open(os.path.join(mod, 'zDepend_Horizons_ZZ_CIV4BuildingInfos.xml'), 'w', encoding='utf-8', newline='\n').write(
        "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4BuildingInfos xmlns=\"x-schema:../../XML/Schema/"
        "C2C_CIV4BuildingsSchema.xml\">\n\t<BuildingInfos>\n\t\t<BuildingInfo>\n\t\t\t<Type>BUILDING_BAKERY</Type>\n"
        "\t\t\t<iCost>130</iCost>\n\t\t</BuildingInfo>\n\t</BuildingInfos>\n</Civ4BuildingInfos>\n")
    io.open(os.path.join(mod, 'Horizons_ZZ_CIV4UnitInfos.xml'), 'w', encoding='utf-8', newline='\n').write(
        "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4UnitInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml\">"
        "\n\t<UnitInfos>\n\t\t<UnitInfo>\n\t\t\t<Type>UNIT_HZ_ZZ_PROBE</Type>\n\t\t</UnitInfo>\n\t</UnitInfos>\n"
        "</Civ4UnitInfos>\n")
    io.open(os.path.join(FAULT, 'gen_zz.py'), 'w', encoding='utf-8').write('# a generator outside _work (F1)\n')
    # F10 ASCII: an accented letter in a name
    p = os.path.join(FAULT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_ZZ_CIV4GameText.xml')
    s = io.open(p, encoding='utf-8').read().replace('Zeta Thinkers Seat', 'Zeta Thinkers Séat')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    # proof plan: ZZ owns three rows (need 1 each: cap 3) - the faulted copy holds 16 buildings (F16 NEED)
    src = os.path.join(R17, 'research', 'thin_techs_r17.tsv')
    lines = io.open(src, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    out = [lines[0]]
    for l in lines[1:]:
        p_ = l.split('\t')
        r = dict(zip(head, p_))
        if r['tech'] in ('TECH_LANGUAGE', 'TECH_CANDLE_MAKING', 'TECH_PHILOSOPHY'):
            r['batch'], r['need'] = 'ZZ', '1'
        out.append('\t'.join(r.get(h, '') for h in head))
    io.open(PLAN, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
    print('clean probe %s (%d buildings); faulted copy %s (%d buildings); proof plan %s'
          % (CLEAN, len(clean), FAULT, len(faults), PLAN))


if __name__ == '__main__':
    main()
