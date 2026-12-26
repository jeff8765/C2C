# -*- coding: utf-8 -*-
"""Self-test of tools\\rehome_apply.py in a sandbox.

    python tools\\rehome_selftest.py [work folder] [--keep] [--show]

A scratch copy of the staged batches HN, AO, OP and AY (and the XML of OH and RS, which OP refers to) and of the plan
files, with a scratch rehome_accepted.tsv:
five live buildings, one live unit and two live bonuses that may move (one bonus with both of its technologies, one
with the trade technology only), two buildings and one bonus of the pack itself, and ten rows that must be refused.
Then:

    check          writes nothing, names every row with its mode or the reason it is refused
    apply          three merge files in the scratch TX, the marked lines in the three own files, the ledger
    validate       the scratch TX, HN, AO and OP: 0 errors (one warning per re-homed own building: it keeps its iCost)
    apply again    0 file changes, the tree is identical
    damage         damaged merge entries (buildings and bonuses) are caught by the validator
    revert         every file is byte-identical to the copy taken before, nothing is left behind

Nothing of the real staging folder or of content\\r7 is touched: HZ_STAGING and HZ_R7_DIR point every tool at the
copies (default work folder: %TEMP%\\hz_rehome_selftest, deleted at the end unless --keep).
The rows name live Types with the technology they have today and technologies of the final plan (2026-11-14): if the
game or the plan changes, the rows must follow.
Prints one line per check, ok or FAILED; --show also prints the tools' output.  Exit code 1 if a check failed.
"""
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
APPLY = os.path.join(HERE, 'rehome_apply.py')
VALIDATE = os.path.join(HERE, 'hz_validate.py')
PLAN_FILES = ('TECH_PLAN_R7.tsv', 'TECH_PLAN_R7_draft.tsv', 'TECH_RENAMES_R7.tsv', 'tech_graph.tsv', 'cost_columns.tsv',
              'CIVICS_PLAN_R7.tsv', 'names_existing_r7.tsv')
