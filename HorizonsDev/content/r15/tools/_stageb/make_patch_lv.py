"""Write new_tools/apply_core_patch_lv.py from tools/apply_core_patch_dt.py (r14-tools, round 15 Stage B preparation,
2026-12-06; read only for tools/). The record of every change is the list R below; each old text must occur exactly once."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
SRC = os.path.join(HZ, 'tools', 'apply_core_patch_dt.py')
DST = os.path.join(HERE, 'new_tools', 'apply_core_patch_lv.py')
s = open(SRC, encoding='utf-8', newline='').read()

DOC_NEW = '''# -*- coding: utf-8 -*-
"""Installer helper for batch LV (round 15 "The Long Voyages", HzVoyages.py): its marked blocks in the mod's own files.

    python tools/apply_core_patch_lv.py check  [--root <mod root>] [--payload <dir>]   state + diff (read only)
    python tools/apply_core_patch_lv.py apply  [--root <mod root>] [--payload <dir>]   apply (idempotent)
    python tools/apply_core_patch_lv.py revert [--root <mod root>] [--payload <dir>]   take every LV block out

A tools-side core-patch script (r14-tools, round 15 Stage B, 2026-12-06; tools/hz_r15.TOOL_PATCHES['LV']), made from
round 13's tools/apply_core_patch_dt.py by content/r15/tools/_stageb/make_patch_lv.py (same rules, fence name
"voyages", no History-tab part). The payload (final/patches/LV as gathered, else staging/LV/_work; --payload <dir>
overrides) is ONE file, the author's
  blocks_LV.md          REQUIRED. Exactly one ```python code block = ONE block fenced "# horizons-voyages begin / end"
                        (hzVoyagesPulse, hzVoyagesStory and their failure helper), appended to
                        Assets/Python/EntryPoints/CvRandomEventInterface.py after the run of rounds 8, 9, 11, 12, 13
                        blocks (crescendo, firmament, grandeur, worldwright, deeptime) and before TX's / AY's - the file
                        then ends "... DA, BA, LG, KP, DT, LV, TX, AY" whichever script ran first; and exactly one
                        ```xml code block = one fenced block for Assets/Config/init.xml (`<!-- horizons-voyages begin ...
                        -->` / `<!-- horizons-voyages end -->` around `\\t<events module="HzVoyages"/>`), inserted after
                        the core line `\\t<events module="WoodlandCycle"/>` AND after the run of other horizons blocks
                        there (JK's, KP's, DT's) - i.e. directly after `<!-- horizons-deeptime end -->`.
Rules (DT's): pure insertions, revert = exactly the inserted text out; line ends never normalised (an anchor matched in
LF, else CRLF form, the block takes the matched line end; the REI wrapper takes the file's line end); an older LV block
is upgraded; a hand-edited fence = check exit 1, nothing changed; all files or none; backups <file>.pre-horizons.bak
once, deleted by revert when equal to the reverted file; refuses on the mod while the game runs.
"""
'''

R = [
    (s[:s.index('import difflib')], DOC_NEW),
    ("TAG = 'deeptime'", "TAG = 'voyages'"),
    ("PAYLOAD_FILES = ('wrappers_DT.py', 'patch_init_DT.md')", "PAYLOAD_FILES = ('blocks_LV.md',)"),
    ("OPTIONAL_FILES = ('patch_history_DT.md',)", "OPTIONAL_FILES = ()"),
    ("PAYLOAD_DIRS = (os.path.join(HZ, 'final', 'patches', 'DT'), os.path.join(HZ, 'staging', 'DT', 'Python'),\n"
     "                os.path.join(HZ, 'staging', 'DT', '_work', 'blocks'))",
     "PAYLOAD_DIRS = (os.path.join(HZ, 'final', 'patches', 'LV'), os.path.join(HZ, 'staging', 'LV', '_work'))"),
    ("STAY_AFTER = ('crescendo', 'firmament', 'grandeur', 'worldwright')",
     "STAY_AFTER = ('crescendo', 'firmament', 'grandeur', 'worldwright', 'deeptime')"),
    ("""    rei = _lf(os.path.join(d, 'wrappers_DT.py'))
    if not rei.endswith('\\n'):
        rei += '\\n'
    if not re.match(r'\\A' + fence('\\n') + r'\\Z', rei):
        raise ValueError('wrappers_DT.py is not one fenced "# horizons-%s begin ... end" block' % TAG)
    blocks = re.findall(r'^```[ \\t]*\\n(.*?)^```[ \\t]*$', _lf(os.path.join(d, 'patch_init_DT.md')), re.M | re.S)
    if len(blocks) != 1 or not re.match(r'\\A' + fence('\\n') + r'\\Z', blocks[0]):
        raise ValueError('patch_init_DT.md must hold exactly one code block that is one fenced horizons-%s block' % TAG)
    out = {REI: rei, INIT: blocks[0]}
    h = os.path.join(d, OPTIONAL_FILES[0])
    if os.path.isfile(h):
        out[HIST] = parse_history(h)
    return out""",
     """    md = _lf(os.path.join(d, 'blocks_LV.md'))
    py = re.findall(r'^```python[ \\t]*\\n(.*?)^```[ \\t]*$', md, re.M | re.S)
    xml = re.findall(r'^```xml[ \\t]*\\n(.*?)^```[ \\t]*$', md, re.M | re.S)
    if len(py) != 1 or not re.match(r'\\A' + fence('\\n') + r'\\Z', py[0]):
        raise ValueError('blocks_LV.md must hold exactly one ```python block that is one fenced "# horizons-%s begin ... '
                         'end" block' % TAG)
    if len(xml) != 1 or not re.match(r'\\A' + fence('\\n') + r'\\Z', xml[0]):
        raise ValueError('blocks_LV.md must hold exactly one ```xml block that is one fenced horizons-%s block' % TAG)
    if re.search(r'(?m)^def ', py[0]) is None or 'events module="HzVoyages"' not in xml[0]:
        raise ValueError('blocks_LV.md: the python block defines no function or the xml block does not load HzVoyages')
    return {REI: py[0], INIT: xml[0]}"""),
    ("st.append(('older DT block present', 'upgrade (taken out, the current one put in)'))",
     "st.append(('older LV block present', 'upgrade (taken out, the current one put in)'))"),
    ("print('%s: DT blocks removed' % rel)", "print('%s: LV blocks removed' % rel)"),
    ("        return ['no patch_history_DT.md in the payload - HzHistory.py is not patched']",
     "        return ['LV patches no pack file (gather_final has nothing to do)']"),
]
for a, b in R:
    n = s.count(a)
    if n != 1:
        raise SystemExit('not exactly once (%d): %r' % (n, a[:80]))
    s = s.replace(a, b)
os.makedirs(os.path.dirname(DST), exist_ok=True)
open(DST, 'w', encoding='utf-8', newline='').write(s)
print('wrote %s (%d edits of %s)' % (DST, len(R), os.path.basename(SRC)))
