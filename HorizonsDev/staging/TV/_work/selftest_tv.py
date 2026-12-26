# -*- coding: ascii -*-
"""Does verify_tv.py really catch what it claims to catch?

    python selftest_tv.py

Copies the staged TV files to a temporary folder, breaks ONE thing at a time, runs the checker on the broken copy and
looks for the expected ERROR / WARN line. Nothing under staging is changed. Ends with  SELFTEST: n of m caught.
"""
import contextlib, io, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_tv as V

ORIG = dict(opt=V.F_OPT, civ=V.F_CIV, txt=V.F_TXT, art=V.F_ART)


def sub(text, a, b, count=1):
    assert a in text, 'selftest target not found: %r' % a[:80]
    return text.replace(a, b, count)


def entry(text, type_):
    """(start, end) of the CivicInfo block of a Type"""
    i = text.index('<Type>%s</Type>' % type_)
    s = text.rindex('\t\t<CivicInfo>', 0, i)
    e = text.index('</CivicInfo>', i) + len('</CivicInfo>\n')
    return s, e


def move_default_down(t):
    s, e = entry(t, 'CIVIC_HZ_BLOOD_FEUD')
    block = t[s:e]
    t = t[:s] + t[e:]
    s2, e2 = entry(t, 'CIVIC_HZ_TRIAL_BY_ORDEAL')
    return t[:e2] + block + t[e2:]


def second_techless(t):
    s, e = entry(t, 'CIVIC_HZ_JURY_TRIAL')
    return t[:s] + sub(t[s:e], '<TechPrereq>TECH_HZ_COMMON_LAW</TechPrereq>', '<TechPrereq>NONE</TechPrereq>') + t[e:]


def in_entry(type_, a, b):
    def f(t):
        s, e = entry(t, type_)
        return t[:s] + sub(t[s:e], a, b) + t[e:]
    return f


def set_text(key, new):
    """replace the English text of one key (does not depend on the wording of the texts)"""
    def f(t):
        a = '<Tag>%s</Tag>' % key
        i = t.index(a)
        j = t.index('<English>', i) + len('<English>')
        k = t.index('</English>', j)
        return t[:j] + (new(t[j:k]) if callable(new) else new) + t[k:]
    return f


