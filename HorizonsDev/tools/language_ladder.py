# -*- coding: ascii -*-
"""The language ladder, core part (round 11, 2026-11-28; decisions 1 and 6.4 of content/r11/DECISIONS_R11.md).

The player: "Let's bump the commerce/science a lot. At least +5/5 for each baseline tech, more if you need for balance".

The eight core language civics after Nonverbal get more gold and research in their empire-wide <CommerceModifiers>
(Assets/XML/Civilizations/CIV4CivicInfos.xml; civics never merge from module files, so the core file itself is
edited).  Only the first two <iCommerce> values (gold, research) of those eight blocks change; culture, espionage,
the capital modifiers, upkeep, attitudes and every other byte stay.  The five pack language civics are changed in
their generators (staging/TI, staging/VB), not here (second version: tools/language_ladder_v2_pack.py).

Three states of the file, each value checked exactly:
    old   the values before the ladder (= the backup CIV4CivicInfos.xml.pre-language-ladder.bak)
    v1    decision 1 (installed 2026-11-28 11:44)
    v2    decision 6.4 (the ladder re-spaced around round 11's new rungs; tools-B 2026-11-28 - applied at the round-11
          install by the install engineer, tools/INSTALL_PLAN_R11.md), with decision 22's final value for Codified
          (34/35 - Auxiliary Language took 6.4's 38/38 position; r11-integrate 2026-11-28)

    python language_ladder.py            v1 (apply; backup CIV4CivicInfos.xml.pre-language-ladder.bak next to the file, once)
    python language_ladder.py --v2       v2 (from old, v1 or a mix; the same backup rule)
    python language_ladder.py --check    report the state, write nothing
    python language_ladder.py --undo     put the old gold / research values back (the backup's bytes)
    option --root <mod root>             another copy of the mod (proofs); default the mod this tool lives in
"""
import io, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..'))
if '--root' in sys.argv:
    MOD = sys.argv[sys.argv.index('--root') + 1]
PATH = os.path.join(MOD, 'Assets', 'XML', 'Civilizations', 'CIV4CivicInfos.xml')
BACKUP = PATH + '.pre-language-ladder.bak'

# civic: (old gold, old research), (v1 gold, research), (culture, espionage) that must be there and stay, (v2 gold, research)
# v2 = DECISIONS_R11 6.4's table (order by column; the decision says two neighbours SWAP values when the final plan puts a
# new rung on the other side of one - check the plan's columns before --v2: tools/INSTALL_PLAN_R11.md step L1)
LADDER = [
    ('CIVIC_NATIVE_LANGUAGE',      (1, 1),   (6, 6),   (1, 0),    (6, 6)),
    ('CIVIC_TRADE_LANGUAGE',       (3, 3),   (13, 13), (3, 0),    (13, 13)),
    ('CIVIC_INTERPRETERS',         (4, 4),   (19, 19), (4, 1),    (19, 19)),
    ('CIVIC_CODIFIED',             (5, 5),   (30, 30), (5, 0),    (34, 35)),   # DECISIONS_R11 22: 34/35 (was 6.4's 38/38; r11-integrate 2026-11-28, copy .bak_r11b)
    ('CIVIC_WORLD_LANGUAGE',       (7, 7),   (37, 37), (7, -2),   (44, 44)),
    ('CIVIC_UNIVERSAL_TRANSLATOR', (10, 10), (50, 50), (10, -3),  (61, 61)),
    ('CIVIC_TELEPATHIC',           (15, 15), (60, 60), (15, -10), (70, 70)),
    ('CIVIC_XENOSEMIOTIC',         (10, 20), (70, 80), (20, -5),  (82, 90)),
]

RX_COMMENT = re.compile(r'<!--.*?-->', re.S)
RX_CIVIC = re.compile(r'<CivicInfo>.*?</CivicInfo>', re.S)
RX_TYPE = re.compile(r'<Type>(\w+)</Type>')
RX_CM = re.compile(r'<CommerceModifiers>(.*?)</CommerceModifiers>', re.S)
RX_NUM = re.compile(r'<iCommerce>(-?\d+)</iCommerce>')


def game_running():
    if '--root' in sys.argv:
        return False                    # a copy of the mod (proofs): no game reads it
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'],
                             capture_output=True, text=True).stdout
    except OSError:
        raise SystemExit('!!! cannot run tasklist to check for the game - nothing written')
    return 'civ4beyondsword.exe' in out.lower()


def blank_comments(raw):
    """Same length, comments replaced by spaces (newlines kept), so offsets stay valid."""
    return RX_COMMENT.sub(lambda m: re.sub(r'[^\r\n]', ' ', m.group(0)), raw)