BATCHES = ('HN', 'AO', 'OP', 'AY')
LIGHT = ('OH', 'RS')        # only their XML is copied: OP names buildings of OH and a bonus of RS
#        type, kind, old_tech, new_tech, why, expected: 'merge' | 'own' | text of the refusal
ROWS = [
    ('BUILDING_WATERCLOCK', 'building', 'TECH_WATERWHEELS', 'TECH_HZ_WATER_CLOCKS', 'SAFE-EARLIER', 'merge'),
    ('BUILDING_OPERA_HOUSE', 'building', 'TECH_REALISM', 'TECH_HZ_OPERA', 'SAFE-EARLIER', 'merge'),
    ('BUILDING_ATOMIC_CLOCK', 'building', 'TECH_MODERN_PHYSICS', 'TECH_HZ_ATOMIC_TIMEKEEPING', 'SAFE-LATER (nothing stranded)', 'merge'),
    ('BUILDING_DYE_MAKER', 'building', 'TECH_NATURAL_PIGMENTS', 'TECH_HZ_DYEING', 'RISKY, accepted for the test', 'merge'),
    ('BUILDING_SKYHOOK', 'building', 'TECH_HYPERSONIC_FLIGHT', 'TECH_HZ_SPACE_TETHERS', 'SAFE-LATER (nothing stranded)', 'merge'),
    ('BUILDING_HZ_WORLD_WIDE_WEB', 'building', 'TECH_KNOWLEDGE_MANAGEMENT', 'TECH_HZ_HYPERTEXT', 'SAFE-EARLIER', 'own'),
    ('BUILDING_HZ_SAILBEAM_ARRAY', 'building', 'TECH_SOLAR_ORDNANCE', 'TECH_HZ_BEAMED_PROPULSION', 'SAFE-EARLIER', 'own'),
    ('UNIT_COG', 'unit', 'TECH_RUDDER', 'TECH_HZ_LATEEN_SAIL', 'SAFE-EARLIER', 'merge'),
    # bonuses: both technologies of a map resource, the trade technology only of a manufactured one, a bonus of the pack
    ('BONUS_BAUXITE_ORE', 'bonus-reveal', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING', 'SAFE-EARLIER', 'merge'),
    ('BONUS_BAUXITE_ORE', 'bonus-trade', 'TECH_INDUSTRIALISM', 'TECH_HZ_ALUMINUM_SMELTING', 'as the reveal row', 'merge'),
    ('BONUS_VULCANIZED_RUBBER', 'bonus-trade', 'TECH_REFINING', 'TECH_HZ_VULCANIZATION', 'SAFE-SAME', 'merge'),
    ('BONUS_HZ_BEAMED_POWER', 'bonus-reveal', 'TECH_WIRELESS_ELECTRICITY', 'TECH_HZ_ORBITAL_SOLAR_POWER', 'SAFE-EARLIER', 'own'),
    ('BONUS_HZ_BEAMED_POWER', 'bonus-trade', 'TECH_WIRELESS_ELECTRICITY', 'TECH_HZ_ORBITAL_SOLAR_POWER', 'as the reveal row', 'own'),
    # rows that must be refused
    ('UNIT_CARAVEL', 'unit', 'TECH_COMPASS', 'TECH_HZ_FULL_RIGGED_SHIPS', 'named in Python', r'FORBIDDEN \(the mod\'s Python names it'),
    ('BUILDING_PALACE', 'building', '', 'TECH_HZ_CITIZENSHIP', 'palace', r'FORBIDDEN \(.*palace / capital'),
    ('BUILDING_CHRISTIAN_TEMPLE', 'building', '', 'TECH_HZ_MONASTICISM', 'religious', r'FORBIDDEN \(.*it is religious'),
    ('BUILDING_NOSUCH', 'building', 'TECH_WRITING', 'TECH_HZ_THE_CODEX', 'unknown', r'not a building of the installed game'),
    ('BUILDING_JAZZ_CLUB', 'building', 'TECH_RADIO', 'TECH_HZ_JAZZ', 'wrong old tech', r'old_tech is TECH_RADIO but its present PrereqTech is TECH_ELECTRONICS'),
    ('BUILDING_SKYSCRAPER', 'building', 'TECH_CIVIL_ENGINEERING', 'TECH_STEEL', 'not a plan tech', r'TECH_STEEL is not a technology of the final plan'),
    ('UNIT_GREAT_FARMER', 'unit', 'TECH_AGRICULTURAL_TOOLS', 'TECH_HZ_GREEN_REVOLUTION', 'defined after Horizons', r'loads AFTER Horizons'),
    ('BONUS_NOSUCH', 'bonus-trade', 'TECH_WRITING', 'TECH_HZ_THE_CODEX', 'unknown bonus', r'not a bonus of the installed game'),
    ('BONUS_ALUMINUM_WARES', 'bonus-trade', 'TECH_REFINING', 'TECH_HZ_ALUMINUM_SMELTING', 'wrong old tech of a bonus',
     r'old_tech is TECH_REFINING but its present TechCityTrade is TECH_INDUSTRIALISM'),
    ('BONUS_ABORIGINE', 'bonus-trade', '', 'TECH_HZ_CITIZENSHIP', 'a bonus without a trade technology', r'FORBIDDEN \(it has no <TechCityTrade> today'),
]
#        what the merge entries must hold, in this order
ENTRIES = [
    ('BUILDING_WATERCLOCK', [('PrereqTech', 'TECH_HZ_WATER_CLOCKS')]),
    ('BUILDING_OPERA_HOUSE', [('PrereqTech', 'TECH_HZ_OPERA'), ('iDCMAirbombMission', '2')]),
    ('BUILDING_ATOMIC_CLOCK', [('PrereqTech', 'TECH_HZ_ATOMIC_TIMEKEEPING')]),
    ('BUILDING_DYE_MAKER', [('PrereqTech', 'TECH_HZ_DYEING')]),
    ('BUILDING_SKYHOOK', [('PrereqTech', 'TECH_HZ_SPACE_TETHERS')]),
    ('UNIT_COG', [('PrereqTech', 'TECH_HZ_LATEEN_SAIL'), ('FormationType', 'FORMATION_TYPE_DEFAULT')]),
    ('BONUS_BAUXITE_ORE', [('TechReveal', 'TECH_HZ_ALUMINUM_SMELTING'), ('TechCityTrade', 'TECH_HZ_ALUMINUM_SMELTING')]),
    ('BONUS_VULCANIZED_RUBBER', [('TechCityTrade', 'TECH_HZ_VULCANIZATION')]),
]
#        the pack's own Types: (batch, file kind, [(tag, old, new)])
OWN = {'BUILDING_HZ_WORLD_WIDE_WEB': ('HN', 'Building', [('PrereqTech', 'TECH_KNOWLEDGE_MANAGEMENT', 'TECH_HZ_HYPERTEXT')]),
       'BUILDING_HZ_SAILBEAM_ARRAY': ('AO', 'Building', [('PrereqTech', 'TECH_SOLAR_ORDNANCE', 'TECH_HZ_BEAMED_PROPULSION')]),
       'BONUS_HZ_BEAMED_POWER': ('OP', 'Bonus', [('TechReveal', 'TECH_WIRELESS_ELECTRICITY', 'TECH_HZ_ORBITAL_SOLAR_POWER'),
                                                 ('TechCityTrade', 'TECH_WIRELESS_ELECTRICITY', 'TECH_HZ_ORBITAL_SOLAR_POWER')])}
MERGE = dict((k, os.path.join('TX', 'Modules', 'Horizons', 'zDepend_Horizons_TX_CIV4%sInfos.xml' % k)) for k in ('Building', 'Unit', 'Bonus'))
LEDGER = os.path.join('TX', '_work', 'rehome_applied.tsv')
COUNT_LINE = r"23 rows: 9 merge \(5 buildings, 1 units, 3 bonus rows\), 4 in the pack's own XML, 10 refused; 1 of the applied rows are RISKY"

RESULTS = []


def ok(cond, label, detail=''):
    RESULTS.append(bool(cond))
    print('%s  %s%s' % ('ok    ' if cond else 'FAILED', label, ('' if cond or not detail else '\n        ' + detail)))
    sys.stdout.flush()
    return cond


def tree(root):
    out = {}
    for base, dirs, files in os.walk(root):
        for f in files:
            if f.endswith('.cache.json'):       # the model cache of rehome_model.py lives beside the scratch staging
                continue
            p = os.path.join(base, f)
            out[os.path.relpath(p, root)] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return out


def entries(path):
    """[(Type, [(tag, text), ...] without Type)] of a merge file."""
    root = ET.parse(path).getroot()
    out = []
    for e in root.iter():
        if e.tag.split('}')[-1] in ('BuildingInfo', 'UnitInfo', 'BonusInfo'):
            kids = [(k.tag.split('}')[-1], (k.text or '').strip()) for k in e]
            out.append((dict(kids).get('Type'), [kv for kv in kids if kv[0] != 'Type']))
    return out


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    work = os.path.abspath(args[0]) if args else os.path.join(tempfile.gettempdir(), 'hz_rehome_selftest')
    show = '--show' in argv
    stg, r7 = os.path.join(work, 'staging'), os.path.join(work, 'r7')
    if os.path.isdir(work):
        shutil.rmtree(work)
    for b in BATCHES:
        shutil.copytree(os.path.join(HZ, 'staging', b), os.path.join(stg, b))
    for b in LIGHT:
        for sub in ('Modules', 'XML'):
            if os.path.isdir(os.path.join(HZ, 'staging', b, sub)):
                shutil.copytree(os.path.join(HZ, 'staging', b, sub), os.path.join(stg, b, sub))
    os.makedirs(os.path.join(stg, 'TX'))
    os.makedirs(os.path.join(r7, 'weave'))
    for f in PLAN_FILES:
        shutil.copy(os.path.join(HZ, 'content', 'r7', f), os.path.join(r7, f))
    shutil.copy(os.path.join(HZ, 'content', 'r7', 'weave', 'columns.tsv'), os.path.join(r7, 'weave', 'columns.tsv'))
    io.open(os.path.join(r7, 'rehome_accepted.tsv'), 'w', encoding='ascii', newline='\n').write(
        '\n'.join(['\t'.join(('type', 'kind', 'old_tech', 'new_tech', 'why'))] + ['\t'.join(r[:5]) for r in ROWS]) + '\n')

    def run(tool, *a):
        env = dict(os.environ)
        env['HZ_STAGING'] = stg
        env['HZ_R7_DIR'] = r7
        for attempt in range(6):
            p = subprocess.run([sys.executable, tool] + list(a), cwd=HZ, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, encoding='utf-8', errors='replace')
            if 'MemoryError' not in p.stdout:
                break
            time.sleep(15)
        if show:
            print('$ python tools\\%s %s' % (os.path.basename(tool), ' '.join(a)))
            print('\n'.join('   ' + l for l in p.stdout.rstrip().splitlines()))
            print('   exit %d' % p.returncode)
        return p.returncode, p.stdout

    def row_line(out, r):
        label = r[0] + ((' [%s]' % r[1][len('bonus-'):]) if r[1].startswith('bonus-') else '')
        for l in out.splitlines():
            if re.search(r'\s%s\s' % re.escape(label), l):
                return l
        return ''

    before = tree(stg)
    own_rel = dict((t, os.path.join(b, 'Modules', 'Horizons', 'Horizons_%s_CIV4%sInfos.xml' % (b, k))) for t, (b, k, moves) in OWN.items())
    own_bytes = dict((t, open(os.path.join(stg, rel), 'rb').read()) for t, rel in own_rel.items())
    # ---------------------------------------------------------------- check
    rc, out = run(APPLY, 'check')
    ok(tree(stg) == before, 'check writes nothing')
    for r in ROWS:
        l = row_line(out, r)
        what = r[0] + ((' ' + r[1]) if r[1].startswith('bonus-') else '')
        if r[5] in ('merge', 'own'):
            ok(re.match(r'\s*%s\s' % r[5], l), 'check: %s is accepted, mode %s' % (what, r[5]), l.strip())
        else:
            ok(re.match(r'\s*REFUSED\s', l) and re.search(r[5], l), 'check: %s is refused (%s)' % (what, r[4]), l.strip())
    ok(re.search(COUNT_LINE, out), 'check: the count line', out.rstrip().splitlines()[-1] if out.strip() else '')
    ok(re.search(r'BUILDING_DYE_MAKER.*RISKY \(\d+ stranded: ', out), 'check: the RISKY row is named with what it strands')
    # all applied rows at once: the Dye Maker's move really strands the two buildings that need dye (no other row helps)
    ok(re.search(r'TOGETHER \(the 13 rows at once\): \d+ things? would be usable a column or more LATER than today', out)
       and re.search(r'STRANDED  BUILDING_TATTOOER ', out) and re.search(r'STRANDED  BUILDING_FRESCO_MURAL ', out),
       'check: the TOGETHER line names what stays stranded with all rows applied',
       '\n        '.join(l.strip()[:200] for l in out.splitlines() if 'TOGETHER' in l or 'STRANDED ' in l))
    ok(re.search(r'note: together with the other rows: still stranded: [A-Z_, ]*BUILDING_TATTOOER', out),
       'check: the RISKY row says what is still stranded together with the other rows')
    ok(rc == 1, 'check: exit code 1 (rows were refused)', 'exit %d' % rc)
    # ---------------------------------------------------------------- apply
    rc, out = run(APPLY, 'apply')
    after = tree(stg)
    changed = sorted(k for k in after if after[k] != before.get(k))
    want = sorted(list(MERGE.values()) + [LEDGER] + list(own_rel.values()))
    ok(changed == want, 'apply: exactly seven files change (three merge files, three own files, the ledger)', ', '.join(changed))
    try:
        got = entries(os.path.join(stg, MERGE['Building'])) + entries(os.path.join(stg, MERGE['Unit'])) + entries(os.path.join(stg, MERGE['Bonus']))
    except (OSError, ET.ParseError) as e:
        got = []
        ok(False, 'apply: the merge files are readable XML', str(e))
    ok([g[0] for g in got] == [e[0] for e in ENTRIES], 'apply: one merge entry per accepted live Type, in table order', ', '.join(str(g[0]) for g in got))
    for (t, kids), (t2, want_kids) in zip(got, ENTRIES):
        ok(t == t2 and kids == want_kids, 'apply: %s holds Type, %s and nothing else' % (t2, ', '.join(k for k, v in want_kids)), repr(kids))
    for t, (b, k, moves) in sorted(OWN.items()):
        new = open(os.path.join(stg, own_rel[t]), 'rb').read()
        back = new
        n_marked = 0
        for tag, old, nt in moves:
            marked = ('<%s>%s</%s><!-- hz-rehome r7: was %s -->' % (tag, nt, tag, old)).encode('ascii')
            n_marked += back.count(marked)
            back = back.replace(marked, ('<%s>%s</%s>' % (tag, old, tag)).encode('ascii'), 1)
        ok(n_marked == len(moves) and new.count(b'hz-rehome r7') == len(moves),
           'apply: %s has %d marked line%s in its own file' % (t, len(moves), '' if len(moves) == 1 else 's'))
        ok(back == own_bytes[t], 'apply: every other byte of %s is unchanged' % own_rel[t])
    led = io.open(os.path.join(stg, LEDGER), encoding='ascii').read().splitlines() if os.path.isfile(os.path.join(stg, LEDGER)) else []
    n_good = sum(1 for r in ROWS if r[5] in ('merge', 'own'))
    ok(len(led) == n_good + 1 and led[0].split('\t') == ['type', 'kind', 'old_tech', 'new_tech', 'mode', 'file', 'restated', 'verdict'],
       'apply: the ledger has its header and %d rows' % n_good, '%d lines' % len(led))
    # ---------------------------------------------------------------- validate
    for b, own_buildings in (('TX', None), ('HN', 1), ('AO', 1), ('OP', 0)):
        rc, out = run(VALIDATE, os.path.join(stg, b), '--no-weave')
        m = re.search(r'ERRORS: (\d+)\s+WARNINGS: (\d+)', out)
        e, wn = (int(m.group(1)), int(m.group(2))) if m else (None, None)
        ok(e == 0, 'validate the scratch %s: 0 errors' % b, '\n        '.join(l.strip()[:250] for l in out.splitlines() if 'ERROR' in l))
        if own_buildings:
            ok(wn == own_buildings and re.search(r're-homed by tools/rehome_apply.py from \S+ to \S+: the building keeps its iCost', out),
               'validate the scratch %s: one warning, the re-homed building keeps its iCost' % b, 'warnings: %s' % wn)
        elif own_buildings == 0:
            ok(wn == 0, 'validate the scratch %s: no warning (the re-homed bonus of the pack)' % b,
               '\n        '.join(l.strip()[:250] for l in out.splitlines() if 'WARN' in l))
    # ---------------------------------------------------------------- apply again
    rc, out = run(APPLY, 'apply')
    ok(re.search(r'apply: 0 file changes', out), 'apply again: 0 file changes', out.rstrip().splitlines()[-1] if out.strip() else '')
    ok(tree(stg) == after, 'apply again: the tree is identical')
    # ---------------------------------------------------------------- damaged entries
    p = os.path.join(stg, MERGE['Building'])
    s = io.open(p, encoding='ascii').read()
    bad = s.replace('\t\t\t<iDCMAirbombMission>2</iDCMAirbombMission>\n', '', 1)
    bad = bad.replace('<PrereqTech>TECH_HZ_WATER_CLOCKS</PrereqTech>\n', '<PrereqTech>TECH_HZ_WATER_CLOCKS</PrereqTech>\n\t\t\t<iCost>100</iCost>\n', 1)
    bad = bad.replace('<PrereqTech>TECH_HZ_ATOMIC_TIMEKEEPING</PrereqTech>\n',
                      '<PrereqTech>TECH_HZ_ATOMIC_TIMEKEEPING</PrereqTech>\n\t\t\t<GreatPeopleUnitType>UNIT_SCIENTIST</GreatPeopleUnitType>\n', 1)
    pb = os.path.join(stg, MERGE['Bonus'])
    sb = io.open(pb, encoding='ascii').read()
    badb = sb.replace('<TechCityTrade>TECH_HZ_VULCANIZATION</TechCityTrade>\n',
                      '<TechCityTrade>TECH_HZ_VULCANIZATION</TechCityTrade>\n\t\t\t<iHappiness>1</iHappiness>\n', 1)
    badb = badb.replace('<TechReveal>TECH_HZ_ALUMINUM_SMELTING</TechReveal>', '<TechReveal>TECH_HZ_GLAZING</TechReveal>', 1)
    ok(bad.count('iDCMAirbombMission') == 0 and 'iCost' in bad and 'GreatPeopleUnitType' in bad and 'iHappiness' in badb and 'TECH_HZ_GLAZING' in badb,
       'damage: the five faults are in the scratch merge files')
    io.open(p, 'w', encoding='ascii', newline='\n').write(bad)
    io.open(pb, 'w', encoding='ascii', newline='\n').write(badb)
    rc, out = run(VALIDATE, os.path.join(stg, 'TX'), '--no-weave')
    io.open(p, 'w', encoding='ascii', newline='\n').write(s)
    io.open(pb, 'w', encoding='ascii', newline='\n').write(sb)
    for label, pat in (
            ('a tag besides Type and PrereqTech', r'ERROR \[BUILDING_WATERCLOCK\] re-home merge entry may hold only Type and PrereqTech \(found iCost\)'),
            ('a loss-prone tag not restated', r'ERROR \[BUILDING_OPERA_HOUSE\] the merge entry does not restate <iDCMAirbombMission>'),
            ('a loss-prone tag restated that the live building does not have',
             r'ERROR \[BUILDING_ATOMIC_CLOCK\] <GreatPeopleUnitType> is restated but the live building does not have it'),
            ('a bonus entry with a tag besides its two technologies',
             r'ERROR \[BONUS_VULCANIZED_RUBBER\] re-home merge entry for a bonus may hold only Type, TechReveal and TechCityTrade \(found iHappiness\)'),
            ('a bonus entry that differs from the ledger and the accepted table',
             r'ERROR \[BONUS_BAUXITE_ORE\] TechReveal is TECH_HZ_GLAZING; rehome_accepted.tsv says TECH_HZ_ALUMINUM_SMELTING')):
        ok(re.search(pat, out), 'damage: the validator reports ' + label)
    ok(tree(stg) == after, 'damage: the scratch merge files are back as apply wrote them')
    # ---------------------------------------------------------------- revert
    rc, out = run(APPLY, 'revert')
    end = tree(stg)
    left = sorted(k for k in end if k not in before)
    diff = sorted(k for k in before if before[k] != end.get(k))
    ok(rc == 0, 'revert: exit code 0', 'exit %d' % rc)
    ok(not diff, 'revert: every file is byte-identical to the copy taken before (%d files)' % len(end), ', '.join(diff))
    ok(not left, 'revert: nothing is left behind', ', '.join(left))
    failed = RESULTS.count(False)
    print('rehome selftest: %d checks, %d failed' % (len(RESULTS), failed))
    if '--keep' not in argv:
        shutil.rmtree(work, ignore_errors=True)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