CASES = [
    # name, file, mutation, level, text that must appear in one line of that level
    ('unknown building in a production list', 'civ',
     lambda t: sub(t, '<BuildingType>BUILDING_COURTHOUSE</BuildingType>\n\t\t\t\t\t<iProductionModifier>',
                   '<BuildingType>BUILDING_COURTHOUS</BuildingType>\n\t\t\t\t\t<iProductionModifier>'),
     'ERROR', 'BUILDING_COURTHOUS is not a live building'),
    ('unknown building in a happiness list', 'civ', lambda t: sub(t, 'BUILDING_TOWN_HALL', 'BUILDING_TOWNHALL'), 'ERROR', 'is not a live building'),
    ('unknown unit', 'civ', lambda t: sub(t, 'UNIT_COLONIST', 'UNIT_COLONISTS'), 'ERROR', 'is not a live unit'),
    ('unknown unit combat', 'civ', lambda t: sub(t, 'UNITCOMBAT_WOODEN_SHIPS', 'UNITCOMBAT_WOODEN_SHIP'), 'ERROR', 'is not a live unitcombat'),
    ('unknown specialist', 'civ', lambda t: sub(t, 'SPECIALIST_INVESTIGATOR', 'SPECIALIST_DETECTIVE'), 'ERROR', 'is not a live specialist'),
    ('unknown flavour', 'civ', lambda t: sub(t, 'FLAVOR_GOLD', 'FLAVOR_MONEY'), 'ERROR', 'is not a live flavor'),
    ('unknown property', 'civ', lambda t: sub(t, 'PROPERTY_CRIME', 'PROPERTY_CRIMES'), 'ERROR', 'is not a live property'),
    ('unknown upkeep', 'civ', lambda t: sub(t, 'UPKEEP_LOW', 'UPKEEP_TINY'), 'ERROR', 'is not a live upkeep type'),
    ('a tag from the Do-NOT-use list', 'civ',
     lambda t: sub(t, '<iAnarchyLength>1</iAnarchyLength>', '<iAnarchyLength>1</iAnarchyLength>\n\t\t\t<bMilitaryFoodProduction>1</bMilitaryFoodProduction>'),
     'ERROR', 'Do NOT use'),
    ('the specialist commerce percent tag', 'civ',
     lambda t: sub(t, '<iAnarchyLength>1</iAnarchyLength>', '<iAnarchyLength>1</iAnarchyLength>\n\t\t\t<SpecialistCommercePercentChanges>'
                   '<SpecialistCommercePercentChange><SpecialistType>SPECIALIST_PRIEST</SpecialistType><SpecialistCommercePercents>'
                   '<iCommercePercent>50</iCommercePercent><iCommercePercent>0</iCommercePercent><iCommercePercent>0</iCommercePercent>'
                   '<iCommercePercent>0</iCommercePercent></SpecialistCommercePercents></SpecialistCommercePercentChange>'
                   '</SpecialistCommercePercentChanges>'),
     'ERROR', '<SpecialistCommercePercentChanges> must not be used'),
    ('a tag that is not on the whitelist', 'civ',
     lambda t: sub(t, '<iAnarchyLength>1</iAnarchyLength>', '<iAnarchyLength>1</iAnarchyLength>\n\t\t\t<iMilitaryUnitUpkeepMod>10</iMilitaryUnitUpkeepMod>'),
     'ERROR', 'is not on the whitelist'),
    ('a misspelt tag', 'civ', lambda t: sub(t, '<iCivicHappiness>-1</iCivicHappiness>', '<iCivicHapiness>-1</iCivicHapiness>'), 'ERROR',
     'not used by any live civic'),
    ('a wrong inner element', 'civ', lambda t: sub(t, '<iHappinessChange>1</iHappinessChange>', '<iHappyChange>1</iHappyChange>'), 'ERROR',
     'not the live shape'),
    ('tech-less civic in an old option', 'civ', lambda t: sub(t, '<TechPrereq>TECH_HZ_CITIZENSHIP</TechPrereq>', '<TechPrereq>NONE</TechPrereq>'),
     'ERROR', 'tech-less civic'),
    ('unknown technology', 'civ', lambda t: sub(t, 'TECH_CALENDAR', 'TECH_CALENDER'), 'ERROR', 'neither a live technology'),
    ('disabled technology', 'civ', lambda t: sub(t, 'TECH_CALENDAR', 'TECH_TIME_TRAVEL'), 'ERROR', 'DISABLED'),
    ('unknown TECH_HZ', 'civ', lambda t: sub(t, 'TECH_HZ_GEOGRAPHY', 'TECH_HZ_GEOGRAFY'), 'ERROR', 'neither a live technology'),
    ('unknown civic option', 'civ', lambda t: sub(t, 'CIVICOPTION_RULE', 'CIVICOPTION_RULES'), 'ERROR', 'is not a live option'),
    ('missing CivicOptionType', 'civ', lambda t: sub(t, '\t\t\t<CivicOptionType>CIVICOPTION_POWER</CivicOptionType>\n', ''), 'ERROR',
     'missing <CivicOptionType>'),
    ('entry for a live civic', 'civ', lambda t: sub(t, '<Type>CIVIC_HZ_OLIGARCHY</Type>', '<Type>CIVIC_REPUBLIC</Type>'), 'ERROR', 'is LIVE'),
    ('the default carries an upkeep', 'civ',
     in_entry('CIVIC_HZ_BLOOD_FEUD', '<TechPrereq>NONE</TechPrereq>', '<TechPrereq>NONE</TechPrereq>\n\t\t\t<Upkeep>UPKEEP_LOW</Upkeep>'),
     'ERROR', 'must carry no upkeep'),
    ('the default carries an effect', 'civ',
     in_entry('CIVIC_HZ_BLOOD_FEUD', '<TechPrereq>NONE</TechPrereq>', '<TechPrereq>NONE</TechPrereq>\n\t\t\t<iCivicHappiness>1</iCivicHappiness>'),
     'ERROR', 'must carry no upkeep'),
    ('the default is not first', 'civ', move_default_down, 'ERROR', 'must be the FIRST'),
    ('two tech-less civics in the new option', 'civ', second_techless, 'ERROR', 'exactly one tech-less civic'),
    ('no tech-less civic in the new option', 'civ',
     in_entry('CIVIC_HZ_BLOOD_FEUD', '<TechPrereq>NONE</TechPrereq>', '<TechPrereq>TECH_CONDUCT</TechPrereq>'), 'ERROR',
     'exactly one tech-less civic'),
    ('property line not in the constant form', 'civ', lambda t: sub(t, 'PROPERTYSOURCE_CONSTANT', 'PROPERTYSOURCE_DECAY'), 'ERROR',
     'only the live constant form'),
    ('property line without RelationType', 'civ', lambda t: sub(t, '\t\t\t\t\t<RelationType>RELATION_ASSOCIATED</RelationType>\n', ''), 'ERROR',
     'property line must hold'),
    ('a tag twice', 'civ', lambda t: sub(t, '<iAnarchyLength>1</iAnarchyLength>', '<iAnarchyLength>1</iAnarchyLength>\n\t\t\t<iAnarchyLength>1</iAnarchyLength>'),
     'ERROR', 'appears twice'),
    ('a yield list with two values', 'civ', lambda t: sub(t, '\t\t\t\t<iYield>3</iYield>\n\t\t\t\t<iYield>4</iYield>\n', '\t\t\t\t<iYield>3</iYield>\n'),
     'ERROR', 'must hold exactly 3'),
    ('inflation', 'civ', lambda t: sub(t, '<iAnarchyLength>1</iAnarchyLength>', '<iAnarchyLength>1</iAnarchyLength>\n\t\t\t<iInflation>5</iInflation>'),
     'ERROR', 'iInflation must stay 0'),
    ('a value outside the whitelist range', 'civ', lambda t: sub(t, '<iCivicHappiness>2</iCivicHappiness>', '<iCivicHappiness>9</iCivicHappiness>'),
     'WARN', 'outside the whitelist range'),
    ('a crime line outside the range', 'civ', lambda t: sub(t, '<iAmountPerTurn>-3</iAmountPerTurn>', '<iAmountPerTurn>-30</iAmountPerTurn>'),
     'WARN', 'outside the whitelist range'),
    ('a civic that is free to adopt', 'civ', in_entry('CIVIC_HZ_SATRAPIES', '<iAnarchyLength>1</iAnarchyLength>', '<iAnarchyLength>0</iAnarchyLength>'),
     'ERROR', 'only the effect-free default'),
    ('a civic without anarchy tag', 'civ', in_entry('CIVIC_HZ_SATRAPIES', '\t\t\t<iAnarchyLength>1</iAnarchyLength>\n', ''),
     'ERROR', 'only the effect-free default'),
    ('anarchy length against the live value', 'civ', in_entry('CIVIC_HZ_SATRAPIES', '<iAnarchyLength>1</iAnarchyLength>',
                                                           '<iAnarchyLength>2</iAnarchyLength>'), 'ERROR', 'the live civics of CIVICOPTION_RULE have 1'),
    ('a bench weight changed', 'civ', in_entry('CIVIC_HZ_LIQUID_DEMOCRACY', '<iAIWeight>10</iAIWeight>', '<iAIWeight>42</iAIWeight>'),
     'ERROR', 'the bench weight of this civic'),
    ('a bench weight dropped', 'civ', in_entry('CIVIC_HZ_MASS_MOBILIZATION', '\t\t\t<iAIWeight>-8</iAIWeight>\n', ''),
     'ERROR', 'the bench weight of this civic'),
    ('an AI weight outside its range', 'civ', in_entry('CIVIC_HZ_PENAL_COLONIES', '<iAIWeight>6</iAIWeight>', '<iAIWeight>16</iAIWeight>'),
     'WARN', 'is outside 2..10 and the civic is not in BENCH_WEIGHTS'),
    ('a property civic without AI weight', 'civ', in_entry('CIVIC_HZ_PENAL_COLONIES', '\t\t\t<iAIWeight>6</iAIWeight>\n', ''), 'ERROR',
     'needs <iAIWeight>'),
    ('wrong button path', 'civ', lambda t: sub(t, 'hz_civic_satrapies.dds', 'hz_satrapies.dds'), 'ERROR', '<Button> must be'),
    ('wrong text key in Description', 'civ', lambda t: sub(t, '<Description>TXT_KEY_CIVIC_HZ_SATRAPIES</Description>',
                                                         '<Description>TXT_KEY_CIVIC_SATRAPIES</Description>'), 'ERROR', '<Description> must be'),
    ('a civic too many', 'civ', lambda t: sub(t, '\t</CivicInfos>', '\t\t<CivicInfo>\n\t\t\t<CivicOptionType>CIVICOPTION_RULE</CivicOptionType>\n'
                                              '\t\t\t<Type>CIVIC_HZ_EXTRA</Type>\n\t\t</CivicInfo>\n\t</CivicInfos>'), 'ERROR', 'not one of the TV rows'),
    ('a civic of the plan missing', 'civ', lambda t: t[:entry(t, 'CIVIC_HZ_SATRAPIES')[0]] + t[entry(t, 'CIVIC_HZ_SATRAPIES')[1]:], 'ERROR',
     'in the plan (batch TV) but not in the civic file'),
    ('technology differs from the plan', 'civ', lambda t: sub(t, '<TechPrereq>TECH_FLINTLOCK</TechPrereq>', '<TechPrereq>TECH_MATCHLOCK</TechPrereq>'),
     'WARN', 'differs from the plan'),
    ('pedia text missing', 'txt',
     lambda t: sub(t, '<Tag>TXT_KEY_CIVIC_HZ_SATRAPIES_PEDIA</Tag>', '<Tag>TXT_KEY_CIVIC_HZ_SATRAPIES_PEDIA_X</Tag>'), 'ERROR',
     'text key TXT_KEY_CIVIC_HZ_SATRAPIES_PEDIA is missing'),
    ('non-ASCII text', 'txt', set_text('TXT_KEY_CIVIC_HZ_MONASTIC_ORDERS_PEDIA', lambda v: v + ' C' + chr(238) + 'teaux.'), 'ERROR', 'non-ASCII'),
    ('percent sign in a text', 'txt', set_text('TXT_KEY_CIVIC_HZ_STANDING_ARMY_PEDIA', lambda v: v + ' About 70% of it.'), 'ERROR', "forbidden character '%'"),
    ('a second language element', 'txt', lambda t: sub(t, '<English>Oligarchy</English>', '<English>Oligarchy</English>\n\t\t<French>Oligarchie</French>'),
     'ERROR', 'exactly <Tag> then <English>'),
    ('a text key that is live', 'txt', lambda t: sub(t, '<Tag>TXT_KEY_CIVIC_HZ_WE_LOVE_DOGE</Tag>', '<Tag>TXT_KEY_CIVIC_MONARCHY</Tag>'), 'ERROR',
     'already exists in the game'),
    ('display name against the plan', 'txt', lambda t: sub(t, '<English>Satrapies</English>', '<English>Satrapy</English>'), 'ERROR', 'plan says display name'),
    ('display name used in the game', 'txt', lambda t: sub(t, '<English>Satrapies</English>', '<English>Monarchy</English>'), 'ERROR',
     'already used in the game'),
    ('a short pedia', 'txt', set_text('TXT_KEY_CIVIC_HZ_RULE_OF_LAW_PEDIA', lambda v: ' '.join(v.split()[:60])), 'ERROR', 'pedia has'),
    ('a number in a strategy text', 'txt', set_text('TXT_KEY_CIVIC_HZ_NETWORK_SOCIETY_STRATEGY', lambda v: v + ' That is 2 routes.'), 'ERROR',
     'quotes a number'),
    ('a strategy of three sentences', 'txt', set_text('TXT_KEY_CIVIC_HZ_SATRAPIES_STRATEGY', lambda v: v + ' It is cheap.'), 'ERROR',
     'strategy has 3 sentences'),
    ('option name text missing', 'txt', lambda t: sub(t, '<Tag>TXT_KEY_CIVICOPTION_HZ_JUSTICE</Tag>', '<Tag>TXT_KEY_CIVICOPTION_HZ_JUSTIZ</Tag>'), 'ERROR',
     'text key TXT_KEY_CIVICOPTION_HZ_JUSTICE is missing'),
    ('column title text missing', 'txt', lambda t: sub(t, '<Tag>TXT_KEY_CIVICOPTION_ABBR_HZ_JUSTICE</Tag>', '<Tag>TXT_KEY_CIVICOPTION_HZ_JUSTICE_ABBR</Tag>'),
     'ERROR', 'text key TXT_KEY_CIVICOPTION_ABBR_HZ_JUSTICE is missing'),
    ('a live option in the option file', 'opt', lambda t: sub(t, 'CIVICOPTION_HZ_JUSTICE</Type>', 'CIVICOPTION_RULE</Type>'), 'ERROR', 'is live'),
    ('an extra tag in the option file', 'opt', lambda t: sub(t, '</Description>', '</Description>\n\t\t\t<bPolicy>1</bPolicy>'), 'ERROR',
     'holds exactly <Type> and <Description>'),
    ('an art row missing', 'art', lambda t: '\n'.join(l for l in t.split('\n') if not l.startswith('hz_civic_satrapies\t')), 'ERROR',
     'expected exactly one row with id hz_civic_satrapies'),
    ('an art row of the wrong kind', 'art', lambda t: sub(t, 'hz_civic_satrapies\ticon', 'hz_civic_satrapies\tsplash'), 'ERROR', 'kind must be icon'),
]