def locate(raw):
    """{civic type: [(start, end, value)...] of the <iCommerce> numbers of its CommerceModifiers} - real XML only."""
    clean = blank_comments(raw)
    found = {}
    for cm in RX_CIVIC.finditer(clean):
        block = cm.group(0)
        t = RX_TYPE.search(block)
        if not t:
            continue
        typ = t.group(1)
        if typ not in dict((c[0], 1) for c in LADDER):
            continue
        if typ in found:
            raise SystemExit('!!! %s is defined twice in the file - nothing written' % typ)
        m = RX_CM.search(block)
        if not m:
            raise SystemExit('!!! %s has no <CommerceModifiers> block - nothing written' % typ)
        base = cm.start() + m.start(1)
        nums = [(base + n.start(1), base + n.end(1), int(n.group(1))) for n in RX_NUM.finditer(m.group(1))]
        found[typ] = nums
    missing = [c[0] for c in LADDER if c[0] not in found]
    if missing:
        raise SystemExit('!!! not found as real (uncommented) civics: %s - nothing written' % ', '.join(missing))
    return found


def values(nums):
    v = [n[2] for n in nums] + [0] * 4
    return tuple(v[:4])


def count_civics(raw):
    return len(RX_CIVIC.findall(blank_comments(raw)))


def main():
    undo = '--undo' in sys.argv
    check = '--check' in sys.argv
    v2 = '--v2' in sys.argv
    raw = io.open(PATH, encoding='latin-1', newline='').read()
    found = locate(raw)
    state = {}
    print('%-28s %-14s %-10s %-10s %-10s' % ('civic', 'now G/R/C/E', 'old G/R', 'v1 G/R', 'v2 G/R'))
    for typ, old, new, ce, new2 in LADDER:
        nums = found[typ]
        if len(nums) < 2:
            raise SystemExit('!!! %s: CommerceModifiers holds %d values, gold and research expected - nothing written' % (typ, len(nums)))
        v = values(nums)
        if v[2:] != ce:
            raise SystemExit('!!! %s: culture / espionage are %s, %s expected - unexpected file state, nothing written' % (typ, v[2:], ce))
        if v[:2] == old:
            state[typ] = 'old'
        elif v[:2] == new:
            state[typ] = 'v1' if new != new2 else 'v1=v2'
        elif v[:2] == new2:
            state[typ] = 'v2'
        else:
            raise SystemExit('!!! %s: gold / research are %s, neither old %s nor v1 %s nor v2 %s - nothing written'
                             % (typ, v[:2], old, new, new2))
        print('%-28s %-14s %-10s %-10s %-10s %s' % (typ, '%d/%d/%d/%d' % v, '%d/%d' % old, '%d/%d' % new, '%d/%d' % new2,
                                                    state[typ]))
    want = 'old' if undo else ('v2' if v2 else 'v1')

    def at(typ, st):
        return st == want or (st == 'v1=v2' and want in ('v1', 'v2'))
    if all(at(t, s) for t, s in state.items()):
        print('%s already: nothing to do' % {'old': 'undone', 'v1': 'v1 applied', 'v2': 'v2 applied'}[want])
        return
    if check:
        kinds = set(s for s in state.values() if s != 'v1=v2') or set(['v1'])
        print('state: %s' % ('mixed (%s)' % ', '.join(sorted(kinds)) if len(kinds) > 1 else
                             {'old': 'not applied', 'v1': 'v1 (decision 1)', 'v2': 'v2 (decision 6.4)'}[kinds.pop()]))
        return
    if game_running():
        raise SystemExit('!!! Civ4BeyondSword.exe is running - close the game first; nothing written')
    if not undo and not os.path.exists(BACKUP):
        if any(s != 'old' for s in state.values()):
            raise SystemExit('!!! no backup %s and the file is not in the old state - nothing written' % BACKUP)
        shutil.copy2(PATH, BACKUP)
        print('backup: %s' % BACKUP)
    edits = []
    for typ, old, new, ce, new2 in LADDER:
        target = old if undo else (new2 if v2 else new)
        for i in (0, 1):
            s, e, v = found[typ][i]
            if v != target[i]:
                edits.append((s, e, str(target[i])))
    out = raw
    for s, e, txt in sorted(edits, reverse=True):
        out = out[:s] + txt + out[e:]
    if count_civics(out) != count_civics(raw):
        raise SystemExit('!!! civic count would change - nothing written')
    io.open(PATH, 'w', encoding='latin-1', newline='').write(out)
    again = locate(io.open(PATH, encoding='latin-1', newline='').read())
    print('')
    print('%-28s %-14s %-14s' % ('civic', 'before', 'after'))
    for typ, old, new, ce, new2 in LADDER:
        print('%-28s %-14s %-14s' % (typ, '%d/%d/%d/%d' % values(found[typ]), '%d/%d/%d/%d' % values(again[typ])))
    if undo and os.path.exists(BACKUP):
        same = io.open(BACKUP, 'rb').read() == io.open(PATH, 'rb').read()
        print('the file %s the backup %s' % ('= (byte for byte)' if same else 'DIFFERS from', os.path.basename(BACKUP)))
    print('%s: %d numbers changed, %d civics in the file' % ({'old': 'undone', 'v1': 'v1 applied', 'v2': 'v2 applied'}[want],
                                                            len(edits), count_civics(out)))


if __name__ == '__main__':
    main()
