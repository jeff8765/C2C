# -*- coding: utf-8 -*-
"""Decision 39 (r14-tools, 2026-12-06): would the tools accept a game with engine rebuilt17 in use? Changes NOTHING:
the DLL is not swapped. strata_unit.dll_in_use is replaced, inside this process only, by one that answers 'rebuilt17'
with the sha1 of HZ/engine/dll/rebuilt17/CvGameCoreDLL.dll. Then (1) the name tests of every engine prefix, (2) the
variant is found, (3) integrate's install preflight of round 12 Act I with --dll rebuilt17, (4) integrate's whole `check`
(read-only) as if rebuilt17 were in use, with its exit code and its engine lines.
    python -B dryrun_engine17.py"""
import hashlib, io, os, sys, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = os.path.dirname(HZ)
sys.path.insert(0, os.path.join(HZ, 'tools'))
sys.dont_write_bytecode = True
import strata_unit as SU   # noqa: E402
import hz_r12 as R12       # noqa: E402

V = 'rebuilt17'
dll17 = os.path.join(HZ, 'engine', 'dll', V, 'CvGameCoreDLL.dll')
h17 = hashlib.sha1(open(dll17, 'rb').read()).hexdigest()
fails = 0


def ok(cond, what):
    global fails
    print(('PASS ' if cond else 'FAIL ') + what)
    fails += 0 if cond else 1


ok(V.startswith(R12.ENGINE_PREFIX) and 'rebuilt16'.startswith(R12.ENGINE_PREFIX), 'hz_r12.ENGINE_PREFIX accepts rebuilt16 and rebuilt17')
ok(V.startswith(SU.DLL_PREFIX) and 'rebuilt16'.startswith(SU.DLL_PREFIX), 'strata_unit.DLL_PREFIX accepts rebuilt16 and rebuilt17')
ok(not 'rebuilt18'.startswith(R12.ENGINE_PREFIX) and not 'original'.startswith(SU.DLL_PREFIX), 'no other name slips in (rebuilt18, original)')
ok(SU.variant_state(MOD, V) in ('present', 'copyable'), 'variant %s found: %s (%s)' % (V, SU.variant_state(MOD, V), SU.variant_source(V)))
ok(b'AUTOMATE_PERFORM' in open(dll17, 'rb').read(), 'rebuilt17 knows AUTOMATE_PERFORM (dllswap.knows_automate: no warning)')
real_in_use = SU.dll_in_use(MOD)
ok(real_in_use[0] == 'rebuilt16', 'the live game really uses %s (sha1 %s) - not swapped' % (real_in_use[0], (real_in_use[1] or '')[:12]))
SU.dll_in_use = lambda mod: (V, h17)          # this process only
sys.argv = ['integrate.py', 'check', '--dll', V]
import integrate as I   # noqa: E402
I.SU.dll_in_use = SU.dll_in_use
try:
    want, lines = I.r12_engine_preflight()
    ok(want == V, 'integrate.r12_engine_preflight with --dll rebuilt17: ' + '; '.join(lines))
except SystemExit as e:
    ok(False, 'integrate.r12_engine_preflight refused: %s' % e)
# the two engine records as `integrate.py engine use rebuilt17` (ENGINE_R17 E4) leaves them - in memory only, no file written
a1 = [b for b in I.r12_installed() if b in I.R12_ACT1]
inst = I.r10_installed()
ok(not (a1 and not V.startswith(R12.ENGINE_PREFIX)) and not (inst and not V.startswith(SU.DLL_PREFIX)),
   'integrate engine use rebuilt17 would not be refused (Act I installed: %s; round 10 installed: %d batches)' % (' '.join(a1), len(inst)))
_e10, _e12 = dict(SU.engine_state(MOD)), dict(I.r12_engine_state())
_e10['dll'] = V
_e12['dll'] = V
SU.engine_state = I.SU.engine_state = lambda mod: dict(_e10)
I.r12_engine_state = lambda: dict(_e12)
buf = io.StringIO()
rc = 0
with contextlib.redirect_stdout(buf):
    try:
        r = I.check()
        rc = r if isinstance(r, int) else 0
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
out = buf.getvalue()
io.open(os.path.join(HERE, '_stageb', 'e17_check_dryrun.txt'), 'w', encoding='utf-8').write(out)
for l in out.splitlines():
    if 'engine unit' in l or 'not a ' in l or 'DLL in use' in l or '!!!' in l:
        print('    ' + l[:220])
ok(rc == 0, 'integrate check as if rebuilt17 were in use: exit %s (full output _stageb/e17_check_dryrun.txt)' % rc)
ok(SU.swapper(MOD).identify() == 'rebuilt16', 'afterwards the live DLL is still rebuilt16')
print('ALL PASS' if not fails else '%d FAIL' % fails)
sys.exit(1 if fails else 0)