def run(files):
    V.F_OPT, V.F_CIV, V.F_TXT, V.F_ART = files['opt'], files['civ'], files['txt'], files['art']
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            V.main([])
        except Exception as e:                       # a crash of the checker is a failure of the checker
            print('CRASH %r' % (e,))
    return buf.getvalue()


def main():
    tmp = tempfile.mkdtemp(prefix='tv_selftest_')
    caught = 0
    # the live game XML does not change between the cases: index it once and let every run of the checker share it
    shared = V.L.Live()
    V.L.Live = lambda: shared
    try:
        base = run(ORIG)
        tail = base.strip().split('\n')[-1]
        print('unbroken files: %s' % tail, flush=True)
        if 'ERRORS: 0' not in tail:
            print('the staged files are not clean; fix them first')
            return 1
        for name, which, mut, level, expect in CASES:
            files = dict(ORIG)
            src = io.open(ORIG[which], encoding='utf-8', newline='').read()
            p = os.path.join(tmp, os.path.basename(ORIG[which]))
            io.open(p, 'w', encoding='utf-8', newline='').write(mut(src))
            files[which] = p
            out = run(files)
            hit = [l for l in out.split('\n') if l.startswith(level) and expect in l]
            ok = bool(hit) and 'CRASH' not in out
            caught += ok
            print('%-7s %-45s %s' % ('caught' if ok else 'MISSED', name, (hit[0][:110] if hit else ('(no %s line with %r)' % (level, expect)))),
                  flush=True)
            if 'CRASH' in out:
                print('        ' + [l for l in out.split('\n') if 'CRASH' in l][0])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        V.F_OPT, V.F_CIV, V.F_TXT, V.F_ART = ORIG['opt'], ORIG['civ'], ORIG['txt'], ORIG['art']
    print('SELFTEST: %d of %d caught' % (caught, len(CASES)))
    return 0 if caught == len(CASES) else 1


if __name__ == '__main__':
    sys.exit(main())
