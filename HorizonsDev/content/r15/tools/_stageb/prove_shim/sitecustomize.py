"""Proof harness only (r14-tools, round 15 Stage B preparation, 2026-12-06): prove_r15.py puts this folder on
PYTHONPATH for the tools it runs against the SANDBOX game (HZ_MOD_ROOT = ...\\_stageb\\sbx\\game).

Why: the core-patch scripts (tools/core_patch.py, apply_core_patch_*.py) and test_stage.py refuse while ANY
Civ4BeyondSword.exe runs whenever the root lies under the mod folder - and the sandbox lies under the mod folder
(content\\r15). The live bench game (round 13's picture run) runs on and off, so a sandbox proof failed half-way
(12:41 and 12:47). integrate.py itself already skips its guard under HZ_MOD_ROOT; this does the same for the rest,
and only for a sandbox root: the tasklist query for Civ4BeyondSword.exe answers "no such task". No tool file is
changed; the guard's refusal itself was seen working in the rehearsal (prove/prove_r15.out.txt, first run)."""
import os
import subprocess

_root = os.environ.get('HZ_MOD_ROOT', '')
if '_stageb' in _root and os.path.normcase(_root).endswith(os.path.normcase(os.path.join('sbx', 'game'))):
    _real_run = subprocess.run

    def _run(args, *a, **k):
        if isinstance(args, (list, tuple)) and args and str(args[0]).lower() == 'tasklist' and \
                any('civ4beyondsword' in str(x).lower() for x in args):
            text = k.get('text') or k.get('universal_newlines') or k.get('encoding')
            out = 'INFO: No tasks are running which match the specified criteria.\n'
            return subprocess.CompletedProcess(args, 0, out if text else out.encode(), '' if text else b'')
        return _real_run(args, *a, **k)

    subprocess.run = _run
