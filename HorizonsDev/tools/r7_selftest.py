# -*- coding: utf-8 -*-
"""Self-test of the round-7 checks of hz_validate.py.

    python tools\\r7_selftest.py [work folder] [--only name,name] [--jobs N] [--keep] [--list]

Builds, in a scratch folder (default: %TEMP%\\hz_r7_selftest), a small but complete and VALID thread batch (TK, "the
Hour": its five technologies, buildings, a World Wonder, a National Wonder, a unit, texts, tables), a valid civics
batch (TV: every civic of the plan), a valid story batch (ZA) and a valid map-resource batch (TR), validates them
(0 errors and 0 warnings expected, with the path written three ways), then breaks one thing at a time and checks
that the validator answers with the expected message.  Nothing outside the work folder is written; the staged batches
and the game are not touched (the validator is pointed at the scratch staging folder with HZ_STAGING, and at scratch
copies of the plan files with HZ_R7_DIR where a case changes the plan).

--jobs N runs N cases side by side (every case has its own scratch staging folder); a run of the validator that
dies of MemoryError is repeated (that is the machine, not the batch).

Prints one line per case:  ok | MISSED, the level and the message it looked for.  Exit code 1 if any case is missed.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r7  # noqa: E402

HZ = os.path.dirname(HERE)
VALIDATE = os.path.join(HERE, 'hz_validate.py')
REFS = json.load(io.open(os.path.join(HERE, 'hz_refs.json'), encoding='utf-8'))
COST = dict((int(k), v) for k, v in REFS['cost_base'].items())
THREAD = 'TK'
PEDIA = ('The device described here is told in plain words for a test. ' * 14).strip()      # 154 words
CIVPEDIA = ('This institution is described in plain words for a test. ' * 10).strip()       # 100 words


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def rd(path):
    return io.open(path, encoding='ascii').read()


def sub(path, old, new, count=1):
    s = rd(path)
    if old not in s:
        raise SystemExit('selftest: %r not found in %s' % (old, path))
    w(path, s.replace(old, new, count))


def rsub(path, pattern, repl, count=1, flags=re.S):
    s = rd(path)
    s2, n = re.subn(pattern, repl, s, count=count, flags=flags)
    if not n:
        raise SystemExit('selftest: pattern %r not found in %s' % (pattern, path))
    w(path, s2)


def text_xml(pairs):
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in pairs:
        out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v.replace('&', '&amp;').replace('"', '&quot;'), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    return '\n'.join(out)


# ------------------------------------------------------------------------------------------ the valid thread batch
def building(name, tech, cost, cls='REG', extra=''):
    t = 'BUILDING_HZ_' + name
    lines = ['\t\t<BuildingInfo>', '\t\t\t<Type>%s</Type>' % t,
             '\t\t\t<MapCategoryTypes>', '\t\t\t\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>', '\t\t\t</MapCategoryTypes>',
             '\t\t\t<Description>TXT_KEY_%s</Description>' % t, '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t,
             '\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t, '\t\t\t<Advisor>ADVISOR_SCIENCE</Advisor>',
             '\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t]
    if cls == 'WW':
        lines.append('\t\t\t<MovieDefineTag>ART_DEF_MOVIE_HZ_%s</MovieDefineTag>' % name)
    lines.append('\t\t\t<PrereqTech>%s</PrereqTech>' % tech)
    if cls == 'WW':
        lines.append('\t\t\t<iMaxGlobalInstances>1</iMaxGlobalInstances>')
    if cls == 'NW':
        lines += ['\t\t\t<iMaxPlayerInstances>1</iMaxPlayerInstances>', '\t\t\t<bNeverCapture>1</bNeverCapture>']
    lines.append('\t\t\t<iCost>%d</iCost>' % cost)
    if extra:
        lines.append(extra)
    if cls == 'WW':
        lines.append('\t\t\t<iConquestProb>100</iConquestProb>')
    lines += ['\t\t\t<CommerceChanges>', '\t\t\t\t<iCommerce>0</iCommerce>', '\t\t\t\t<iCommerce>2</iCommerce>', '\t\t\t</CommerceChanges>',
              '\t\t\t<Flavors>', '\t\t\t\t<Flavor>', '\t\t\t\t\t<FlavorType>FLAVOR_SCIENCE</FlavorType>', '\t\t\t\t\t<iFlavor>4</iFlavor>',
              '\t\t\t\t</Flavor>', '\t\t\t</Flavors>', '\t\t</BuildingInfo>']
    return '\n'.join(lines)


def make_thread(stg, r7dir=None):
    """Writes staging\\TK; returns the dict of file paths."""
    plan, problems = hz_r7.load_plan()
    techs = [t for t in plan.values() if t['thread'] == THREAD]
    if len(techs) != 5 or any(t['state'] != 'final' for t in techs):
        raise SystemExit('selftest: the plan must hold the five final technologies of thread TK (found %d)' % len(techs))
    root = os.path.join(stg, THREAD)
    P = {'root': root, 'techs': os.path.join(root, 'techs_TK.tsv'), 'art': os.path.join(root, 'art_TK.tsv'),
         'rehome': os.path.join(root, 'rehome_TK.tsv'), 'gp': os.path.join(root, 'gp_names_TK.tsv'),
         'hints': os.path.join(root, 'hints_TK.json'),
         'bld': os.path.join(root, 'Modules', 'Horizons', 'Horizons_TK_CIV4BuildingInfos.xml'),
         'text': os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TK_CIV4GameText.xml')}
    rows = ['\t'.join(('type', 'advisor', 'flavors', 'effects', 'quote_source'))]
    texts, blds, art = [], [], ['\t'.join(('id', 'kind', 'subject', 'brief'))]
    brief = 'A single bold object on a plain ground, in two or three clear colours, so that it reads at forty-eight pixels.'
    for i, t in enumerate(techs):
        nm = t['type'][len('TECH_HZ_'):]
        rows.append('\t'.join((t['type'], 'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GOLD:2', 'iHealth:1' if i == 0 else '',
                               'Test Author, Test Work, 1900')))
        texts += [('TXT_KEY_' + t['type'], t['name']), ('TXT_KEY_%s_PEDIA' % t['type'], PEDIA),
                  ('TXT_KEY_%s_QUOTE' % t['type'], '"A test quotation about %s." - Test Author' % t['name'].lower()),
                  # a link to a technology of the plan (of another thread: staged nowhere, generated by the weave)
                  ('TXT_KEY_%s_STRATEGY' % t['type'], 'Opens the test building of this technology; compare '
                                                      '[LINK=TECH_HZ_SPINNING]Spinning[\\LINK] of another thread.')]
        b = 'SELFTEST_%s_WORKS' % nm
        blds.append(building(b, t['type'], COST[t['cost_col']]))
        texts += [('TXT_KEY_BUILDING_HZ_' + b, 'Selftest %s Works' % t['name']), ('TXT_KEY_BUILDING_HZ_%s_PEDIA' % b, PEDIA),
                  ('TXT_KEY_BUILDING_HZ_%s_STRATEGY' % b, 'A test building.')]
        art.append('\t'.join(('hz_tech_' + nm.lower(), 'icon', t['name'], brief)))
        art.append('\t'.join(('hz_' + b.lower(), 'icon', 'Selftest works', brief)))
    ww, nw = techs[1], techs[2]
    blds.append(building('SELFTEST_GREAT_CLOCK', ww['type'], COST[ww['cost_col']] * 6, 'WW'))
    blds.append(building('SELFTEST_HOROLOGY_GUILD', nw['type'], COST[nw['cost_col']] * 2, 'NW'))
    for b, n in (('SELFTEST_GREAT_CLOCK', 'Selftest Great Clock'), ('SELFTEST_HOROLOGY_GUILD', 'Selftest Horology Guild')):
        texts += [('TXT_KEY_BUILDING_HZ_' + b, n), ('TXT_KEY_BUILDING_HZ_%s_PEDIA' % b, PEDIA), ('TXT_KEY_BUILDING_HZ_%s_STRATEGY' % b, 'A test wonder.')]
        art.append('\t'.join(('hz_' + b.lower(), 'icon', n, brief)))
        art.append('\t'.join(('hz_' + b.lower(), 'splash', n, brief)))
    w(P['techs'], '\n'.join(rows) + '\n')
    w(P['bld'], "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4BuildingInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml\">\n"
                '\t<BuildingInfos>\n' + '\n'.join(blds) + '\n\t</BuildingInfos>\n</Civ4BuildingInfos>\n')
    w(P['text'], text_xml(texts))
    w(P['art'], '\n'.join(art) + '\n')
    w(P['rehome'], '\n'.join(['\t'.join(('type', 'kind', 'old_tech', 'new_tech', 'why')),
                              '\t'.join(('BUILDING_WATERCLOCK', 'building', 'TECH_WATERWHEELS', 'TECH_HZ_WATER_CLOCKS', 'the water clock itself; SAFE-EARLIER')),
                              '\t'.join(('BUILDING_ATOMIC_CLOCK', 'building', 'TECH_MODERN_PHYSICS', 'TECH_HZ_ATOMIC_TIMEKEEPING', 'SAFE-LATER (nothing stranded)')),
                              # a live bonus has two technologies: one row each; the twin row may lean on the first one's verdict
                              '\t'.join(('BONUS_ALUMINUM_WARES', 'bonus-reveal', 'TECH_INDUSTRIALISM', 'TECH_HZ_STANDARD_TIME', 'a bonus row for the test; SAFE-EARLIER')),
                              '\t'.join(('BONUS_ALUMINUM_WARES', 'bonus-trade', 'TECH_INDUSTRIALISM', 'TECH_HZ_STANDARD_TIME', 'as the reveal row'))]) + '\n')
    w(P['gp'], '\n'.join(['\t'.join(('unit', 'name', 'note'))] +
                         ['\t'.join(('UNIT_SCIENTIST' if i % 2 else 'UNIT_GREAT_ENGINEER', 'Selftest Person %s' % n, 'a person for the test'))
                          for i, n in enumerate(('Alpha', 'Beta', 'Gamma', 'Delta', 'Epsilon', 'Zeta', 'Eta', 'Theta'))]) + '\n')
    w(P['hints'], json.dumps(['The first test hint says something true about clocks.', 'The second test hint says something else.'], indent=1) + '\n')
    P['techlist'] = techs
    return P


# ------------------------------------------------------------------------------------------ the valid civics batch
def civic_entry(c, default=False, extra=''):
    name = c['type'][len('CIVIC_HZ_'):]
    lines = ['\t\t<CivicInfo>', '\t\t\t<CivicOptionType>%s</CivicOptionType>' % c['option'], '\t\t\t<Type>%s</Type>' % c['type'],
             '\t\t\t<Description>TXT_KEY_%s</Description>' % c['type'], '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % c['type'],
             '\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % c['type'],
             '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_civic_%s.dds</Button>' % name.lower()]
    if default:
        lines += ['\t\t\t<TechPrereq>NONE</TechPrereq>', '\t\t\t<iAnarchyLength>0</iAnarchyLength>']
    else:
        lines += ['\t\t\t<TechPrereq>%s</TechPrereq>' % c['tech'], '\t\t\t<iAnarchyLength>1</iAnarchyLength>', '\t\t\t<Upkeep>UPKEEP_LOW</Upkeep>',
                  '\t\t\t<iCivicHappiness>1</iCivicHappiness>',
                  '\t\t\t<YieldModifiers>', '\t\t\t\t<iYield>0</iYield>', '\t\t\t\t<iYield>2</iYield>', '\t\t\t\t<iYield>0</iYield>', '\t\t\t</YieldModifiers>']
        if extra:
            lines.append(extra)
    lines.append('\t\t</CivicInfo>')
    return '\n'.join(lines)


def make_civics(stg):
    plan = [c for c in hz_r7.load_civics_plan().values() if c['batch'] == 'TV']
    root = os.path.join(stg, 'TV')
    P = {'root': root, 'civ': os.path.join(root, 'Modules', 'Horizons', 'Horizons_TV_CIV4CivicInfos.xml'),
         'opt': os.path.join(root, 'Modules', 'Horizons', 'Horizons_TV_CIV4CivicOptionInfos.xml'),
         'text': os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TV_CIV4GameText.xml'),
         'art': os.path.join(root, 'art_TV.tsv'), 'plan': plan}
    new_opt = hz_r7.CIVIC_BATCHES['TV']
    entries, texts, art = [], [], ['\t'.join(('id', 'kind', 'subject', 'brief'))]
    seen_new = False
    for c in plan:
        default = c['option'] == new_opt and not seen_new and c['tech'] in ('', 'NONE')
        if c['option'] == new_opt:
            seen_new = True
        entries.append(civic_entry(c, default))
        texts += [('TXT_KEY_' + c['type'], c['name']), ('TXT_KEY_%s_PEDIA' % c['type'], CIVPEDIA),
                  ('TXT_KEY_%s_STRATEGY' % c['type'], 'A test civic with one clear effect.')]
        art.append('\t'.join(('hz_civic_' + c['type'][len('CIVIC_HZ_'):].lower(), 'icon', c['name'],
                              'A single bold emblem on a plain ground, in two or three clear colours, readable at a small size.')))
    oname = new_opt[len('CIVICOPTION_HZ_'):]
    texts += [('TXT_KEY_CIVICOPTION_HZ_' + oname, 'Selftest Justice'), ('TXT_KEY_CIVICOPTION_ABBR_HZ_' + oname, 'Just.')]
    w(P['civ'], "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4CivicInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml\">\n"
                '\t<CivicInfos>\n' + '\n'.join(entries) + '\n\t</CivicInfos>\n</Civ4CivicInfos>\n')
    w(P['opt'], "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4CivicOptionInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml\">\n"
                '\t<CivicOptionInfos>\n\t\t<CivicOptionInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<Description>TXT_KEY_CIVICOPTION_HZ_%s</Description>\n'
                '\t\t</CivicOptionInfo>\n\t</CivicOptionInfos>\n</Civ4CivicOptionInfos>\n' % (new_opt, oname))
    w(P['text'], text_xml(texts))
    w(P['art'], '\n'.join(art) + '\n')
    return P


# ------------------------------------------------------------------------------------------ running
def validate(stg, batch, r7dir=None, extra_roots=(), how='absolute', weave=False):
    """Runs the validator on <stg>\\<batch>.  how: 'absolute' path | 'relative' (from the staging folder, the way
    authors type it: staging\\TK seen from HorizonsDev) | 'dot' (from inside the batch folder)."""
    env = dict(os.environ)
    env['HZ_STAGING'] = stg
    if r7dir:
        env['HZ_R7_DIR'] = r7dir
    root, cwd = os.path.join(stg, batch), HZ
    if how == 'relative':
        root, cwd = os.path.join(os.path.basename(stg), batch), os.path.dirname(stg)
    elif how == 'dot':
        root, cwd = '.', os.path.join(stg, batch)
    for attempt in range(6):
        # weave=True: the weave tool of the (scratch) plan folder is run - a stand-in, see FAKE_WEAVE
        p = subprocess.run([sys.executable, VALIDATE, root] + list(extra_roots) + ([] if weave else ['--no-weave']), cwd=cwd, env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
        if 'MemoryError' not in p.stdout:
            break
        time.sleep(15)      # the machine ran out of commit space (many agents at work): not a fault of the batch
    return p.returncode, p.stdout


def counts(out):
    m = re.search(r'ERRORS: (\d+)\s+WARNINGS: (\d+)', out)
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


CASES = []


def case(name, batch, level, expect):
    def deco(fn):
        CASES.append((name, batch, level, expect, fn))
        return fn
    return deco


# ---- thread batch: techs_<B>.tsv
@case('techs: wrong header', 'TK', 'ERROR', r'header must be exactly: type  advisor  flavors  effects  quote_source')
def _(P): sub(P['techs'], 'quote_source', 'source')


@case('techs: a technology of another thread', 'TK', 'ERROR', r'TECH_HZ_SPINNING\] belongs to thread TL')
def _(P): io.open(P['techs'], 'a', encoding='ascii', newline='\n').write('TECH_HZ_SPINNING\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_GOLD:2\t\tx\n')


@case('techs: not a technology of the plan', 'TK', 'ERROR', r'TECH_HZ_NOSUCH\] is not a technology of the round-7 plan')
def _(P): io.open(P['techs'], 'a', encoding='ascii', newline='\n').write('TECH_HZ_NOSUCH\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_GOLD:2\t\tx\n')


@case('techs: a technology of the thread without a row', 'TK', 'ERROR', r'TECH_HZ_STANDARD_TIME\] technology of thread TK has no row')
def _(P): rsub(P['techs'], r'TECH_HZ_STANDARD_TIME\t[^\n]*\n', '')


@case('techs: listed twice', 'TK', 'ERROR', r'TECH_HZ_STANDARD_TIME\] listed twice')
def _(P): rsub(P['techs'], r'(TECH_HZ_STANDARD_TIME\t[^\n]*\n)', r'\1\1')


@case('techs: advisor not live', 'TK', 'ERROR', r'advisor ADVISOR_TIME is not a live advisor type')
def _(P): sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE', 'TECH_HZ_STANDARD_TIME\tADVISOR_TIME')


@case('techs: no advisor', 'TK', 'ERROR', r'no advisor')
def _(P): sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE', 'TECH_HZ_STANDARD_TIME\t')


@case('techs: flavour not live', 'TK', 'ERROR', r'flavour FLAVOR_FUN is not a live flavour type')
def _(P): sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5', 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_FUN:5')


@case('techs: flavour value above 10', 'TK', 'ERROR', r'flavour FLAVOR_SCIENCE:11 - values run from 1 to 10')
def _(P): sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5', 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:11')


@case('techs: flavour value 0', 'TK', 'ERROR', r'flavour FLAVOR_SCIENCE:0 - values run from 1 to 10')
def _(P): sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5', 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:0')


@case('techs: flavour written without a value', 'TK', 'ERROR', r"flavour 'FLAVOR_SCIENCE' is not written FLAVOR_X:n")
def _(P): sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5', 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE')


@case('techs: flavour given twice', 'TK', 'ERROR', r'flavour FLAVOR_SCIENCE given twice')
def _(P): sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_GOLD:2', 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_SCIENCE:2')


@case('techs: no flavours', 'TK', 'ERROR', r'no flavours')
def _(P): sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_GOLD:2', 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\t')


@case('techs: one flavour only', 'TK', 'WARN', r'1 flavour; the guide asks for two to four')
def _(P): sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_GOLD:2', 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5')


@case('techs: FLAVOR_MILITARY above 3', 'TK', 'WARN', r'FLAVOR_MILITARY 5: above 3')
def _(P): sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_GOLD:2', 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_MILITARY:5')


@case('techs: effect outside the whitelist', 'TK', 'ERROR', r"effect <iFirstFreeTechs> is not in the guide's whitelist")
def _(P): sub(P['techs'], 'iHealth:1', 'iFirstFreeTechs:1')


@case('techs: effect value not allowed', 'TK', 'ERROR', r'effect iHealth:2 - the guide allows only 1')
def _(P): sub(P['techs'], 'iHealth:1', 'iHealth:2')


@case('techs: effect value outside its range', 'TK', 'ERROR', r"effect iTradeMissionModifier:50 is outside the guide's 10 to 25")
def _(P): sub(P['techs'], 'iHealth:1', 'iTradeMissionModifier:50')


@case('techs: effect not written tag:value', 'TK', 'ERROR', r"effect 'iHealth' is not written tag:value")
def _(P): sub(P['techs'], 'iHealth:1', 'iHealth')


@case('techs: two effects on one technology', 'TK', 'ERROR', r'2 effects; a technology may carry ONE small direct effect at most')
def _(P): sub(P['techs'], 'iHealth:1', 'iHealth:1;iHappiness:1')


@case('techs: more than a third of the technologies carry an effect', 'TK', 'ERROR', r'2 of 5 technologies carry a direct effect; at most a third may')
def _(P): sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_GOLD:2\t', 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_GOLD:2\tiHappiness:1')


@case('techs: bGoodyTech on a late technology', 'TK', 'ERROR', r'bGoodyTech is for Prehistoric, Ancient and Classical technologies only')
def _(P):
    sub(P['techs'], 'iHealth:1', '')
    sub(P['techs'], 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_GOLD:2\t', 'TECH_HZ_STANDARD_TIME\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:5;FLAVOR_GOLD:2\tbGoodyTech:1')


@case('techs: DomainExtraMoves with another value', 'TK', 'ERROR', r'DomainExtraMoves may only be DOMAIN_SEA=1')
def _(P): sub(P['techs'], 'iHealth:1', 'DomainExtraMoves:DOMAIN_LAND=1')


@case('techs: DomainExtraMoves outside the ship thread', 'TK', 'WARN', r'DomainExtraMoves is for ship technologies only')
def _(P): sub(P['techs'], 'iHealth:1', 'DomainExtraMoves:DOMAIN_SEA=1')


@case('techs: iPower without a military unit', 'TK', 'WARN', r'iPower only where the technology unlocks a military unit')
def _(P): sub(P['techs'], 'iHealth:1', 'iPower:4')


@case('techs: quote_source empty', 'TK', 'ERROR', r'quote_source is empty')
def _(P): rsub(P['techs'], r'(TECH_HZ_STANDARD_TIME\t[^\n]*)\tTest Author, Test Work, 1900', r'\1\t')


@case('techs: the table is missing', 'TK', 'ERROR', r'techs_TK.tsv is missing: a thread batch needs it')
def _(P): os.remove(P['techs'])


@case('techs: file of another batch in the folder', 'TK', 'ERROR', r'file of batch TL in the folder of batch TK')
def _(P): shutil.copy(P['techs'], os.path.join(P['root'], 'techs_TL.tsv'))


# ---- thread batch: texts of the technologies
@case('tech text: name differs from the plan', 'TK', 'ERROR', r'name text is "Standard Times"; the plan\'s display name is "Standard Time"')
def _(P): sub(P['text'], '<English>Standard Time</English>', '<English>Standard Times</English>')


@case('tech text: a text key is missing', 'TK', 'ERROR', r'text TXT_KEY_TECH_HZ_STANDARD_TIME_STRATEGY is missing from the batch\'s GameText')
def _(P): rsub(P['text'], r'\t<TEXT>\s*<Tag>TXT_KEY_TECH_HZ_STANDARD_TIME_STRATEGY</Tag>.*?</TEXT>\n', '')


@case('tech text: pedia too short', 'TK', 'WARN', r'TECH_HZ_STANDARD_TIME\] _PEDIA has 3 words; the guide asks for 120 to 200')
def _(P): rsub(P['text'], r'(<Tag>TXT_KEY_TECH_HZ_STANDARD_TIME_PEDIA</Tag>\s*<English>).*?(</English>)', r'\1Far too short.\2')


@case('tech text: quote longer than 220 characters', 'TK', 'ERROR', r'_QUOTE has \d+ characters; at most 220')
def _(P): rsub(P['text'], r'(<Tag>TXT_KEY_TECH_HZ_STANDARD_TIME_QUOTE</Tag>\s*<English>)&quot;', r'\1&quot;' + 'long ' * 50)


@case('tech text: quote does not start with a double quote', 'TK', 'ERROR', r'_QUOTE must start with a double quote')
def _(P): rsub(P['text'], r'(<Tag>TXT_KEY_TECH_HZ_STANDARD_TIME_QUOTE</Tag>\s*<English>)&quot;', r'\1')


@case('tech text: quote without " - Author', 'TK', 'ERROR', r'_QUOTE must have the form "Quotation." - Author')
def _(P): rsub(P['text'], r'(<Tag>TXT_KEY_TECH_HZ_STANDARD_TIME_QUOTE</Tag>\s*<English>[^<]*)&quot; - Test Author', r'\1&quot; Test Author')


@case('tech text: quote with square brackets', 'TK', 'ERROR', r'_QUOTE holds square brackets')
def _(P): rsub(P['text'], r'(<Tag>TXT_KEY_TECH_HZ_STANDARD_TIME_QUOTE</Tag>\s*<English>[^<]*) - Test Author', r'\1 - Test Author [1900]')


@case('tech text: defined in another batch\'s text file', 'TK', 'ERROR', r'is defined in Horizons_TL_CIV4GameText.xml, not in this batch\'s')
def _(P):
    s = rd(P['text'])
    m = re.search(r'\t<TEXT>\s*<Tag>TXT_KEY_TECH_HZ_STANDARD_TIME_STRATEGY</Tag>.*?</TEXT>\n', s, re.S)
    w(P['text'], s.replace(m.group(0), ''))
    w(os.path.join(os.path.dirname(P['text']), 'Horizons_TL_CIV4GameText.xml'), text_xml([('TXT_KEY_TECH_HZ_STANDARD_TIME_STRATEGY', 'Opens things.')]))


# ---- thread batch: buildings, technologies as identifiers, frozen cost columns
@case('cost: iCost taken at the NEW grid column instead of the cost column', 'TK', 'ERROR',
      r'iCost \d+ breaks the mod cost table: TECH_HZ_PENDULUM_CLOCK has cost column 55')
def _(P):
    t = [x for x in P['techlist'] if x['type'] == 'TECH_HZ_PENDULUM_CLOCK'][0]
    sub(P['bld'], '<iCost>%d</iCost>' % COST[t['cost_col']], '<iCost>%d</iCost>' % COST[t['x_new']])


@case('tech id: an unknown TECH_HZ_ as PrereqTech', 'TK', 'ERROR', r'unknown tech TECH_HZ_NOSUCH in <PrereqTech>')
def _(P): sub(P['bld'], '<PrereqTech>TECH_HZ_STANDARD_TIME</PrereqTech>', '<PrereqTech>TECH_HZ_NOSUCH</PrereqTech>')


@case('tech id: a draft name that the plan renamed', 'TK', 'ERROR', r'unknown tech TECH_HZ_ATOMIC_CLOCKS in <PrereqTech>')
def _(P): sub(P['bld'], '<PrereqTech>TECH_HZ_ATOMIC_TIMEKEEPING</PrereqTech>', '<PrereqTech>TECH_HZ_ATOMIC_CLOCKS</PrereqTech>')


@case('tech id: a TECH_HZ_ of the plan as ObsoleteTech is accepted and ordered', 'TK', 'ERROR',
      r'ObsoleteTech TECH_HZ_WATER_CLOCKS \(x31\) is not later than PrereqTech TECH_HZ_STANDARD_TIME \(x68.5\)')
def _(P): sub(P['bld'], '<PrereqTech>TECH_HZ_STANDARD_TIME</PrereqTech>', '<PrereqTech>TECH_HZ_STANDARD_TIME</PrereqTech>\n\t\t\t<ObsoleteTech>TECH_HZ_WATER_CLOCKS</ObsoleteTech>')


@case('thread: a building on another thread\'s technology', 'TK', 'WARN', r'PrereqTech TECH_HZ_SPINNING is not a technology of thread TK')
def _(P):
    plan = hz_r7.load_plan()[0]
    t = [x for x in P['techlist'] if x['type'] == 'TECH_HZ_STANDARD_TIME'][0]
    s = rd(P['bld'])
    s = s.replace('<PrereqTech>TECH_HZ_STANDARD_TIME</PrereqTech>', '<PrereqTech>TECH_HZ_SPINNING</PrereqTech>')
    s = s.replace('<iCost>%d</iCost>' % COST[t['cost_col']], '<iCost>%d</iCost>' % COST[plan['TECH_HZ_SPINNING']['cost_col']])
    w(P['bld'], s)


@case('thread: a technology that unlocks nothing', 'TK', 'WARN', r'TECH_HZ_STANDARD_TIME\] no building or unit of this batch has it as PrereqTech')
def _(P):
    t = [x for x in P['techlist'] if x['type'] == 'TECH_HZ_STANDARD_TIME'][0]
    a = [x for x in P['techlist'] if x['type'] == 'TECH_HZ_ATOMIC_TIMEKEEPING'][0]
    s = rd(P['bld'])
    i = s.index('<PrereqTech>TECH_HZ_STANDARD_TIME</PrereqTech>')
    s = s[:i] + s[i:].replace('<PrereqTech>TECH_HZ_STANDARD_TIME</PrereqTech>', '<PrereqTech>TECH_HZ_ATOMIC_TIMEKEEPING</PrereqTech>', 1) \
        .replace('<iCost>%d</iCost>' % COST[t['cost_col']], '<iCost>%d</iCost>' % COST[a['cost_col']], 1)
    w(P['bld'], s)


@case('names: a building named like a planned technology', 'TK', 'ERROR', r'English name "Spinning Wheel" is the name of TECH_HZ_SPINNING_WHEEL in the round-7 plan')
def _(P): sub(P['text'], '<English>Selftest Great Clock</English>', '<English>Spinning Wheel</English>')


@case('names: a building named like a wonder of the installed pack', 'TK', 'ERROR', r'English name "World Wide Web" is already used in the mod by TXT_KEY_BUILDING_HZ_WORLD_WIDE_WEB')
def _(P): sub(P['text'], '<English>Selftest Great Clock</English>', '<English>World Wide Web</English>')


# ---- thread batch: rehome_<B>.tsv
@case('rehome: wrong header', 'TK', 'ERROR', r'header must be exactly: type  kind  old_tech  new_tech  why')
def _(P): sub(P['rehome'], 'old_tech', 'from')


@case('rehome: neither live nor staged', 'TK', 'ERROR', r'BUILDING_NOSUCH\] is neither a live nor a staged building')
def _(P): sub(P['rehome'], 'BUILDING_ATOMIC_CLOCK', 'BUILDING_NOSUCH')


@case('rehome: old_tech is not the present PrereqTech', 'TK', 'ERROR', r'old_tech is TECH_PHYSICS but its present PrereqTech is TECH_MODERN_PHYSICS \(live\)')
def _(P): sub(P['rehome'], 'TECH_MODERN_PHYSICS', 'TECH_PHYSICS')


@case('rehome: new_tech of another thread', 'TK', 'ERROR', r'new_tech TECH_HZ_SPINNING is a technology of thread TL, not of TK')
def _(P): sub(P['rehome'], 'TECH_HZ_ATOMIC_TIMEKEEPING', 'TECH_HZ_SPINNING')


@case('rehome: new_tech is no technology of the thread', 'TK', 'ERROR', r'new_tech TECH_PHYSICS is not a technology of thread TK')
def _(P): sub(P['rehome'], 'TECH_HZ_ATOMIC_TIMEKEEPING', 'TECH_PHYSICS')


@case('rehome: kind does not fit the Type', 'TK', 'ERROR', r'kind unit does not fit the Type')
def _(P): sub(P['rehome'], 'BUILDING_ATOMIC_CLOCK\tbuilding', 'BUILDING_ATOMIC_CLOCK\tunit')


@case('rehome: unknown kind', 'TK', 'ERROR', r"kind must be building, unit, bonus-reveal or bonus-trade \(found 'wonder'\)")
def _(P): sub(P['rehome'], 'BUILDING_ATOMIC_CLOCK\tbuilding', 'BUILDING_ATOMIC_CLOCK\twonder')


@case('rehome: why is empty', 'TK', 'ERROR', r'why is empty')
def _(P): sub(P['rehome'], '\tSAFE-LATER (nothing stranded)', '\t')


@case('rehome: why without a verdict', 'TK', 'WARN', r'why carries no verdict of tools\\rehome_check.py')
def _(P): sub(P['rehome'], 'SAFE-LATER (nothing stranded)', 'it is the atomic clock')


@case('rehome: verdict FORBIDDEN', 'TK', 'ERROR', r'rehome_check.py says FORBIDDEN: take the row out')
def _(P): sub(P['rehome'], 'SAFE-LATER (nothing stranded)', 'FORBIDDEN (named in Python)')


@case('rehome: verdict RISKY', 'TK', 'WARN', r'rehome_check.py says RISKY: the coordinator decides')
def _(P): sub(P['rehome'], 'SAFE-LATER (nothing stranded)', 'RISKY (2 stranded)')


@case('rehome: listed twice', 'TK', 'ERROR', r'BUILDING_ATOMIC_CLOCK\] listed twice')
def _(P): rsub(P['rehome'], r'(BUILDING_ATOMIC_CLOCK\t[^\n]*\n)', r'\1\1')


@case('rehome: a live unit, with its present technology', 'TK', 'ERROR', r'UNIT_CARAVEL\] old_tech is TECH_SAILING but its present PrereqTech is TECH_COMPASS \(live\)')
def _(P): io.open(P['rehome'], 'a', encoding='ascii', newline='\n').write('UNIT_CARAVEL\tunit\tTECH_SAILING\tTECH_HZ_MARINE_CHRONOMETER\tSAFE-LATER (nothing stranded)\n')


@case('rehome: a building of this very batch', 'TK', 'ERROR', r'is a building of this very batch')
def _(P): io.open(P['rehome'], 'a', encoding='ascii', newline='\n').write(
    'BUILDING_HZ_SELFTEST_GREAT_CLOCK\tbuilding\tTECH_HZ_PENDULUM_CLOCK\tTECH_HZ_MARINE_CHRONOMETER\tSAFE-LATER (nothing stranded)\n')


@case('rehome: proposed by two batches', 'TK', 'ERROR', r'BUILDING_ATOMIC_CLOCK\] batch TL proposes to re-home it too')
def _(P): w(os.path.join(os.path.dirname(P['root']), 'TL', 'rehome_TL.tsv'),
            'type\tkind\told_tech\tnew_tech\twhy\nBUILDING_ATOMIC_CLOCK\tbuilding\tTECH_MODERN_PHYSICS\tTECH_HZ_SPINNING\tSAFE-EARLIER\n')


@case('rehome: a table in a batch that is no thread', 'TV', 'ERROR', r'only thread batches propose re-homes')
def _(P): w(os.path.join(P['root'], 'rehome_TV.tsv'), 'type\tkind\told_tech\tnew_tech\twhy\n')


# ---- links in texts: a technology of the plan is a valid target (the valid fixture links to TECH_HZ_SPINNING)
@case('links: a link to a TECH_HZ_ that is not in the plan', 'TK', 'ERROR', r'link target TECH_HZ_NOSUCH does not exist')
def _(P): sub(P['text'], '[LINK=TECH_HZ_SPINNING]', '[LINK=TECH_HZ_NOSUCH]')


# ---- thread batch: bonus rows of rehome_<B>.tsv (kinds bonus-reveal = TechReveal, bonus-trade = TechCityTrade)
@case('rehome bonus: old_tech is not the present TechReveal', 'TK', 'ERROR',
      r'BONUS_ALUMINUM_WARES bonus-reveal\] old_tech is TECH_PHYSICS but its present TechReveal is TECH_INDUSTRIALISM \(live\)')
def _(P): sub(P['rehome'], 'bonus-reveal\tTECH_INDUSTRIALISM', 'bonus-reveal\tTECH_PHYSICS')


@case('rehome bonus: old_tech is not the present TechCityTrade', 'TK', 'ERROR',
      r'BONUS_ALUMINUM_WARES bonus-trade\] old_tech is TECH_PHYSICS but its present TechCityTrade is TECH_INDUSTRIALISM \(live\)')
def _(P): sub(P['rehome'], 'bonus-trade\tTECH_INDUSTRIALISM', 'bonus-trade\tTECH_PHYSICS')


@case('rehome bonus: a bonus kind on a building', 'TK', 'ERROR', r'BUILDING_ATOMIC_CLOCK bonus-trade\] kind bonus-trade does not fit the Type')
def _(P): sub(P['rehome'], 'BUILDING_ATOMIC_CLOCK\tbuilding', 'BUILDING_ATOMIC_CLOCK\tbonus-trade')


@case('rehome bonus: kind building on a bonus', 'TK', 'ERROR', r'BONUS_ALUMINUM_WARES\] kind building does not fit the Type')
def _(P): sub(P['rehome'], 'BONUS_ALUMINUM_WARES\tbonus-reveal', 'BONUS_ALUMINUM_WARES\tbuilding')


@case('rehome bonus: the same row twice', 'TK', 'ERROR', r'BONUS_ALUMINUM_WARES\] listed twice')
def _(P): rsub(P['rehome'], r'(BONUS_ALUMINUM_WARES\tbonus-trade\t[^\n]*\n)', r'\1\1')


@case('rehome bonus: not a bonus of the game', 'TK', 'ERROR', r'BONUS_NOSUCH bonus-reveal\] is neither a live nor a staged bonus')
def _(P): sub(P['rehome'], 'BONUS_ALUMINUM_WARES\tbonus-reveal', 'BONUS_NOSUCH\tbonus-reveal')


@case('rehome bonus: a bonus that waits for no technology today', 'TK', 'ERROR',
      r'BONUS_ABORIGINE bonus-trade\] has no TechCityTrade today: the bonus does not wait for a technology there')
def _(P): io.open(P['rehome'], 'a', encoding='ascii', newline='\n').write(
    'BONUS_ABORIGINE\tbonus-trade\tNONE\tTECH_HZ_STANDARD_TIME\tSAFE-LATER (nothing stranded)\n')


@case('rehome bonus: new_tech of another thread', 'TK', 'ERROR', r'BONUS_ALUMINUM_WARES bonus-trade\] new_tech TECH_HZ_SPINNING is a technology of thread TL, not of TK')
def _(P): sub(P['rehome'], 'bonus-trade\tTECH_INDUSTRIALISM\tTECH_HZ_STANDARD_TIME', 'bonus-trade\tTECH_INDUSTRIALISM\tTECH_HZ_SPINNING')


@case('rehome bonus: neither row of a bonus carries a verdict', 'TK', 'WARN',
      r'BONUS_ALUMINUM_WARES bonus-trade\] why carries no verdict of tools\\rehome_check.py')
def _(P): sub(P['rehome'], 'a bonus row for the test; SAFE-EARLIER', 'a bonus row for the test')


@case('rehome bonus: proposed by two batches', 'TK', 'ERROR', r'BONUS_ALUMINUM_WARES bonus-trade\] batch TL proposes to re-home it too')
def _(P): w(os.path.join(os.path.dirname(P['root']), 'TL', 'rehome_TL.tsv'),
            'type\tkind\told_tech\tnew_tech\twhy\nBONUS_ALUMINUM_WARES\tbonus-trade\tTECH_INDUSTRIALISM\tTECH_HZ_SPINNING\tSAFE-EARLIER\n')


# ---- thread batch: gp_names_<B>.tsv, hints_<B>.json
@case('gp names: the guide\'s wrong unit Type', 'TK', 'ERROR', r'unit UNIT_GREAT_SCIENTIST is not a live great-person unit - the Type is UNIT_SCIENTIST')
def _(P): sub(P['gp'], 'UNIT_SCIENTIST\tSelftest Person Beta', 'UNIT_GREAT_SCIENTIST\tSelftest Person Beta')


@case('gp names: already in the game', 'TK', 'ERROR', r'Aaron Burr\] is already a name in the game: greatperson-name TXT_KEY_GREAT_PERSON_AARON_BURR')
def _(P): sub(P['gp'], 'Selftest Person Beta', 'Aaron Burr')


@case('gp names: listed twice', 'TK', 'ERROR', r'Selftest Person Alpha\] listed twice')
def _(P): sub(P['gp'], 'Selftest Person Beta', 'Selftest Person Alpha')


@case('gp names: too few', 'TK', 'WARN', r'7 names; the guide asks for 8 to 12')
def _(P): rsub(P['gp'], r'[^\n]*Selftest Person Theta[^\n]*\n', '')


@case('gp names: non-ASCII', 'TK', 'ERROR', r'gp_names_TK.tsv\n\s+ERROR non-ASCII byte at line')
def _(P):
    s = rd(P['gp']).replace('Selftest Person Beta', 'Selftest Pers' + chr(0xf6) + 'n Beta')
    io.open(P['gp'], 'w', encoding='utf-8', newline='\n').write(s)


@case('gp names: also in another batch\'s table', 'TK', 'ERROR', r'Selftest Person Beta\] is also in the great-people names of batch TL')
def _(P): w(os.path.join(os.path.dirname(P['root']), 'TL', 'gp_names_TL.tsv'), 'unit\tname\tnote\nUNIT_SCIENTIST\tSelftest Person Beta\tx\n')


@case('hints: not a list of strings', 'TK', 'ERROR', r'must be a JSON list of strings')
def _(P): w(P['hints'], '{"a": "b"}\n')


@case('hints: not JSON', 'TK', 'ERROR', r'is not readable JSON')
def _(P): w(P['hints'], '["a", \n')


@case('hints: three instead of two', 'TK', 'WARN', r'3 hints; the guide asks for two')
def _(P): w(P['hints'], json.dumps(['One hint.', 'Two hints.', 'Three hints.']))


@case('hints: percent sign', 'TK', 'ERROR', r'hint 1\] holds a percent sign')
def _(P): w(P['hints'], json.dumps(['Clocks are 50% better.', 'Two hints.']))


@case('hints: given twice', 'TK', 'ERROR', r'hint 2\] is given twice')
def _(P): w(P['hints'], json.dumps(['The same hint.', 'The same hint.']))


@case('hints: non-ASCII', 'TK', 'ERROR', r'hint 1\] holds a non-ASCII character')
def _(P): io.open(P['hints'], 'w', encoding='utf-8').write(json.dumps(['Caf' + chr(0xe9) + ' clocks.', 'Two hints.'], ensure_ascii=False))


# ---- thread batch: art_<B>.tsv
@case('art: no icon row for a technology', 'TK', 'ERROR', r'hz_tech_standard_time\] no icon row for technology TECH_HZ_STANDARD_TIME')
def _(P): rsub(P['art'], r'hz_tech_standard_time\t[^\n]*\n', '')


@case('art: no icon row for a building', 'TK', 'ERROR', r'no icon row for building BUILDING_HZ_SELFTEST_STANDARD_TIME_WORKS')
def _(P): rsub(P['art'], r'hz_selftest_standard_time_works\t[^\n]*\n', '')


@case('art: a wonder without its splash', 'TK', 'ERROR', r'hz_selftest_great_clock\] no splash row for wonder BUILDING_HZ_SELFTEST_GREAT_CLOCK')
def _(P): rsub(P['art'], r'hz_selftest_great_clock\tsplash[^\n]*\n', '')


@case('art: a national wonder without its splash', 'TK', 'ERROR', r'no splash row for wonder BUILDING_HZ_SELFTEST_HOROLOGY_GUILD')
def _(P): rsub(P['art'], r'hz_selftest_horology_guild\tsplash[^\n]*\n', '')


@case('art: id not lower-case hz_', 'TK', 'ERROR', r'id must be lower-case hz_<name>')
def _(P): sub(P['art'], 'hz_tech_standard_time\ticon', 'HZ_Tech_Standard_Time\ticon')


@case('art: unknown kind', 'TK', 'ERROR', r"kind 'button' is not one of icon, splash, event, portrait, flag, model, glyph")
def _(P): sub(P['art'], 'hz_tech_standard_time\ticon', 'hz_tech_standard_time\tbutton')


@case('art: requested twice', 'TK', 'ERROR', r'hz_tech_standard_time\] icon requested twice')
def _(P): rsub(P['art'], r'(hz_tech_standard_time\t[^\n]*\n)', r'\1\1')


@case('art: an id that fits nothing in the batch', 'TK', 'WARN', r'hz_tech_sundials\] nothing in this batch has this art id')
def _(P): io.open(P['art'], 'a', encoding='ascii', newline='\n').write('hz_tech_sundials\ticon\tSundial\tA gnomon on a dial, bronze on stone, with a long blue shadow, so that it reads small.\n')


@case('art: brief too short', 'TK', 'WARN', r'brief has 2 words')
def _(P): rsub(P['art'], r'(hz_tech_standard_time\ticon\t[^\t]*\t)[^\n]*', r'\1A clock.')


@case('art: wrong header', 'TK', 'ERROR', r'header must be exactly: id  kind  subject  brief')
def _(P): sub(P['art'], 'id\tkind\tsubject\tbrief', 'id\tkind\tbrief')


@case('art: the table is not there yet', 'TK', 'WARN', r'art_TK.tsv is not there yet')
def _(P): os.remove(P['art'])


# ---- plan states (scratch copies of the plan files)
@case('plan: a technology that is only in the draft', 'TK', 'WARN', r'TECH_HZ_STANDARD_TIME is only in the DRAFT plan', )
def _(P):
    P['r7dir'] = plan_copy(P, drop=('TECH_HZ_STANDARD_TIME',))


@case('plan: cost of a building on a draft-only technology is not checked', 'TK', 'WARN', r'iCost not checked: TECH_HZ_STANDARD_TIME is not in the final plan yet')
def _(P):
    P['r7dir'] = plan_copy(P, drop=('TECH_HZ_STANDARD_TIME',))


@case('plan: the thread table says which technologies come from the draft', 'TK', 'WARN', r'does not hold 1 of this thread\'s 5 technologies yet \(TECH_HZ_STANDARD_TIME\)')
def _(P):
    P['r7dir'] = plan_copy(P, drop=('TECH_HZ_STANDARD_TIME',))


@case('plan: cost_columns.tsv behind the plan (the plan\'s cost_col is used, a note says so)', 'TK', 'NOTE', r'round 7 note: .*cost_columns.tsv is behind TECH_PLAN_R7.tsv \(1 technologies new or changed')
def _(P):
    P['r7dir'] = plan_copy(P, stale=('TECH_HZ_STANDARD_TIME',))


@case('plan: no cost_columns.tsv at all (says so in the summary)', 'TK', 'NOTE', r'cost columns: NO cost_columns.tsv \(live grid\)')
def _(P):
    P['r7dir'] = plan_copy(P, no_costcols=True)


@case('cost columns: a live technology without a frozen column', 'TK', 'ERROR', r'iCost cannot be checked: TECH_CALENDAR has no row in content/r7/cost_columns.tsv')
def _(P):
    P['r7dir'] = plan_copy(P, unfreeze=('TECH_CALENDAR',))
    t = [x for x in P['techlist'] if x['type'] == 'TECH_HZ_WATER_CLOCKS'][0]
    s = rd(P['bld'])
    s = s.replace('<PrereqTech>TECH_HZ_WATER_CLOCKS</PrereqTech>', '<PrereqTech>TECH_CALENDAR</PrereqTech>')
    w(P['bld'], s)


def plan_copy(P, drop=(), stale=(), no_costcols=False, unfreeze=()):
    """A scratch copy of the plan folder: `drop` technologies removed from the final plan (they stay in the draft, under
    their draft names), `stale` removed from cost_columns.tsv only, `unfreeze` old techs removed from cost_columns.tsv."""
    d = os.path.join(os.path.dirname(os.path.dirname(P['root'])), 'r7_' + os.path.basename(os.path.dirname(P['root'])))
    os.makedirs(os.path.join(d, 'weave'), exist_ok=True)
    for f in ('TECH_PLAN_R7.tsv', 'TECH_PLAN_R7_draft.tsv', 'TECH_RENAMES_R7.tsv', 'tech_graph.tsv', 'cost_columns.tsv', 'CIVICS_PLAN_R7.tsv',
              'names_existing_r7.tsv'):
        src = os.path.join(hz_r7.R7, f)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(d, f))
    if os.path.exists(hz_r7.COLUMNS):
        shutil.copy(hz_r7.COLUMNS, os.path.join(d, 'weave', 'columns.tsv'))
    if drop:
        p = os.path.join(d, 'TECH_PLAN_R7.tsv')
        lines = io.open(p, encoding='utf-8').read().splitlines()
        io.open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(l for l in lines if not any('\t%s\t' % t in l for t in drop)) + '\n')
    c = os.path.join(d, 'cost_columns.tsv')
    if no_costcols:
        os.remove(c)
    elif drop or stale or unfreeze:
        lines = io.open(c, encoding='utf-8').read().splitlines()
        io.open(c, 'w', encoding='utf-8', newline='\n').write('\n'.join(l for l in lines if l.split('\t')[0] not in tuple(drop) + tuple(stale) + tuple(unfreeze)) + '\n')
    return d


# ---- civics batch
@case('civics: a civic that is not in the plan', 'TV', 'ERROR', r'CIVIC_HZ_SELFTEST_EXTRA\] not in CIVICS_PLAN_R7.tsv: the list of civics is fixed')
def _(P):
    c = dict(P['plan'][0])
    c['type'] = 'CIVIC_HZ_SELFTEST_EXTRA'
    sub(P['civ'], '\t</CivicInfos>', civic_entry(c) + '\n\t</CivicInfos>')
    sub(P['text'], '</Civ4GameText>', ''.join('\t<TEXT>\n\t\t<Tag>TXT_KEY_CIVIC_HZ_SELFTEST_EXTRA%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (s_, v)
                                             for s_, v in (('', 'Selftest Extra'), ('_PEDIA', CIVPEDIA), ('_STRATEGY', 'x'))) + '</Civ4GameText>')


@case('civics: a planned civic is missing', 'TV', 'ERROR', r'planned civic "[^"]+" \(CIVICOPTION_[A-Z_]+\) is missing')
def _(P): rsub(P['civ'], r'\t\t<CivicInfo>(?:(?!</CivicInfo>).)*<Type>%s</Type>.*?</CivicInfo>\n' % P['plan'][1]['type'], '')


@case('civics: name differs from the plan', 'TV', 'ERROR', r'name text is "Selftest Wrong Name"; the plan\'s name is')
def _(P): sub(P['text'], '<English>%s</English>' % P['plan'][1]['name'], '<English>Selftest Wrong Name</English>')


@case('civics: CivicOptionType differs from the plan', 'TV', 'ERROR', r'CivicOptionType is CIVICOPTION_GARBAGE; the plan says')
def _(P):
    c = P['plan'][1]
    rsub(P['civ'], r'<CivicOptionType>%s</CivicOptionType>(\s*<Type>%s</Type>)' % (c['option'], c['type']), r'<CivicOptionType>CIVICOPTION_GARBAGE</CivicOptionType>\1')


@case('civics: no CivicOptionType', 'TV', 'ERROR', r'no <CivicOptionType>: the engine would index option -1')
def _(P):
    c = P['plan'][1]
    rsub(P['civ'], r'\t\t\t<CivicOptionType>%s</CivicOptionType>\n(\s*<Type>%s</Type>)' % (c['option'], c['type']), r'\1')


@case('civics: CivicOptionType unknown', 'TV', 'ERROR', r'CivicOptionType CIVICOPTION_NOSUCH is neither a live option nor a staged one')
def _(P):
    c = P['plan'][1]
    rsub(P['civ'], r'<CivicOptionType>%s</CivicOptionType>(\s*<Type>%s</Type>)' % (c['option'], c['type']), r'<CivicOptionType>CIVICOPTION_NOSUCH</CivicOptionType>\1')


def new_option_civics(P):
    return [c for c in P['plan'] if c['option'] == hz_r7.CIVIC_BATCHES['TV']]


@case('civics: the first civic of the new option has a technology', 'TV', 'ERROR', r'the FIRST civic of the new option CIVICOPTION_HZ_JUSTICE must be its default without a technology')
def _(P):
    d = new_option_civics(P)[0]
    rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)<TechPrereq>NONE</TechPrereq>' % d['type'], r'\1<TechPrereq>TECH_WRITING</TechPrereq>')


@case('civics: no tech-less civic in the new option', 'TV', 'ERROR', r'option CIVICOPTION_HZ_JUSTICE has 0 tech-less civics \(none\); exactly one')
def _(P):
    d = new_option_civics(P)[0]
    rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)<TechPrereq>NONE</TechPrereq>' % d['type'], r'\1<TechPrereq>TECH_WRITING</TechPrereq>')


@case('civics: two tech-less civics in the new option', 'TV', 'ERROR', r'option CIVICOPTION_HZ_JUSTICE has 2 tech-less civics')
def _(P):
    d = new_option_civics(P)[1]
    rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)<TechPrereq>[A-Z_]+</TechPrereq>' % d['type'], r'\1<TechPrereq>NONE</TechPrereq>')


@case('civics: a tech-less civic that is not the first of its new option', 'TV', 'ERROR', r'a tech-less civic of a new option must be its first entry')
def _(P):
    d = new_option_civics(P)[1]
    rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)<TechPrereq>[A-Z_]+</TechPrereq>' % d['type'], r'\1<TechPrereq>NONE</TechPrereq>')


@case('civics: a tech-less civic in an OLD option', 'TV', 'ERROR', r'no TechPrereq in the existing option')
def _(P):
    c = [x for x in P['plan'] if x['option'] != hz_r7.CIVIC_BATCHES['TV']][0]
    rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)\t\t\t<TechPrereq>[A-Z_]+</TechPrereq>\n' % c['type'], r'\1')


@case('civics: the default of the new option has an effect', 'TV', 'ERROR', r'the default of a new option must have no effect, no upkeep and iAnarchyLength 0 \(found <iCivicHappiness>\)')
def _(P):
    d = new_option_civics(P)[0]
    rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)(\t\t</CivicInfo>)' % d['type'], r'\1\t\t\t<iCivicHappiness>1</iCivicHappiness>\n\2')


@case('civics: the default of the new option has an upkeep', 'TV', 'ERROR', r'the default of a new option must have no effect, no upkeep and iAnarchyLength 0 \(found <Upkeep>\)')
def _(P):
    d = new_option_civics(P)[0]
    rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)(\t\t</CivicInfo>)' % d['type'], r'\1\t\t\t<Upkeep>UPKEEP_LOW</Upkeep>\n\2')


def add_tag(P, xml, i=1):
    c = P['plan'][i]
    rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)(\t\t</CivicInfo>)' % c['type'], lambda m: m.group(1) + xml + '\n' + m.group(2))


@case('civics: a "Do NOT use" tag', 'TV', 'ERROR', r'<iCityLimit> must not be used')
def _(P): add_tag(P, '\t\t\t<iCityLimit>5</iCityLimit>')


@case('civics: a dead tag', 'TV', 'ERROR', r'<iLandmarkHappiness> must not be used \(dead')
def _(P): add_tag(P, '\t\t\t<iLandmarkHappiness>1</iLandmarkHappiness>')


@case('civics: a tag that no live civic uses (Do NOT use: untested)', 'TV', 'ERROR', r'<bNoUnhealthyPopulation> must not be used \(no live civic uses it')
def _(P): add_tag(P, '\t\t\t<bNoUnhealthyPopulation>1</bNoUnhealthyPopulation>')


@case('civics: a live tag outside the whitelist', 'TV', 'WARN', r'<iHurryCostModifier> is not in the civic tag whitelist')
def _(P): add_tag(P, '\t\t\t<iHurryCostModifier>10</iHurryCostModifier>')


@case('civics: a misspelt tag', 'TV', 'ERROR', r'tag path <iCivicHapiness> is not used by any live CivicInfo')
def _(P): add_tag(P, '\t\t\t<iCivicHapiness>1</iCivicHapiness>')


@case('civics: iAIWeight is accepted (whitelist) and range-checked', 'TV', 'WARN', r'iAIWeight 50: use 2 to 10')
def _(P): add_tag(P, '\t\t\t<iAIWeight>50</iAIWeight>')


BPM = ('\t\t\t<BuildingProductionModifiers>\n\t\t\t\t<BuildingProductionModifier>\n\t\t\t\t\t<BuildingType>%s</BuildingType>\n'
       '\t\t\t\t\t<iProductionModifier>%s</iProductionModifier>\n\t\t\t\t</BuildingProductionModifier>\n\t\t\t</BuildingProductionModifiers>')


@case('civics: a building name that does not exist (trap 5)', 'TV', 'ERROR', r'<BuildingType> names BUILDING_NOSUCH, which is not a Type of the installed game')
def _(P): add_tag(P, BPM % ('BUILDING_NOSUCH', 10))


@case('civics: a building of another round-7 batch', 'TV', 'ERROR', r'<BuildingType> names BUILDING_HZ_SELFTEST_GREAT_CLOCK of round-7 batch TK: a civic may only name LIVE types')
def _(P):
    make_thread(os.path.dirname(P['root']))
    add_tag(P, BPM % ('BUILDING_HZ_SELFTEST_GREAT_CLOCK', 10))


@case('civics: a list entry of the wrong kind', 'TV', 'ERROR', r'<BuildingType> holds UNIT_WARRIOR, which is not a BUILDING type')
def _(P): add_tag(P, BPM % ('UNIT_WARRIOR', 10))


@case('civics: a list read by position written value first', 'TV', 'ERROR', r'<BuildingProductionModifier> must be <BuildingType> then <iProductionModifier>')
def _(P): add_tag(P, '\t\t\t<BuildingProductionModifiers>\n\t\t\t\t<BuildingProductionModifier>\n\t\t\t\t\t<iProductionModifier>10</iProductionModifier>\n'
                     '\t\t\t\t\t<BuildingType>BUILDING_BARRACKS</BuildingType>\n\t\t\t\t</BuildingProductionModifier>\n\t\t\t</BuildingProductionModifiers>')


@case('civics: a list value outside the sane range', 'TV', 'WARN', r'<BuildingProductionModifiers> BUILDING_BARRACKS: 80 is outside the sane range 5..20')
def _(P): add_tag(P, BPM % ('BUILDING_BARRACKS', 80))


@case('civics: a building on a disabled technology', 'TV', 'ERROR', r'a building whose technology is disabled \(dead content\)')
def _(P):
    dead = sorted(t for t, b in REFS['buildings'].items() if not b['live'] and b['tech'] and b['tech'] != 'TECH_DUMMY')[0]
    add_tag(P, BPM % (dead, 10))


@case('civics: CivicAttitudeChanges in the live three-part form is accepted; a civic of the batch may be named', 'TV', 'WARN',
      r'<CivicAttitudeChanges> %s: 9 is outside the sane range -3..5')
def _(P):
    add_tag(P, '\t\t\t<CivicAttitudeChanges>\n\t\t\t\t<CivicAttitudeChange>\n\t\t\t\t\t<CivicType>%s</CivicType>\n\t\t\t\t\t<iAttitudeChange>9</iAttitudeChange>\n'
               '\t\t\t\t\t<Description>TXT_KEY_CIVIC_ATTITUDE_MONARCHY_TO_MONARCHY</Description>\n\t\t\t\t</CivicAttitudeChange>\n\t\t\t</CivicAttitudeChanges>' % P['plan'][2]['type'])


CASES[-1] = CASES[-1][:3] + (CASES[-1][3].replace('%s', r'CIVIC_HZ_[A-Z_]+'),) + CASES[-1][4:]


@case('civics: YieldModifiers with two values', 'TV', 'ERROR', r'<YieldModifiers> needs exactly 3 whole numbers')
def _(P): rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?<YieldModifiers>\n)\t\t\t\t<iYield>0</iYield>\n' % P['plan'][1]['type'], r'\1')


@case('civics: a yield line above the sane range', 'TV', 'WARN', r'<YieldModifiers> value 40 \(position 2\) is above the sane')
def _(P): rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)<iYield>2</iYield>' % P['plan'][1]['type'], r'\1<iYield>40</iYield>')


@case('civics: a plain number outside the sane range', 'TV', 'WARN', r'<iCivicHappiness> 12 is outside the sane range')
def _(P): rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)<iCivicHappiness>1</iCivicHappiness>' % P['plan'][1]['type'], r'\1<iCivicHappiness>12</iCivicHappiness>')


@case('civics: growth modifier of -100', 'TV', 'ERROR', r'iPopulationgrowthratepercentage must stay above -100')
def _(P): add_tag(P, '\t\t\t<iPopulationgrowthratepercentage>-100</iPopulationgrowthratepercentage>')


@case('civics: iInflation', 'TV', 'WARN', r'iInflation 10: it dominates the AI')
def _(P): add_tag(P, '\t\t\t<iInflation>10</iInflation>')


@case('civics: a property manipulator in another form', 'TV', 'ERROR', r'<PropertyManipulators>: only the live form is allowed')
def _(P): add_tag(P, '\t\t\t<PropertyManipulators>\n\t\t\t\t<PropertySource>\n\t\t\t\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>\n'
                     '\t\t\t\t\t<PropertyType>PROPERTY_CRIME</PropertyType>\n\t\t\t\t\t<GameObjectType>GAMEOBJECT_PLAYER</GameObjectType>\n'
                     '\t\t\t\t\t<RelationType>RELATION_ASSOCIATED</RelationType>\n\t\t\t\t\t<iAmountPerTurn>-3</iAmountPerTurn>\n\t\t\t\t</PropertySource>\n\t\t\t</PropertyManipulators>')


@case('civics: a property amount outside the sane range', 'TV', 'WARN', r'PROPERTY_CRIME -60 per turn is outside the sane range -25..10')
def _(P): add_tag(P, '\t\t\t<PropertyManipulators>\n\t\t\t\t<PropertySource>\n\t\t\t\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>\n'
                     '\t\t\t\t\t<PropertyType>PROPERTY_CRIME</PropertyType>\n\t\t\t\t\t<GameObjectType>GAMEOBJECT_CITY</GameObjectType>\n'
                     '\t\t\t\t\t<RelationType>RELATION_ASSOCIATED</RelationType>\n\t\t\t\t\t<iAmountPerTurn>-60</iAmountPerTurn>\n\t\t\t\t</PropertySource>\n\t\t\t</PropertyManipulators>')


@case('civics: only lines the AI cannot see', 'TV', 'WARN', r'no line the AI can see')
def _(P):
    c = P['plan'][1]
    rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)\t\t\t<iCivicHappiness>1</iCivicHappiness>\n\t\t\t<YieldModifiers>.*?</YieldModifiers>\n' % c['type'],
         r'\1\t\t\t<iHomeAreaMaintenanceModifier>2</iHomeAreaMaintenanceModifier>\n')


@case('civics: no upkeep', 'TV', 'WARN', r'no <Upkeep>: a civic is a choice with a price')
def _(P): rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)\t\t\t<Upkeep>UPKEEP_LOW</Upkeep>\n' % P['plan'][1]['type'], r'\1')


@case('civics: wrong Button path', 'TV', 'ERROR', r'<Button> is Art/Interface/Buttons/Civics/x.dds; the naming rule needs Art/Interface/Buttons/Horizons/hz_civic_')
def _(P): rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)<Button>[^<]*</Button>' % P['plan'][1]['type'], r'\1<Button>Art/Interface/Buttons/Civics/x.dds</Button>')


@case('civics: text key not by the naming rule', 'TV', 'ERROR', r'<Civilopedia> is TXT_KEY_CIVIC_HZ_[A-Z_]+_TEXT; the naming rule needs TXT_KEY_CIVIC_HZ_[A-Z_]+_PEDIA')
def _(P):
    c = P['plan'][1]
    sub(P['civ'], '<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % c['type'], '<Civilopedia>TXT_KEY_%s_TEXT</Civilopedia>' % c['type'])
    sub(P['text'], '<Tag>TXT_KEY_%s_PEDIA</Tag>' % c['type'], '<Tag>TXT_KEY_%s_TEXT</Tag>' % c['type'])


@case('civics: Type without the CIVIC_HZ_ prefix', 'TV', 'ERROR', r'Type must start with CIVIC_HZ_')
def _(P):
    c = P['plan'][1]
    sub(P['civ'], '<Type>%s</Type>' % c['type'], '<Type>CIVIC_SELFTEST_PLAIN</Type>')


@case('civics: TechPrereq unknown', 'TV', 'ERROR', r'unknown tech TECH_NOSUCH in <TechPrereq>')
def _(P): rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)<TechPrereq>[A-Z_]+</TechPrereq>' % P['plan'][1]['type'], r'\1<TechPrereq>TECH_NOSUCH</TechPrereq>')


@case('civics: TechPrereq disabled', 'TV', 'ERROR', r'tech TECH_[A-Z0-9_]+ in <TechPrereq> is DISABLED')
def _(P):
    dead = sorted(t for t, v in REFS['techs'].items() if not v['enabled'] and t != 'TECH_DUMMY')[0]
    rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)<TechPrereq>[A-Z_]+</TechPrereq>' % P['plan'][1]['type'], r'\1<TechPrereq>%s</TechPrereq>' % dead)


@case('civics: TechPrereq differs from the plan', 'TV', 'WARN', r'TechPrereq is TECH_WRITING; the plan says')
def _(P): rsub(P['civ'], r'(<Type>%s</Type>(?:(?!</CivicInfo>).)*?)<TechPrereq>[A-Z_]+</TechPrereq>' % P['plan'][1]['type'], r'\1<TechPrereq>TECH_WRITING</TechPrereq>')


@case('civics: pedia too short', 'TV', 'WARN', r'_PEDIA has 2 words; the guide asks for 90 to 150')
def _(P): rsub(P['text'], r'(<Tag>TXT_KEY_%s_PEDIA</Tag>\s*<English>).*?(</English>)' % P['plan'][1]['type'], r'\1Too short.\2')


@case('civics: an entry for a LIVE civic (same Type)', 'TV', 'ERROR', r'CIVIC_MONARCHY\] an entry for a LIVE civic')
def _(P): sub(P['civ'], '\t</CivicInfos>', '\t\t<CivicInfo>\n\t\t\t<Type>CIVIC_MONARCHY</Type>\n\t\t\t<iCivicHappiness>1</iCivicHappiness>\n\t\t</CivicInfo>\n\t</CivicInfos>')


@case('civics: a zDepend file for a live civic', 'TV', 'ERROR', r'zDepend_Horizons_TV_CIV4CivicInfos.xml\n\s+ERROR \[CIVIC_MONARCHY\] an entry for a LIVE civic')
def _(P): w(os.path.join(os.path.dirname(P['civ']), 'zDepend_Horizons_TV_CIV4CivicInfos.xml'),
            "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4CivicInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml\">\n\t<CivicInfos>\n"
            '\t\t<CivicInfo>\n\t\t\t<Type>CIVIC_MONARCHY</Type>\n\t\t\t<iCivicHappiness>1</iCivicHappiness>\n\t\t</CivicInfo>\n\t</CivicInfos>\n</Civ4CivicInfos>\n')


@case('civics: wrong root element (the loader would read nothing)', 'TV', 'ERROR', r'root element is <Civ4CivicsInfos>; the loader looks for <Civ4CivicInfos><CivicInfos><CivicInfo>')
def _(P):
    s = rd(P['civ']).replace('<Civ4CivicInfos ', '<Civ4CivicsInfos ').replace('</Civ4CivicInfos>', '</Civ4CivicsInfos>')
    w(P['civ'], s)


@case('civics: the list element misnamed', 'TV', 'ERROR', r'unexpected <Civics> under <Civ4CivicInfos> \(only <CivicInfos>\)')
def _(P):
    s = rd(P['civ']).replace('<CivicInfos>', '<Civics>').replace('</CivicInfos>', '</Civics>')
    w(P['civ'], s)


@case('civic option: a second tag', 'TV', 'ERROR', r'<bPolicy>: a civic option holds Type and Description, nothing else')
def _(P): sub(P['opt'], '\t\t</CivicOptionInfo>', '\t\t\t<bPolicy>1</bPolicy>\n\t\t</CivicOptionInfo>')


@case('civic option: not the option of the batch', 'TV', 'ERROR', r'CIVICOPTION_HZ_LAW\] batch TV owns exactly one new option, CIVICOPTION_HZ_JUSTICE')
def _(P):
    sub(P['opt'], 'CIVICOPTION_HZ_JUSTICE', 'CIVICOPTION_HZ_LAW', 2)
    w(P['text'], rd(P['text']).replace('CIVICOPTION_HZ_JUSTICE', 'CIVICOPTION_HZ_LAW').replace('CIVICOPTION_ABBR_HZ_JUSTICE', 'CIVICOPTION_ABBR_HZ_LAW'))
    w(P['civ'], rd(P['civ']).replace('CIVICOPTION_HZ_JUSTICE', 'CIVICOPTION_HZ_LAW'))


@case('civic option: the short column title is missing', 'TV', 'ERROR', r'text TXT_KEY_CIVICOPTION_ABBR_HZ_JUSTICE \(the short column title for the Foreign Advisor\) is missing')
def _(P): rsub(P['text'], r'\t<TEXT>\s*<Tag>TXT_KEY_CIVICOPTION_ABBR_HZ_JUSTICE</Tag>.*?</TEXT>\n', '')


@case('civic option: wrong Description key', 'TV', 'ERROR', r'<Description> must be TXT_KEY_CIVICOPTION_HZ_JUSTICE')
def _(P):
    sub(P['opt'], '<Description>TXT_KEY_CIVICOPTION_HZ_JUSTICE</Description>', '<Description>TXT_KEY_CIVICOPTION_JUSTICE_HZ</Description>')
    sub(P['text'], '<Tag>TXT_KEY_CIVICOPTION_HZ_JUSTICE</Tag>', '<Tag>TXT_KEY_CIVICOPTION_JUSTICE_HZ</Tag>')


@case('civic option: the option file is missing', 'TV', 'ERROR', r'batch TV must define the option CIVICOPTION_HZ_JUSTICE')
def _(P): os.remove(P['opt'])


@case('civic option: no civic belongs to it', 'TV', 'ERROR', r'no civic of this run belongs to the option')
def _(P): w(P['civ'], rd(P['civ']).replace('<CivicOptionType>CIVICOPTION_HZ_JUSTICE</CivicOptionType>', '<CivicOptionType>CIVICOPTION_GARBAGE</CivicOptionType>'))


@case('civic option: a title that is also another name is a WARN only', 'TV', 'WARN', r'category title "Agriculture" is also the name of')
def _(P): sub(P['text'], '<English>Selftest Justice</English>', '<English>Agriculture</English>')


@case('civics: art table without the icon of a civic', 'TV', 'ERROR', r'no icon row for civic CIVIC_HZ_')
def _(P): rsub(P['art'], r'hz_civic_[a-z_]+\ticon[^\n]*\n', '')


@case('civics: art table not there yet', 'TV', 'WARN', r'art_TV.tsv is not there yet \(one icon row per civic\)')
def _(P): os.remove(P['art'])


@case('civics: a civic in a batch that is no civics batch', 'TK', 'ERROR', r'civics belong to batches TV and TI only')
def _(P):
    c = dict(hz_r7.load_civics_plan()['CIVIC_HZ_OLIGARCHY'])
    w(os.path.join(os.path.dirname(P['bld']), 'Horizons_TK_CIV4CivicInfos.xml'),
      "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4CivicInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml\">\n\t<CivicInfos>\n"
      + civic_entry(c) + '\n\t</CivicInfos>\n</Civ4CivicInfos>\n')
    sub(P['text'], '</Civ4GameText>', ''.join('\t<TEXT>\n\t\t<Tag>TXT_KEY_CIVIC_HZ_OLIGARCHY%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (s_, v)
                                             for s_, v in (('', c['name']), ('_PEDIA', CIVPEDIA), ('_STRATEGY', 'x'))) + '</Civ4GameText>')


# ---- the weave batch
@case('TX: the weave tool\'s verdict is part of the report (skipped here with --no-weave)', 'TX', 'WARN',
      r'staging\\TX \(techweave.py verify\)\n\s+WARN\s+not run \(--no-weave\)')
def _(P): w(os.path.join(P['root'], 'notes_TX.md'), 'x\n')


@case('TX: a re-home merge entry with more than Type and PrereqTech', 'TX', 'ERROR', r're-home merge entry may hold only Type and PrereqTech \(found iCost\)')
def _(P): w(os.path.join(P['root'], 'Modules', 'Horizons', 'zDepend_Horizons_TX_CIV4BuildingInfos.xml'),
            "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4BuildingInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml\">\n\t<BuildingInfos>\n"
            '\t\t<BuildingInfo>\n\t\t\t<Type>BUILDING_ATOMIC_CLOCK</Type>\n\t\t\t<PrereqTech>TECH_HZ_ATOMIC_TIMEKEEPING</PrereqTech>\n\t\t\t<iCost>5</iCost>\n'
            '\t\t</BuildingInfo>\n\t</BuildingInfos>\n</Civ4BuildingInfos>\n')


@case('TX: a re-home merge entry onto a technology outside the plan', 'TX', 'ERROR', r'PrereqTech TECH_PHYSICS is not a technology of the round-7 plan')
def _(P): w(os.path.join(P['root'], 'Modules', 'Horizons', 'zDepend_Horizons_TX_CIV4BuildingInfos.xml'),
            "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4BuildingInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml\">\n\t<BuildingInfos>\n"
            '\t\t<BuildingInfo>\n\t\t\t<Type>BUILDING_ATOMIC_CLOCK</Type>\n\t\t\t<PrereqTech>TECH_PHYSICS</PrereqTech>\n'
            '\t\t</BuildingInfo>\n\t</BuildingInfos>\n</Civ4BuildingInfos>\n')


@case('TX: a re-home merge entry for a Horizons Type', 'TX', 'ERROR', r'a Horizons Type is re-homed in its own batch\'s XML, never by a merge entry')
def _(P):
    os.makedirs(os.path.join(P['root'], 'Modules', 'Horizons'), exist_ok=True)
    # the target must be known as a staged Type: a round-1 style batch in the scratch staging
    hn = os.path.join(os.path.dirname(P['root']), 'HN', 'Modules', 'Horizons', 'Horizons_HN_CIV4BuildingInfos.xml')
    w(hn, "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4BuildingInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml\">\n\t<BuildingInfos>\n"
          '\t\t<BuildingInfo>\n\t\t\t<Type>BUILDING_HZ_SELFTEST_OLD_WONDER</Type>\n\t\t\t<PrereqTech>TECH_COMPUTERS</PrereqTech>\n\t\t</BuildingInfo>\n'
          '\t</BuildingInfos>\n</Civ4BuildingInfos>\n')
    w(os.path.join(P['root'], 'Modules', 'Horizons', 'zDepend_Horizons_TX_CIV4BuildingInfos.xml'),
      "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4BuildingInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml\">\n\t<BuildingInfos>\n"
      '\t\t<BuildingInfo>\n\t\t\t<Type>BUILDING_HZ_SELFTEST_OLD_WONDER</Type>\n\t\t\t<PrereqTech>TECH_HZ_HYPERTEXT</PrereqTech>\n'
      '\t\t</BuildingInfo>\n\t</BuildingInfos>\n</Civ4BuildingInfos>\n')


FAKE_WEAVE = '''# -*- coding: utf-8 -*-
"""Scratch stand-in for content/r7/weave/techweave.py (selftest): prints what the real verify prints in one state."""
import sys
STATE = %r
if sys.argv[1:2] != ['verify']:
    sys.exit(2)
if STATE == 'stale':
    print('  FAIL  every new entry: text keys, advisor, cost exactly as plan + author data say - 17 differences')
    print('verify: 55 checks, 1 FAILED - STALE, not broken: the plan, an author table or staged texts changed after the '
          'last emit. Run: python techweave.py emit   and then verify again')
    sys.exit(1)
if STATE == 'broken':
    print('  FAIL  the patched core file keeps every enabled technology of the old tree - 3 missing')
    print('verify: 55 checks, 1 FAILED')
    sys.exit(1)
print('verify: 55 checks, 0 FAILED - the emitted files encode the plan, and revert gives back the original bytes')
'''


def fake_weave(P, state):
    """Points the validator at a scratch plan folder whose weave tool is a stand-in in the given state."""
    w(os.path.join(P['root'], 'notes_TX.md'), 'x\n')
    P['r7dir'] = plan_copy(P)
    w(os.path.join(P['r7dir'], 'weave', 'techweave.py'), FAKE_WEAVE % state)
    P['weave'] = True


@case('TX: the weave tool says STALE (an input changed after the last emit): one warning, no error', 'TX', 'WARN',
      r'STALE, not broken: the plan, an author table or staged texts changed after the last emit \(1 failed check, all of the stale kind\)')
def _(P): fake_weave(P, 'stale')


@case('TX: the weave tool fails for real: errors', 'TX', 'ERROR', r'techweave.py verify failed \(exit 1\)')
def _(P): fake_weave(P, 'broken')


@case('TX: the weave tool passes: its last line is in the summary', 'TX', 'NOTE',
      r'round 7 note: techweave.py verify: verify: 55 checks, 0 FAILED')
def _(P): fake_weave(P, 'ok')


@case('TX: the accepted re-home table is not what the thread batches\' tables say', 'TX', 'WARN',
      r'rehome_accepted.tsv\n\s+WARN\s+is not what the thread batches\' tables say: 1 row only in the batches\' tables \(BUILDING_WATERCLOCK\); '
      r'1 only in the accepted table \(BUILDING_OPERA_HOUSE\); 1 with another technology \(BUILDING_ATOMIC_CLOCK\)')
def _(P):
    w(os.path.join(P['root'], 'notes_TX.md'), 'x\n')
    P['r7dir'] = plan_copy(P)
    head = 'type\tkind\told_tech\tnew_tech\twhy\n'
    w(os.path.join(os.path.dirname(P['root']), 'TK', 'rehome_TK.tsv'), head +
      'BUILDING_WATERCLOCK\tbuilding\tTECH_WATERWHEELS\tTECH_HZ_WATER_CLOCKS\tSAFE-EARLIER\n'
      'BUILDING_ATOMIC_CLOCK\tbuilding\tTECH_MODERN_PHYSICS\tTECH_HZ_ATOMIC_TIMEKEEPING\tSAFE-LATER (nothing stranded)\n')
    w(os.path.join(P['r7dir'], 'rehome_accepted.tsv'), head +
      'BUILDING_ATOMIC_CLOCK\tbuilding\tTECH_MODERN_PHYSICS\tTECH_HZ_STANDARD_TIME\tx\n'
      'BUILDING_OPERA_HOUSE\tbuilding\tTECH_REALISM\tTECH_HZ_OPERA\tx\n')


def bonus_merge(P, body):
    """A zDepend bonus file in the scratch TX batch with the given entry lines."""
    w(os.path.join(P['root'], 'Modules', 'Horizons', 'zDepend_Horizons_TX_CIV4BonusInfos.xml'),
      "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4BonusInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml\">\n\t<BonusInfos>\n"
      '\t\t<BonusInfo>\n' + ''.join('\t\t\t%s\n' % l for l in body) + '\t\t</BonusInfo>\n\t</BonusInfos>\n</Civ4BonusInfos>\n')


@case('TX: a bonus re-home merge entry with another tag', 'TX', 'ERROR',
      r'BONUS_ALUMINUM_WARES\] re-home merge entry for a bonus may hold only Type, TechReveal and TechCityTrade \(found iHealth\)')
def _(P): bonus_merge(P, ['<Type>BONUS_ALUMINUM_WARES</Type>', '<TechReveal>TECH_HZ_ALUMINUM_SMELTING</TechReveal>',
                          '<TechCityTrade>TECH_HZ_ALUMINUM_SMELTING</TechCityTrade>', '<iHealth>1</iHealth>'])


@case('TX: a bonus re-home merge entry onto a technology outside the plan', 'TX', 'ERROR',
      r'BONUS_ALUMINUM_WARES\] TechCityTrade TECH_PHYSICS is not a technology of the round-7 plan')
def _(P): bonus_merge(P, ['<Type>BONUS_ALUMINUM_WARES</Type>', '<TechReveal>TECH_HZ_ALUMINUM_SMELTING</TechReveal>',
                          '<TechCityTrade>TECH_PHYSICS</TechCityTrade>'])


@case('TX: a bonus re-home merge entry without a technology', 'TX', 'ERROR',
      r'BONUS_ALUMINUM_WARES\] re-home merge entry without <TechReveal> or <TechCityTrade>')
def _(P): bonus_merge(P, ['<Type>BONUS_ALUMINUM_WARES</Type>'])


@case('TX: a bonus re-home merge entry for a bonus that does not exist', 'TX', 'ERROR', r'BONUS_NOSUCH\] zDepend patch targets a Type that does not exist')
def _(P): bonus_merge(P, ['<Type>BONUS_NOSUCH</Type>', '<TechCityTrade>TECH_HZ_ALUMINUM_SMELTING</TechCityTrade>'])


@case('TX: a bonus re-home merge entry for a bonus of the pack', 'TX', 'ERROR',
      r'BONUS_HZ_BEAMED_POWER\] a Horizons Type is re-homed in its own batch\'s XML, never by a merge entry')
def _(P): bonus_merge(P, ['<Type>BONUS_HZ_BEAMED_POWER</Type>', '<TechCityTrade>TECH_HZ_ORBITAL_SOLAR_POWER</TechCityTrade>'])


@case('TX: a tech file with a wrong root', 'TX', 'ERROR', r'root element is <Civ4TechInfo>; the loader looks for <Civ4TechInfos><TechInfos><TechInfo>')
def _(P): w(os.path.join(P['root'], 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml'),
            "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4TechInfo xmlns=\"x-schema:../../XML/Schema/C2C_CIV4TechnologiesSchema.xml\">\n\t<TechInfos>\n"
            '\t</TechInfos>\n</Civ4TechInfo>\n')


TECH_ENTRY = ('\t\t<TechInfo>\n\t\t\t<Type>%(t)s</Type>\n\t\t\t<Description>TXT_KEY_%(t)s</Description>\n'
              '\t\t\t<Civilopedia>TXT_KEY_%(t)s_PEDIA</Civilopedia>\n\t\t\t<Advisor>ADVISOR_SCIENCE</Advisor>\n\t\t\t<iCost>%(cost)s</iCost>\n'
              '\t\t\t<Era>%(era)s</Era>\n\t\t\t<iAsset>8</iAsset>\n\t\t\t<bTrade>1</bTrade>\n\t\t\t<iGridX>%(x)s</iGridX>\n\t\t\t<iGridY>%(y)s</iGridY>\n'
              '\t\t\t<Flavors>\n\t\t\t\t<Flavor>\n\t\t\t\t\t<FlavorType>FLAVOR_SCIENCE</FlavorType>\n\t\t\t\t\t<iFlavor>5</iFlavor>\n\t\t\t\t</Flavor>\n\t\t\t</Flavors>\n'
              '\t\t\t<OrPreReqs>\n\t\t\t\t<PrereqTech>%(or)s</PrereqTech>\n\t\t\t</OrPreReqs>\n\t\t\t<Quote>TXT_KEY_%(t)s_QUOTE</Quote>\n'
              '\t\t\t<Sound>AS2D_TECH_GENERIC</Sound>\n\t\t\t<SoundMP>AS2D_TECH_GENERIC</SoundMP>\n'
              '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_tech_%(n)s.dds</Button>\n%(extra)s\t\t</TechInfo>\n')


def tech_file(P, change=None, extra=''):
    """A one-entry tech file for TECH_HZ_WATER_CLOCKS in the scratch TX batch, with its three texts."""
    p = hz_r7.load_plan()[0]['TECH_HZ_WATER_CLOCKS']
    d = {'t': p['type'], 'cost': p['cost'], 'era': p['era'], 'x': p['x_new'], 'y': p['y'], 'or': p['ors'][0], 'n': 'water_clocks', 'extra': extra}
    d.update(change or {})
    w(os.path.join(P['root'], 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml'),
      "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4TechInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4TechnologiesSchema.xml\">\n\t<TechInfos>\n"
      + TECH_ENTRY % d + '\t</TechInfos>\n</Civ4TechInfos>\n')
    w(os.path.join(P['root'], 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TX_CIV4GameText.xml'),
      text_xml([('TXT_KEY_' + p['type'], p['name']), ('TXT_KEY_%s_PEDIA' % p['type'], PEDIA), ('TXT_KEY_%s_QUOTE' % p['type'], '"A quotation." - Author')]))


@case('TX: a generated tech entry that differs from the plan', 'TX', 'ERROR', r'TECH_HZ_WATER_CLOCKS\] <iCost> is 999; the plan says')
def _(P): tech_file(P, {'cost': 999})


@case('TX: a generated tech entry in the wrong grid cell', 'TX', 'ERROR', r'TECH_HZ_WATER_CLOCKS\] <iGridX> is 1; the plan says')
def _(P): tech_file(P, {'x': 1})


@case('TX: a generated tech file that lacks technologies of the plan', 'TX', 'ERROR', r'140 technologies of the plan have no entry')
def _(P): tech_file(P)


@case('TX: a tech entry with an unknown prerequisite technology', 'TX', 'ERROR', r'unknown tech TECH_NOSUCH in <OrPreReqs/PrereqTech>')
def _(P): tech_file(P, {'or': 'TECH_NOSUCH'})


@case('TX: a tech entry with a misspelt tag', 'TX', 'ERROR', r'tag path <iHapiness> is not used by any live TechInfo')
def _(P): tech_file(P, extra='\t\t\t<iHapiness>1</iHapiness>\n')


@case('TX: a tech entry without a tag the engine needs in practice', 'TX', 'ERROR', r'missing <Advisor> \(ENGINE_FACTS_R7_TECH \(c\)')
def _(P):
    tech_file(P)
    sub(os.path.join(P['root'], 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml'), '\t\t\t<Advisor>ADVISOR_SCIENCE</Advisor>\n', '')


@case('TX: a technology that is not in the plan', 'TX', 'ERROR', r'TECH_HZ_SELFTEST_EXTRA\] technology is not in the round-7 plan')
def _(P):
    tech_file(P, {'t': 'TECH_HZ_SELFTEST_EXTRA'})
    w(os.path.join(P['root'], 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TX_CIV4GameText.xml'),
      text_xml([('TXT_KEY_TECH_HZ_SELFTEST_EXTRA', 'Selftest Extra Technology'), ('TXT_KEY_TECH_HZ_SELFTEST_EXTRA_PEDIA', PEDIA),
                ('TXT_KEY_TECH_HZ_SELFTEST_EXTRA_QUOTE', '"A quotation." - Author')]))


# ------------------------------------------------------------------------------------------ the valid story batch
HOOK_SCRIPT = '''# -*- coding: utf-8 -*-
"""Scratch stand-in for staging/TX/_work/apply_core_patch_tx.py (selftest): adds the pacer wrapper."""
import os, sys
args = sys.argv[1:]
root = args[args.index('--root') + 1] if '--root' in args else None
if args[:1] == ['apply'] and root:
    p = os.path.join(root, 'Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py')
    open(p, 'a').write('\\n\\ndef hzTapestryStoryTurn(argsList):\\n\\treturn True\\n')
'''
BLANK_BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'


def story_xml(b, nn, name, tech, obsolete, extra_trigger='', choice2=''):
    t = 'EVENTTRIGGER_HZ_%s_E%02d_%s' % (b, nn, name)
    ev = 'EVENT_HZ_%s_E%02d_%s' % (b, nn, name)
    trig = ['\t\t<EventTriggerInfo>', '\t\t\t<Type>%s</Type>' % t,
            '\t\t\t<WorldNewsTexts>', '\t\t\t\t<Text>TXT_KEY_%s</Text>' % t, '\t\t\t</WorldNewsTexts>',
            '\t\t\t<TriggerTexts>', '\t\t\t\t<TriggerText>', '\t\t\t\t\t<Text>TXT_KEY_EVENT_TRIGGER_HZ_%s_E%02d_%s_1</Text>' % (b, nn, name),
            '\t\t\t\t\t<Era>NONE</Era>', '\t\t\t\t</TriggerText>', '\t\t\t</TriggerTexts>',
            '\t\t\t<EventArt>Art/Event_Images/Horizons/hz_%s_%s.dds</EventArt>' % (b.lower(), name.lower()),
            '\t\t\t<bShowPlot>0</bShowPlot>', '\t\t\t<iPercentGamesActive>100</iPercentGamesActive>', '\t\t\t<iWeight>-1</iWeight>',
            '\t\t\t<iMinPopulation>4</iMinPopulation>',
            '\t\t\t<Events>'] + ['\t\t\t\t<Event>%s_%d</Event>' % (ev, i) for i in (1, 2, 3)] + ['\t\t\t</Events>',
            '\t\t\t<AndPreReqs>', '\t\t\t\t<PrereqTech>%s</PrereqTech>' % tech, '\t\t\t</AndPreReqs>']
    if obsolete:
        trig += ['\t\t\t<ObsoleteTechs>', '\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % obsolete, '\t\t\t</ObsoleteTechs>']
    trig += ['\t\t\t<bPickCity>1</bPickCity>']
    if extra_trigger:
        trig.append(extra_trigger)
    trig += ['\t\t\t<PythonCanDo>hzTapestryStoryTurn</PythonCanDo>', '\t\t</EventTriggerInfo>']
    evs = []
    for i, body in ((1, '\t\t\t<iCulture>50</iCulture>'), (2, choice2 or '\t\t\t<iHappy>1</iHappy>'), (3, '')):
        evs += ['\t\t<EventInfo>', '\t\t\t<Type>%s_%d</Type>' % (ev, i), '\t\t\t<Description>TXT_KEY_%s_%d</Description>' % (ev, i),
                '\t\t\t<bPickCity>1</bPickCity>'] + ([body] if body else []) + ['\t\t\t<Button>%s</Button>' % BLANK_BUTTON,
                '\t\t\t<iAIValue>1</iAIValue>', '\t\t</EventInfo>']
    texts = [('TXT_KEY_' + t, 'News of the story %s.' % name.title()), ('TXT_KEY_EVENT_TRIGGER_HZ_%s_E%02d_%s_1' % (b, nn, name), 'A story is told.')]
    texts += [('TXT_KEY_%s_%d' % (ev, i), 'Choice %d of %s.' % (i, name.title().replace('_', ' '))) for i in (1, 2, 3)]
    return '\n'.join(trig), '\n'.join(evs), texts


def make_stories(stg, with_hook=True):
    b = 'ZA'
    plan = hz_r7.load_plan()[0]
    root = os.path.join(stg, b)
    P = {'root': root, 'trig': os.path.join(root, 'Modules', 'Horizons', 'Horizons_ZA_CIV4EventTriggerInfos.xml'),
         'ev': os.path.join(root, 'Modules', 'Horizons', 'Horizons_ZA_CIV4EventInfos.xml'),
         'text': os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_ZA_CIV4GameText.xml'),
         'art': os.path.join(root, 'art_ZA.tsv'), 'stories': []}
    trigs, evs, texts, art = [], [], [], ['\t'.join(('id', 'kind', 'subject', 'brief'))]
    for th in hz_r7.STORY_BATCHES[b]:
        techs = [t for t in plan.values() if t['thread'] == th]
        for k in range(3):
            tech = techs[(k * (len(techs) - 1)) // 2]
            nn = hz_r7.ERAS.index(tech['era'])
            name = 'SELFTEST_%s_%d' % (th, k + 1)
            obs = hz_r7.GATEWAYS[nn + 2] if nn + 2 < len(hz_r7.GATEWAYS) else None
            tx, ex, tt = story_xml(b, nn, name, tech['type'], obs)
            trigs.append(tx)
            evs.append(ex)
            texts += tt
            art.append('\t'.join(('hz_za_' + name.lower(), 'event', 'A test story', 'A single scene with two figures and one object in the '
                                  'foreground, warm colours, so that it reads in a small square picture.')))
            P['stories'].append({'type': 'EVENTTRIGGER_HZ_ZA_E%02d_%s' % (nn, name), 'nn': nn, 'name': name, 'tech': tech['type'], 'thread': th, 'obs': obs})
    w(P['trig'], "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4EventTriggerInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml\">\n"
                 '\t<EventTriggerInfos>\n' + '\n'.join(trigs) + '\n\t</EventTriggerInfos>\n</Civ4EventTriggerInfos>\n')
    w(P['ev'], "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4EventInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml\">\n"
               '\t<EventInfos>\n' + '\n'.join(evs) + '\n\t</EventInfos>\n</Civ4EventInfos>\n')
    w(P['text'], text_xml(texts))
    w(P['art'], '\n'.join(art) + '\n')
    if with_hook:
        w(os.path.join(stg, 'TX', '_work', 'apply_core_patch_tx.py'), HOOK_SCRIPT)
    return P


def first_story(P, pred=lambda s: True):
    return [s for s in P['stories'] if pred(s)][0]


@case('stories: the pacer hook is not provided by batch TX (one line for the whole file)', 'ZA', 'ERROR',
      r'Python function hzTapestryStoryTurn .* it does not add this one; named by 21 entries')
def _(P): os.remove(os.path.join(os.path.dirname(P['root']), 'TX', '_work', 'apply_core_patch_tx.py'))


@case('stories: Type without the era number', 'ZA', 'ERROR', r'Type must be EVENTTRIGGER_HZ_ZA_E<nn>_<NAME>')
def _(P):
    s = first_story(P)
    w(P['trig'], rd(P['trig']).replace('<Type>%s</Type>' % s['type'], '<Type>EVENTTRIGGER_HZ_ZA_%s</Type>' % s['name']))


@case('stories: the era number in the Type is not the era of the technology', 'ZA', 'ERROR', r'the Type says era E\d\d but TECH_HZ_[A-Z_]+ is a technology of era \d\d')
def _(P):
    s = first_story(P, lambda x: x['nn'] == 1)
    for k in ('trig', 'ev', 'text'):
        w(P[k], rd(P[k]).replace('_ZA_E01_%s' % s['name'], '_ZA_E03_%s' % s['name']))
    w(P['trig'], rd(P['trig']).replace('<ObsoleteTech>%s</ObsoleteTech>\n\t\t\t</ObsoleteTechs>\n\t\t\t<bPickCity>1</bPickCity>\n\t\t\t<PythonCanDo>hzTapestryStoryTurn</PythonCanDo>\n\t\t</EventTriggerInfo>\n\t\t<EventTriggerInfo>\n\t\t\t<Type>EVENTTRIGGER_HZ_ZA_E'
                                       % s['obs'], '<ObsoleteTech>%s</ObsoleteTech>\n\t\t\t</ObsoleteTechs>\n\t\t\t<bPickCity>1</bPickCity>\n\t\t\t<PythonCanDo>hzTapestryStoryTurn</PythonCanDo>\n\t\t</EventTriggerInfo>\n\t\t<EventTriggerInfo>\n\t\t\t<Type>EVENTTRIGGER_HZ_ZA_E' % s['obs'], 1))


@case('stories: the choices are not the three of the Type', 'ZA', 'ERROR', r'<Events> must be exactly EVENT_HZ_ZA_E\d\d_SELFTEST_[A-Z]+_\d_1 .. _3')
def _(P):
    s = first_story(P)
    ev = s['type'].replace('EVENTTRIGGER_', 'EVENT_')
    sub(P['trig'], '\t\t\t\t<Event>%s_3</Event>\n' % ev, '')


@case('stories: another PythonCanDo', 'ZA', 'ERROR', r'<PythonCanDo> must be hzTapestryStoryTurn \(the pacer; found none\)')
def _(P): sub(P['trig'], '\t\t\t<PythonCanDo>hzTapestryStoryTurn</PythonCanDo>\n', '')


@case('stories: a weight other than -1', 'ZA', 'ERROR', r'<iWeight> must be -1 \(the story fires on its own turn slot; found 500\)')
def _(P): sub(P['trig'], '<iWeight>-1</iWeight>', '<iWeight>500</iWeight>')


@case('stories: recurring', 'ZA', 'ERROR', r'a story fires once per civilization: no <bRecurring>1')
def _(P): sub(P['trig'], '\t\t\t<bPickCity>1</bPickCity>\n', '\t\t\t<bPickCity>1</bPickCity>\n\t\t\t<bRecurring>0</bRecurring>\n'.replace('>0<', '>1<'))


@case('stories: two technologies', 'ZA', 'ERROR', r'a story requires exactly ONE technology \(found TECH_HZ_[A-Z_]+, TECH_WRITING\)')
def _(P):
    s = first_story(P)
    sub(P['trig'], '\t\t\t\t<PrereqTech>%s</PrereqTech>\n' % s['tech'], '\t\t\t\t<PrereqTech>%s</PrereqTech>\n\t\t\t\t<PrereqTech>TECH_WRITING</PrereqTech>\n' % s['tech'])


@case('stories: a live technology instead of a TECH_HZ_', 'ZA', 'ERROR', r'the required technology TECH_WRITING is not a TECH_HZ_\* of the round-7 plan')
def _(P):
    s = first_story(P)
    sub(P['trig'], '\t\t\t\t<PrereqTech>%s</PrereqTech>\n' % s['tech'], '\t\t\t\t<PrereqTech>TECH_WRITING</PrereqTech>\n')


@case('stories: a technology of a thread that another story batch tells', 'ZA', 'ERROR', r'TECH_HZ_OPERA belongs to thread TS, which is told by batch ZB, not ZA')
def _(P):
    s = first_story(P, lambda x: x['nn'] == 4)
    sub(P['trig'], '\t\t\t\t<PrereqTech>%s</PrereqTech>\n' % s['tech'], '\t\t\t\t<PrereqTech>TECH_HZ_OPERA</PrereqTech>\n')


@case('stories: obsolete with the wrong gateway', 'ZA', 'ERROR', r'<ObsoleteTechs> must be TECH_[A-Z]+_LIFESTYLE for a story of era \d\d \(found TECH_WRITING\)')
def _(P):
    s = first_story(P, lambda x: x['obs'])
    sub(P['trig'], '<ObsoleteTech>%s</ObsoleteTech>' % s['obs'], '<ObsoleteTech>TECH_WRITING</ObsoleteTech>')


@case('stories: never obsolete although its era is early', 'ZA', 'ERROR', r'<ObsoleteTechs> must be TECH_[A-Z]+_LIFESTYLE for a story of era \d\d \(found none\)')
def _(P):
    s = first_story(P, lambda x: x['obs'])
    sub(P['trig'], '\t\t\t<ObsoleteTechs>\n\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>\n\t\t\t</ObsoleteTechs>\n' % s['obs'], '')


@case('stories: a story of the last two eras that obsoletes', 'ZA', 'ERROR', r'<ObsoleteTechs> must be absent \(stories of the last two eras never obsolete\)')
def _(P):
    # ZA has no technology later than Nanotech in every plan; rewrite one story onto TECH_HZ_PULSAR_NAVIGATION (TC, Transhuman)
    s = first_story(P, lambda x: x['thread'] == 'TC' and x['nn'] <= 8)
    for k in ('trig', 'ev', 'text'):
        w(P[k], rd(P[k]).replace('_ZA_E%02d_%s' % (s['nn'], s['name']), '_ZA_E09_%s' % s['name']))
    sub(P['trig'], '\t\t\t\t<PrereqTech>%s</PrereqTech>\n\t\t\t</AndPreReqs>\n\t\t\t<ObsoleteTechs>\n\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % (s['tech'], s['obs']),
        '\t\t\t\t<PrereqTech>TECH_HZ_PULSAR_NAVIGATION</PrereqTech>\n\t\t\t</AndPreReqs>\n\t\t\t<ObsoleteTechs>\n\t\t\t\t<ObsoleteTech>TECH_GALACTIC_LIFESTYLE</ObsoleteTech>')


@case('stories: a choice that touches research', 'ZA', 'ERROR', r'<iTechPercent>: no choice of a story may give or take a share of research')
def _(P): sub(P['ev'], '\t\t\t<iCulture>50</iCulture>\n', '\t\t\t<iCulture>50</iCulture>\n\t\t\t<iTechPercent>5</iTechPercent>\n')


@case('stories: no choice that costs nothing', 'ZA', 'ERROR', r'no choice that costs nothing')
def _(P):
    s = first_story(P)
    ev = s['type'].replace('EVENTTRIGGER_', 'EVENT_')
    x = rd(P['ev'])
    for i in (1, 2, 3):
        x = x.replace('<Type>%s_%d</Type>\n' % (ev, i), '<Type>%s_%d</Type>\n\t\t\t<iGold>-50</iGold>\n\t\t\t<bGameSpeedScale>1</bGameSpeedScale>\n' % (ev, i))
    w(P['ev'], x)


@case('stories: a building of another round-7 batch', 'ZA', 'ERROR', r'<Building> names BUILDING_HZ_SELFTEST_GREAT_CLOCK of round-7 batch TK: a story may name LIVE types only')
def _(P):
    make_thread(os.path.dirname(P['root']))
    sub(P['trig'], '\t\t\t<iMinPopulation>4</iMinPopulation>\n', '\t\t\t<BuildingsRequired>\n\t\t\t\t<Building>BUILDING_HZ_SELFTEST_GREAT_CLOCK</Building>\n'
        '\t\t\t</BuildingsRequired>\n\t\t\t<iNumBuildings>1</iNumBuildings>\n')


@case('stories: no city picked', 'ZA', 'WARN', r'no <bPickCity>1: a story picks a city')
def _(P):
    sub(P['trig'], '\t\t\t<bPickCity>1</bPickCity>\n', '')
    s = first_story(P)
    ev = s['type'].replace('EVENTTRIGGER_', 'EVENT_')
    x = rd(P['ev'])
    for i, body in ((1, '\t\t\t<iCulture>50</iCulture>\n'), (2, '\t\t\t<iHappy>1</iHappy>\n'), (3, '')):
        x = x.replace('<Type>%s_%d</Type>\n\t\t\t<Description>TXT_KEY_%s_%d</Description>\n\t\t\t<bPickCity>1</bPickCity>\n%s' % (ev, i, ev, i, body),
                      '<Type>%s_%d</Type>\n\t\t\t<Description>TXT_KEY_%s_%d</Description>\n' % (ev, i, ev, i))
    w(P['ev'], x)


@case('stories: the picture path is not the guide\'s art id', 'ZA', 'WARN', r'<EventArt> is Art/Event_Images/Horizons/hz_za_e\d\d_selftest_[a-z]+_\d.dds; the guide\'s art id is hz_za_selftest_')
def _(P):
    s = first_story(P)
    sub(P['trig'], 'Art/Event_Images/Horizons/hz_za_%s.dds' % s['name'].lower(), 'Art/Event_Images/Horizons/hz_za_e%02d_%s.dds' % (s['nn'], s['name'].lower()))
    sub(P['art'], 'hz_za_%s\t' % s['name'].lower(), 'hz_za_e%02d_%s\t' % (s['nn'], s['name'].lower()))


@case('stories: no picture', 'ZA', 'ERROR', r'no <EventArt> \(Art/Event_Images/Horizons/hz_za_selftest_')
def _(P): rsub(P['trig'], r'\t\t\t<EventArt>[^<]*</EventArt>\n', '')


@case('stories: art table without the picture of a story', 'ZA', 'ERROR', r'no event row for story EVENTTRIGGER_HZ_ZA_E')
def _(P): rsub(P['art'], r'hz_za_selftest_[a-z]+_1\tevent[^\n]*\n', '')


@case('stories: a thread with fewer than three stories', 'ZA', 'WARN', r'thread TL \(the Loom\) has 2 stories; the guide asks for 3')
def _(P):
    s = first_story(P, lambda x: x['thread'] == 'TL')
    ev = s['type'].replace('EVENTTRIGGER_', 'EVENT_')
    rsub(P['trig'], r'\t\t<EventTriggerInfo>\n\t\t\t<Type>%s</Type>.*?</EventTriggerInfo>\n' % s['type'], '')
    for i in (1, 2, 3):
        rsub(P['ev'], r'\t\t<EventInfo>\n\t\t\t<Type>%s_%d</Type>.*?</EventInfo>\n' % (ev, i), '')
    x = rd(P['text'])
    for key in ['TXT_KEY_' + s['type'], 'TXT_KEY_EVENT_TRIGGER_HZ_ZA_E%02d_%s_1' % (s['nn'], s['name'])] + ['TXT_KEY_%s_%d' % (ev, i) for i in (1, 2, 3)]:
        x = re.sub(r'\t<TEXT>\s*<Tag>%s</Tag>.*?</TEXT>\n' % key, '', x, flags=re.S)
    w(P['text'], x)
    rsub(P['art'], r'hz_za_%s\tevent[^\n]*\n' % s['name'].lower(), '')


@case('stories: an event of the batch outside the Type pattern', 'ZA', 'ERROR', r'EVENT_HZ_ZA_SELFTEST_LOOSE\] Type must be EVENT_HZ_ZA_E<nn>_<NAME>_1 .. _3')
def _(P):
    sub(P['ev'], '\t</EventInfos>', '\t\t<EventInfo>\n\t\t\t<Type>EVENT_HZ_ZA_SELFTEST_LOOSE</Type>\n\t\t\t<Description>TXT_KEY_EVENT_HZ_ZA_SELFTEST_LOOSE</Description>\n'
        '\t\t\t<Button>%s</Button>\n\t\t\t<iAIValue>1</iAIValue>\n\t\t</EventInfo>\n\t</EventInfos>' % BLANK_BUTTON)
    sub(P['text'], '</Civ4GameText>', '\t<TEXT>\n\t\t<Tag>TXT_KEY_EVENT_HZ_ZA_SELFTEST_LOOSE</Tag>\n\t\t<English>Loose.</English>\n\t</TEXT>\n</Civ4GameText>')


# ------------------------------------------------------------------------------------------ the valid map-resource batch
def xml_of(el, depth):
    """A lxml element as indented text without namespaces (for the verbatim copy of a live block)."""
    name = el.tag.rsplit('}', 1)[-1]
    children = [c for c in el if isinstance(c.tag, str)]
    pad = '\t' * depth
    if not children:
        return '%s<%s>%s</%s>' % (pad, name, (el.text or '').strip(), name)
    return '%s<%s>\n%s\n%s</%s>' % (pad, name, '\n'.join(xml_of(c, depth + 1) for c in children), pad, name)


def live_improvement_blocks():
    """IMPROVEMENT_* -> (PropertyManipulators as text or None, ImprovementUpgrade or None) of the core file."""
    from lxml import etree
    root = etree.parse(os.path.join(os.path.dirname(HZ), 'Assets', 'XML', 'Terrain', 'CIV4ImprovementInfos.xml'),
                       etree.XMLParser(remove_comments=True)).getroot()
    out = {}
    for e in root.iter():
        if not isinstance(e.tag, str) or e.tag.rsplit('}', 1)[-1] != 'ImprovementInfo':
            continue
        d = dict((c.tag.rsplit('}', 1)[-1], c) for c in e if isinstance(c.tag, str))
        pm = d.get('PropertyManipulators')
        up = (d['ImprovementUpgrade'].text or '').strip() if 'ImprovementUpgrade' in d else None
        out[(d['Type'].text or '').strip()] = (xml_of(pm, 3) if pm is not None and len(pm) else None, up if up and up != 'NONE' else None)
    return out


BONUS_LAND = '''\t\t<BonusInfo>
\t\t\t<Type>BONUS_HZ_SELFTEST_GINSENG</Type>
\t\t\t<Description>TXT_KEY_BONUS_HZ_SELFTEST_GINSENG</Description>
\t\t\t<Civilopedia>TXT_KEY_BONUS_HZ_SELFTEST_GINSENG_PEDIA</Civilopedia>
\t\t\t<BonusClassType>BONUSCLASS_MISC</BonusClassType>
\t\t\t<ArtDefineTag>ART_DEF_BONUS_HZ_SELFTEST_GINSENG</ArtDefineTag>
\t\t\t<TechReveal>TECH_GATHERING</TechReveal>
\t\t\t<TechCityTrade>TECH_SPICE_TRADE</TechCityTrade>
\t\t\t<YieldChanges>
\t\t\t\t<iYieldChange>0</iYieldChange>
\t\t\t\t<iYieldChange>0</iYieldChange>
\t\t\t\t<iYieldChange>3</iYieldChange>
\t\t\t</YieldChanges>
\t\t\t<MapCategoryTypes>
\t\t\t\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>
\t\t\t</MapCategoryTypes>
\t\t\t<iHappiness>1</iHappiness>
\t\t\t<iPlacementOrder>9</iPlacementOrder>
\t\t\t<iConstAppearance>100</iConstAppearance>
\t\t\t<iMinAreaSize>3</iMinAreaSize>
\t\t\t<Rands>
\t\t\t\t<iRandApp1>25</iRandApp1>
\t\t\t\t<iRandApp2>25</iRandApp2>
\t\t\t\t<iRandApp3>25</iRandApp3>
\t\t\t\t<iRandApp4>25</iRandApp4>
\t\t\t</Rands>
\t\t\t<iTilesPer>44</iTilesPer>
\t\t\t<iUniqueRange>4</iUniqueRange>
\t\t\t<bHills>1</bHills>
\t\t\t<bFlatlands>1</bFlatlands>
\t\t\t<TerrainBooleans>
\t\t\t\t<TerrainBoolean>
\t\t\t\t\t<TerrainType>TERRAIN_PLAINS</TerrainType>
\t\t\t\t\t<bTerrain>1</bTerrain>
\t\t\t\t</TerrainBoolean>
\t\t\t\t<TerrainBoolean>
\t\t\t\t\t<TerrainType>TERRAIN_SCRUB</TerrainType>
\t\t\t\t\t<bTerrain>1</bTerrain>
\t\t\t\t</TerrainBoolean>
\t\t\t</TerrainBooleans>
\t\t</BonusInfo>'''
BONUS_SEA = '''\t\t<BonusInfo>
\t\t\t<Type>BONUS_HZ_SELFTEST_OYSTERS</Type>
\t\t\t<Description>TXT_KEY_BONUS_HZ_SELFTEST_OYSTERS</Description>
\t\t\t<Civilopedia>TXT_KEY_BONUS_HZ_SELFTEST_OYSTERS_PEDIA</Civilopedia>
\t\t\t<BonusClassType>BONUSCLASS_SEAFOOD</BonusClassType>
\t\t\t<ArtDefineTag>ART_DEF_BONUS_HZ_SELFTEST_OYSTERS</ArtDefineTag>
\t\t\t<TechReveal>TECH_FISHING</TechReveal>
\t\t\t<TechCityTrade>TECH_FISHING</TechCityTrade>
\t\t\t<YieldChanges>
\t\t\t\t<iYieldChange>2</iYieldChange>
\t\t\t\t<iYieldChange>0</iYieldChange>
\t\t\t\t<iYieldChange>1</iYieldChange>
\t\t\t</YieldChanges>
\t\t\t<MapCategoryTypes>
\t\t\t\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>
\t\t\t</MapCategoryTypes>
\t\t\t<iHealth>1</iHealth>
\t\t\t<iPlacementOrder>9</iPlacementOrder>
\t\t\t<iConstAppearance>500</iConstAppearance>
\t\t\t<iMinAreaSize>10</iMinAreaSize>
\t\t\t<Rands>
\t\t\t\t<iRandApp1>50</iRandApp1>
\t\t\t\t<iRandApp2>50</iRandApp2>
\t\t\t\t<iRandApp3>50</iRandApp3>
\t\t\t\t<iRandApp4>50</iRandApp4>
\t\t\t</Rands>
\t\t\t<iTilesPer>128</iTilesPer>
\t\t\t<iUniqueRange>3</iUniqueRange>
\t\t\t<TerrainBooleans>
\t\t\t\t<TerrainBoolean>
\t\t\t\t\t<TerrainType>TERRAIN_COAST</TerrainType>
\t\t\t\t\t<bTerrain>1</bTerrain>
\t\t\t\t</TerrainBoolean>
\t\t\t\t<TerrainBoolean>
\t\t\t\t\t<TerrainType>TERRAIN_COAST_POLAR</TerrainType>
\t\t\t\t\t<bTerrain>1</bTerrain>
\t\t\t\t</TerrainBoolean>
\t\t\t\t<TerrainBoolean>
\t\t\t\t\t<TerrainType>TERRAIN_COAST_TROPICAL</TerrainType>
\t\t\t\t\t<bTerrain>1</bTerrain>
\t\t\t\t</TerrainBoolean>
\t\t\t</TerrainBooleans>
\t\t</BonusInfo>'''
ART_BONUS = '''\t\t<BonusArtInfo>
\t\t\t<Type>ART_DEF_BONUS_HZ_SELFTEST_%(N)s</Type>
\t\t\t<fScale>1.0</fScale>
\t\t\t<fInterfaceScale>1.0</fInterfaceScale>
\t\t\t<NIF>%(nif)s</NIF>
\t\t\t<KFM/>
\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_bonus_selftest_%(n)s.dds</Button>
\t\t\t<FontButtonIndex>%(idx)s</FontButtonIndex>
\t\t</BonusArtInfo>'''
STRUCT = ('\t\t\t\t<BonusTypeStruct>\n\t\t\t\t\t<BonusType>%s</BonusType>\n\t\t\t\t\t<bBonusMakesValid>1</bBonusMakesValid>\n'
          '\t\t\t\t\t<bBonusTrade>1</bBonusTrade>\n\t\t\t\t\t<YieldChanges>\n\t\t\t\t\t\t<iYieldChange>0</iYieldChange>\n'
          '\t\t\t\t\t\t<iYieldChange>0</iYieldChange>\n\t\t\t\t\t\t<iYieldChange>2</iYieldChange>\n\t\t\t\t\t</YieldChanges>\n\t\t\t\t</BonusTypeStruct>')


def imp_merge(imp, bonus, blocks, pm='live'):
    lines = ['\t\t<ImprovementInfo>', '\t\t\t<Type>%s</Type>' % imp, '\t\t\t<BonusTypeStructs>', STRUCT % bonus, '\t\t\t</BonusTypeStructs>']
    block = blocks[imp][0] if pm == 'live' else pm
    if block:
        lines.append(block)
    lines.append('\t\t</ImprovementInfo>')
    return '\n'.join(lines)


def make_resources(stg):
    root = os.path.join(stg, 'TR')
    P = {'root': root, 'bon': os.path.join(root, 'Modules', 'Horizons', 'Horizons_TR_CIV4BonusInfos.xml'),
         'artdef': os.path.join(root, 'Modules', 'Horizons', 'Horizons_TR_CIV4ArtDefines_Bonus.xml'),
         'imp': os.path.join(root, 'Modules', 'Horizons', 'Horizons_TR_CIV4ImprovementInfos.xml'),
         'text': os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TR_CIV4GameText.xml'),
         'art': os.path.join(root, 'art_TR.tsv')}
    blocks = live_improvement_blocks()
    P['blocks'] = blocks
    w(P['bon'], "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4BonusInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml\">\n\t<BonusInfos>\n"
                + BONUS_LAND + '\n' + BONUS_SEA + '\n\t</BonusInfos>\n</Civ4BonusInfos>\n')
    w(P['artdef'], '<?xml version="1.0"?>\n<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
                   'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">\n\t<BonusArtInfos>\n'
                   + ART_BONUS % {'N': 'GINSENG', 'n': 'ginseng', 'nif': 'Art/Terrain/Resources/Corn/Corn.nif', 'idx': 233} + '\n'
                   + ART_BONUS % {'N': 'OYSTERS', 'n': 'oysters', 'nif': 'Art/Terrain/Resources/Corn/Corn.nif', 'idx': 234}
                   + '\n\t</BonusArtInfos>\n</Civ4ArtDefines>\n')
    chain, imp = [], 'IMPROVEMENT_PLANT_GATHERING_CAMP'
    while imp:
        chain.append(imp)
        imp = blocks[imp][1]
    P['chain'] = chain
    entries = [imp_merge(i, 'BONUS_HZ_SELFTEST_GINSENG', blocks) for i in chain] + [imp_merge('IMPROVEMENT_FISHING_BOATS', 'BONUS_HZ_SELFTEST_OYSTERS', blocks)]
    w(P['imp'], "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4ImprovementInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml\">\n\t<ImprovementInfos>\n"
                + '\n'.join(entries) + '\n\t</ImprovementInfos>\n</Civ4ImprovementInfos>\n')
    w(P['text'], text_xml([('TXT_KEY_BONUS_HZ_SELFTEST_GINSENG', 'Selftest Ginseng'), ('TXT_KEY_BONUS_HZ_SELFTEST_GINSENG_PEDIA', PEDIA),
                           ('TXT_KEY_BONUS_HZ_SELFTEST_OYSTERS', 'Selftest Oysters'), ('TXT_KEY_BONUS_HZ_SELFTEST_OYSTERS_PEDIA', PEDIA)]))
    brief = 'A compact clump at the centre of the plot, in two or three clear colours, so that it reads at forty-eight pixels.'
    w(P['art'], '\n'.join(['\t'.join(('id', 'kind', 'subject', 'brief')), '\t'.join(('hz_bonus_selftest_ginseng', 'icon', 'Ginseng', brief)),
                           '\t'.join(('hz_bonus_selftest_oysters', 'icon', 'Oysters', brief))]) + '\n')
    return P


@case('map resource: a class with spacing (T1)', 'TR', 'ERROR', r'BONUSCLASS_LUXURY keeps 2 plots .* gets 0 copies')
def _(P): sub(P['bon'], '<BonusClassType>BONUSCLASS_MISC</BonusClassType>', '<BonusClassType>BONUSCLASS_LUXURY</BonusClassType>')


@case('map resource: a class that is not for map resources', 'TR', 'ERROR', r'BONUSCLASS_MANUFACTURED is not a class for map resources')
def _(P): sub(P['bon'], '<BonusClassType>BONUSCLASS_MISC</BonusClassType>', '<BonusClassType>BONUSCLASS_MANUFACTURED</BonusClassType>')


@case('map resource: no class (T6)', 'TR', 'ERROR', r'missing <BonusClassType>: the AI indexes an array with it')
def _(P): sub(P['bon'], '\t\t\t<BonusClassType>BONUSCLASS_MISC</BonusClassType>\n', '')


@case('map resource: placement order beyond 15 (T7)', 'TR', 'ERROR', r'<iPlacementOrder> must be 0..15 \(found 16\)')
def _(P): sub(P['bon'], '<iPlacementOrder>9</iPlacementOrder>', '<iPlacementOrder>16</iPlacementOrder>')


@case('map resource: no placement order', 'TR', 'ERROR', r'<iPlacementOrder> must be 0..15 \(found None\)')
def _(P): sub(P['bon'], '\t\t\t<iPlacementOrder>9</iPlacementOrder>\n', '')


@case('map resource: an early placement order', 'TR', 'WARN', r'<iPlacementOrder> 4; 9 is the tested value')
def _(P): sub(P['bon'], '<iPlacementOrder>9</iPlacementOrder>', '<iPlacementOrder>4</iPlacementOrder>')


@case('map resource: iConstAppearance 0', 'TR', 'ERROR', r'<iConstAppearance> must be above 0')
def _(P): sub(P['bon'], '<iConstAppearance>100</iConstAppearance>', '<iConstAppearance>0</iConstAppearance>')


@case('map resource: bNormalize (T3)', 'TR', 'ERROR', r'<bNormalize>1: start normalisation takes the LAST fitting map resource')
def _(P): sub(P['bon'], '\t\t\t<bHills>1</bHills>\n', '\t\t\t<bHills>1</bHills>\n\t\t\t<bNormalize>1</bNormalize>\n')


@case('map resource: no MAPCATEGORY_EARTH', 'TR', 'ERROR', r'<MapCategoryTypes> must be exactly MAPCATEGORY_EARTH \(found none\)')
def _(P): sub(P['bon'], '\t\t\t<MapCategoryTypes>\n\t\t\t\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>\n\t\t\t</MapCategoryTypes>\n', '')


@case('map resource: no terrain rule', 'TR', 'ERROR', r'BONUS_HZ_SELFTEST_GINSENG\] no terrain rule')
def _(P): rsub(P['bon'], r'(BONUS_HZ_SELFTEST_GINSENG.*?)\t\t\t<TerrainBooleans>.*?</TerrainBooleans>\n', r'\1')


@case('map resource: a feature rule without feature terrains', 'TR', 'ERROR', r'<FeatureBooleans> without <FeatureTerrainBooleans>')
def _(P): sub(P['bon'], '\t\t\t<bHills>1</bHills>\n', '\t\t\t<bHills>1</bHills>\n\t\t\t<FeatureBooleans>\n\t\t\t\t<FeatureBoolean>\n'
              '\t\t\t\t\t<FeatureType>FEATURE_JUNGLE</FeatureType>\n\t\t\t\t\t<bFeature>1</bFeature>\n\t\t\t\t</FeatureBoolean>\n\t\t\t</FeatureBooleans>\n')


@case('map resource: a terrain that is not on Earth', 'TR', 'ERROR', r'TERRAIN_LUNAR_[A-Z_]+ is not an Earth terrain')
def _(P):
    lunar = sorted(t for t in REFS['types'] if t.startswith('TERRAIN_LUNAR_'))[0]
    sub(P['bon'], '<TerrainType>TERRAIN_SCRUB</TerrainType>', '<TerrainType>%s</TerrainType>' % lunar)


@case('map resource: an unknown terrain', 'TR', 'ERROR', r'unknown terrain TERRAIN_NOSUCH')
def _(P): sub(P['bon'], '<TerrainType>TERRAIN_SCRUB</TerrainType>', '<TerrainType>TERRAIN_NOSUCH</TerrainType>')


@case('map resource: land without a relief flag', 'TR', 'ERROR', r'a land resource needs bHills, bFlatlands or bPeaks')
def _(P): sub(P['bon'], '\t\t\t<bHills>1</bHills>\n\t\t\t<bFlatlands>1</bFlatlands>\n', '')


@case('map resource: sea terrains without the plain ones (T8)', 'TR', 'ERROR', r'water terrains without TERRAIN_COAST / TERRAIN_OCEAN')
def _(P): sub(P['bon'], '\t\t\t\t<TerrainBoolean>\n\t\t\t\t\t<TerrainType>TERRAIN_COAST</TerrainType>\n\t\t\t\t\t<bTerrain>1</bTerrain>\n\t\t\t\t</TerrainBoolean>\n', '')


@case('map resource: only the plain sea terrains (T8)', 'TR', 'WARN', r'only the plain water terrains are listed')
def _(P):
    for v in ('TERRAIN_COAST_POLAR', 'TERRAIN_COAST_TROPICAL'):
        sub(P['bon'], '\t\t\t\t<TerrainBoolean>\n\t\t\t\t\t<TerrainType>%s</TerrainType>\n\t\t\t\t\t<bTerrain>1</bTerrain>\n\t\t\t\t</TerrainBoolean>\n' % v, '')


@case('map resource: iMaxLatitude on land (T2)', 'TR', 'WARN', r'<iMaxLatitude> on a land resource')
def _(P): sub(P['bon'], '\t\t\t<bHills>1</bHills>\n', '\t\t\t<iMaxLatitude>4</iMaxLatitude>\n\t\t\t<bHills>1</bHills>\n')


@case('map resource: a latitude in degrees (T2)', 'TR', 'WARN', r'<iMinLatitude> 60: the installed scale runs from 0 \(equator\) to about 14')
def _(P): sub(P['bon'], '\t\t\t<bHills>1</bHills>\n', '\t\t\t<iMinLatitude>60</iMinLatitude>\n\t\t\t<bHills>1</bHills>\n')


@case('map resource: two plot yields', 'TR', 'ERROR', r'<YieldChanges> needs exactly three whole numbers')
def _(P): sub(P['bon'], '\t\t\t\t<iYieldChange>3</iYieldChange>\n', '')


@case('map resource: rich plot yields', 'TR', 'WARN', r'plot yields sum to 9')
def _(P): sub(P['bon'], '<iYieldChange>3</iYieldChange>', '<iYieldChange>9</iYieldChange>')


@case('map resource: +2 happiness in every city (T11)', 'TR', 'WARN', r'<iHappiness> 2: it counts once in EVERY city with access')
def _(P): sub(P['bon'], '<iHappiness>1</iHappiness>', '<iHappiness>2</iHappiness>')


@case('map resource: text key not by the naming rule', 'TR', 'ERROR', r'<Description> is TXT_KEY_BONUS_SELFTEST_GINSENG; the naming rule needs TXT_KEY_BONUS_HZ_SELFTEST_GINSENG')
def _(P):
    sub(P['bon'], '<Description>TXT_KEY_BONUS_HZ_SELFTEST_GINSENG</Description>', '<Description>TXT_KEY_BONUS_SELFTEST_GINSENG</Description>')
    sub(P['text'], '<Tag>TXT_KEY_BONUS_HZ_SELFTEST_GINSENG</Tag>', '<Tag>TXT_KEY_BONUS_SELFTEST_GINSENG</Tag>')


@case('map resource: no art define in the run (T4: crash at start)', 'TR', 'ERROR', r'art define ART_DEF_BONUS_HZ_SELFTEST_GINSENG is not in a \*_CIV4ArtDefines_Bonus.xml of this run')
def _(P): rsub(P['artdef'], r'\t\t<BonusArtInfo>\n\t\t\t<Type>ART_DEF_BONUS_HZ_SELFTEST_GINSENG</Type>.*?</BonusArtInfo>\n', '')


@case('map resource: glyph index beyond the grid', 'TR', 'ERROR', r'<FontButtonIndex> 300 lies beyond the glyph grid')
def _(P): sub(P['artdef'], '<FontButtonIndex>233</FontButtonIndex>', '<FontButtonIndex>300</FontButtonIndex>')


@case('map resource: the model is not staged yet', 'TR', 'WARN', r'model not staged yet: Art/Terrain/Horizons/hz_bonus_ginseng/hz_bonus_ginseng.nif')
def _(P): sub(P['artdef'], 'Art/Terrain/Resources/Corn/Corn.nif', 'Art/Terrain/Horizons/hz_bonus_ginseng/hz_bonus_ginseng.nif')


@case('map resource: a model path that exists nowhere', 'TR', 'ERROR', r'art file not found for <NIF>: Art/Terrain/Resources/Nosuch/nosuch.nif')
def _(P): sub(P['artdef'], 'Art/Terrain/Resources/Corn/Corn.nif', 'Art/Terrain/Resources/Nosuch/nosuch.nif')


@case('map resource: the button is not where the painted icon goes', 'TR', 'WARN', r'<Button> is Art/Interface/Buttons/Horizons/hz_bn_ginseng.dds; the painted icon goes to Art/Interface/Buttons/Horizons/hz_bonus_selftest_ginseng.dds')
def _(P): sub(P['artdef'], 'Art/Interface/Buttons/Horizons/hz_bonus_selftest_ginseng.dds', 'Art/Interface/Buttons/Horizons/hz_bn_ginseng.dds')


@case('map resource: the art-define file breaks the schema (the game refuses the whole file)', 'TR', 'ERROR', r'schema \(Caveman2Cosmos.xsd\)')
def _(P): sub(P['artdef'], '\t\t\t<fScale>1.0</fScale>\n', '\t\t\t<fScale>1.0</fScale>\n\t\t\t<bShadowCastor>1</bShadowCastor>\n')


@case('map resource: art table without its icon', 'TR', 'ERROR', r'hz_bonus_selftest_oysters\] no icon row for bonus BONUS_HZ_SELFTEST_OYSTERS')
def _(P): rsub(P['art'], r'hz_bonus_selftest_oysters\t[^\n]*\n', '')


@case('improvement merge: a tag besides the three allowed', 'TR', 'ERROR', r'<iPillageGold> in a merge entry for a live improvement: a restated tag REPLACES the live value')
def _(P): sub(P['imp'], '\t\t\t<Type>IMPROVEMENT_FISHING_BOATS</Type>\n', '\t\t\t<Type>IMPROVEMENT_FISHING_BOATS</Type>\n\t\t\t<iPillageGold>9</iPillageGold>\n')


@case('improvement merge: the live PropertyManipulators not restated (T5)', 'TR', 'ERROR', r'IMPROVEMENT_PLANTATION\] the live improvement has <PropertyManipulators> and the merge entry does not restate them')
def _(P): w(P['imp'], rd(P['imp']).replace(P['blocks']['IMPROVEMENT_PLANTATION'][0] + '\n', ''))


@case('improvement merge: the restated PropertyManipulators differ (T5)', 'TR', 'ERROR', r'IMPROVEMENT_PLANTATION\] the restated <PropertyManipulators> differ from the live block')
def _(P):
    blk = P['blocks']['IMPROVEMENT_PLANTATION'][0]
    m = re.search(r'<iAmountPerTurn>(-?\d+)</iAmountPerTurn>', blk)
    w(P['imp'], rd(P['imp']).replace(blk, blk.replace(m.group(0), '<iAmountPerTurn>%d</iAmountPerTurn>' % (int(m.group(1)) + 1), 1)))


@case('improvement merge: PropertyManipulators where the live improvement has none', 'TR', 'ERROR', r'IMPROVEMENT_FISHING_BOATS\] the live improvement has no <PropertyManipulators>; the merge entry would add some')
def _(P):
    s = rd(P['imp'])
    i = s.index('<Type>IMPROVEMENT_FISHING_BOATS</Type>')
    j = s.index('\t\t</ImprovementInfo>', i)
    w(P['imp'], s[:j] + P['blocks']['IMPROVEMENT_PLANTATION'][0] + '\n' + s[j:])


@case('improvement merge: a live resource restated', 'TR', 'ERROR', r'BONUS_FISH is not a new resource of this batch')
def _(P): sub(P['imp'], '<BonusType>BONUS_HZ_SELFTEST_OYSTERS</BonusType>', '<BonusType>BONUS_FISH</BonusType>')


@case('improvement merge: for an improvement that is not live', 'TR', 'ERROR', r'Type must start with IMPROVEMENT_HZ_')
def _(P): sub(P['imp'], '<Type>IMPROVEMENT_FISHING_BOATS</Type>', '<Type>IMPROVEMENT_NOSUCH_BOATS</Type>')


@case('improvement merge: a later stage of the chain does not trade the resource', 'TR', 'WARN', r'grows into IMPROVEMENT_VERTICAL_FARM, which does not trade BONUS_HZ_SELFTEST_GINSENG')
def _(P): rsub(P['imp'], r'\t\t<ImprovementInfo>\n\t\t\t<Type>IMPROVEMENT_VERTICAL_FARM</Type>.*?</ImprovementInfo>\n', '')


@case('improvement merge: iDiscoverRand', 'TR', 'WARN', r'BONUS_HZ_SELFTEST_OYSTERS: <iDiscoverRand> lets every such improvement without a resource roll for it')
def _(P): sub(P['imp'], '<BonusType>BONUS_HZ_SELFTEST_OYSTERS</BonusType>\n\t\t\t\t\t<bBonusMakesValid>1</bBonusMakesValid>\n\t\t\t\t\t<bBonusTrade>1</bBonusTrade>\n',
              '<BonusType>BONUS_HZ_SELFTEST_OYSTERS</BonusType>\n\t\t\t\t\t<bBonusMakesValid>1</bBonusMakesValid>\n\t\t\t\t\t<bBonusTrade>1</bBonusTrade>\n\t\t\t\t\t<iDiscoverRand>5000</iDiscoverRand>\n')


@case('improvement merge: a resource that no improvement trades', 'TR', 'WARN', r'BONUS_HZ_SELFTEST_OYSTERS\] no improvement trades it')
def _(P): rsub(P['imp'], r'\t\t<ImprovementInfo>\n\t\t\t<Type>IMPROVEMENT_FISHING_BOATS</Type>.*?</ImprovementInfo>\n', '')


@case('map resource: a merge entry for a LIVE bonus is still refused', 'TR', 'ERROR', r'BONUS_FISH\] Type already exists in the mod')
def _(P): sub(P['bon'], '\t</BonusInfos>', '\t\t<BonusInfo>\n\t\t\t<Type>BONUS_FISH</Type>\n\t\t\t<iHealth>2</iHealth>\n\t\t</BonusInfo>\n\t</BonusInfos>')


MAKERS = {'TK': make_thread, 'TV': make_civics, 'ZA': make_stories, 'TR': make_resources}


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    only = None
    if '--only' in argv:
        only = argv[argv.index('--only') + 1].split(',')
        args = [a for a in args if a not in argv[argv.index('--only') + 1:argv.index('--only') + 2]]
    if '--jobs' in argv:
        args = [a for a in args if a not in argv[argv.index('--jobs') + 1:argv.index('--jobs') + 2]]
    if '--list' in argv:
        for name, batch, level, expect, fn in CASES:
            print('%-3s %-5s %s' % (batch, level, name))
        return 0
    work = args[0] if args else os.path.join(tempfile.gettempdir(), 'hz_r7_selftest')
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work)
    # ---- the valid batches
    ok = True
    for b in ('TK', 'TV', 'ZA', 'TR'):
        base = os.path.join(work, 'base_' + b, 'staging')
        MAKERS[b](base)
        # the same valid batch must validate cleanly however its path is written (2026-11-14: a batch's own
        # gp_names / hints table was taken for another batch's when the path was relative)
        for how in ('absolute', 'relative', 'dot'):
            rc, out = validate(base, b, how=how)
            e, wn = counts(out)
            print('valid %s batch (%s path): exit %d, %s errors, %s warnings' % (b, how, rc, e, wn))
            if e != 0 or wn != 0:
                ok = False
                print(out)
    if not ok:
        print('selftest: the valid fixtures do not validate cleanly - nothing else was run')
        return 1
    missed = 0
    n = 0
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 1
    todo = [i for i, c in enumerate(CASES) if not only or any(o.lower() in c[0].lower() for o in only)]

    def one(i):
        # every case has its own scratch staging folder, so cases may run side by side
        name, batch, level, expect, fn = CASES[i]
        stg = os.path.join(work, 'c%03d' % i, 'staging')
        P = MAKERS[batch](stg) if batch in MAKERS else {'root': os.path.join(stg, batch)}
        fn(P)
        return validate(stg, batch, P.get('r7dir'), weave=P.get('weave', False))

    pool = ThreadPoolExecutor(max_workers=max(1, jobs))
    futures = dict((i, pool.submit(one, i)) for i in todo)
    for i in todo:
        name, batch, level, expect, fn = CASES[i]
        n += 1
        rc, out = futures[i].result()
        if level == 'NOTE':
            hit = re.search(expect, out)
        else:
            hit = re.search(r'%s\s+(\[[^\n]*)?[^\n]*%s' % (level, expect), out) if '\\n' not in expect else re.search(expect, out)
            if not hit:
                hit = re.search(expect, out) and re.search(r'^\s+%s ' % level, out, re.M)
        line = ''
        if hit:
            for l in out.splitlines():
                if re.search(expect.split('\\n')[-1].strip() if '\\n' in expect else expect, l):
                    line = l.strip()
                    break
        print('%s  %-5s %-78s | %s' % ('ok    ' if hit else 'MISSED', level, name, line[:230] if hit else 'expected /%s/' % expect))
        if not hit:
            missed += 1
            print('------ output of the missed case\n' + out + '\n------')
        elif 'Traceback' in out:
            missed += 1
            print('------ the validator crashed\n' + out + '\n------')
        if '--keep' not in argv:
            shutil.rmtree(os.path.join(work, 'c%03d' % i), ignore_errors=True)
        sys.stdout.flush()
    pool.shutdown()
    print('%d cases, %d missed' % (n, missed))
    if '--keep' not in argv:
        shutil.rmtree(work, ignore_errors=True)
    return 1 if missed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
