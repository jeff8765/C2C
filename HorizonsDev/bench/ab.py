# -*- coding: utf-8 -*-
"""Play a saved game (a COPY) under the test hook until a given line appears in the hook's log, then stop the game.

    python ab.py <name> <save file> [dll=original|onebyte|rebuilt] [stop=<regex>] [maxwait=SECONDS] [turns=N]
                 [sample=SECONDS] [sampleat=load|<regex>] [ctl:key=value ...]

sample=N starts the sampling profiler (sampler.ps1) for N seconds as soon as the save is loaded (sampleat=load, the
default) or a line matching sampleat appears; the profile goes to out\\<name>\\profile.txt and the game is only
stopped once the profiler has finished.

Default stop pattern: the end of the human player's turn processing ("P 0 end") - what the big-save benchmark measures
(the human's units are removed in memory first, see ctl:killhuman in the hook).  With dll=... the game DLL is switched
first (engine\\dllswap.py) and stays at that variant afterwards.

Examples
    python ab.py t_orig  <save> dll=original                           timing: AI players, then the human's turn
    python ab.py fp_orig <save> dll=original ctl:fingerprint=2 "stop=^FP t\\d+ player=0 "
                                                                        state digest at load and after every player
"""
import os, re, sys, io, time, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bench   # noqa: E402


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    name, save = sys.argv[1], sys.argv[2]
    if not os.path.isfile(save):
        raise SystemExit('no such save: %s' % save)
    opts = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a and not a.startswith('ctl:'))
    ctl = dict(a[4:].split('=', 1) for a in sys.argv[3:] if a.startswith('ctl:'))
    stop = re.compile(opts.get('stop', r'^P 0 end'), re.M)
    maxwait = int(opts.get('maxwait', 420))
    if 'dll' in opts:
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), 'engine', 'dllswap.py'), 'use', opts['dll']],
                           capture_output=True, text=True)
        print((r.stdout.strip() or r.stderr.strip()))
        if r.returncode:
            raise SystemExit(1)
    c = {'killhuman': '1', 'livelog': '1', 'loadfile': save, 'turns': opts.get('turns', '2')}
    c.update(ctl)
    out = bench.launch(name, [('autorun', '1'), ('quickstart', '1'), ('WorldSize', 'WORLDSIZE_DUEL')], c)
    log = os.path.join(out, 'bench.log')
    t0 = time.time()
    last_seen = None
    status = 'TIMEOUT'
    txt = ''
    sampler = None
    sample_s = int(opts.get('sample', 0))
    sample_at = opts.get('sampleat', 'load')
    # yield=1: stop the run when somebody starts using the PC.  One input event is not enough for that - Steam
    # starting up, a display mode switch and automation that drives other programs produce input too - so it takes
    # three separate input moments within 20 seconds.  Off by default: on 2026-11-11 the first version of this stopped
    # a run because Steam was starting, with nobody at the PC.
    yield_to_user = opts.get('yield', '0') == '1'
    seen_ticks = []
    last_tick = [bench.last_input_tick()]

    def someone_there():
        t = bench.last_input_tick()
        if t != last_tick[0]:
            last_tick[0] = t
            seen_ticks.append(time.time())
        while seen_ticks and time.time() - seen_ticks[0] > 20:
            seen_ticks.pop(0)
        return len(seen_ticks) >= 3

    while time.time() - t0 < maxwait:
        time.sleep(0.5 if sample_s else 2)
        if yield_to_user and someone_there():
            status = 'STOPPED: SOMEBODY IS USING THE PC'
            break
        if bench.running():
            last_seen = time.time()
        elif (last_seen and time.time() - last_seen > 60) or (not last_seen and time.time() - t0 > 300):
            status = 'GAME EXITED'
            break
        if os.path.isfile(log):
            txt = io.open(log, encoding='latin-1').read()
            if sample_s and sampler is None and 'START LOAD' in txt and (
                    sample_at == 'load' or re.search(sample_at, txt.split('START LOAD', 1)[1], re.M)):
                sampler = subprocess.Popen(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                                            os.path.join(HERE, 'sampler.ps1'), '-Seconds', str(sample_s), '-IntervalMs', '2',
                                            '-Out', os.path.join(out, 'profile.txt'), '-Top', '80', '-TreeMin', '0.7'],
                                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            # only what happens after the save has been loaded counts (a throw-away game runs first)
            if 'START LOAD' in txt and stop.search(txt.split('START LOAD', 1)[1]):
                status = 'STOP LINE SEEN'
                break
            if '\nFATAL' in txt or '\nDONE' in txt:
                status = 'ENDED'
                break
    # linger=N: keep the game running for N more seconds after the stop line (with ctl:gaps=1 this records the stalls
    # of the main loop that follow the turn processing)
    t_stop = time.time()
    while status == 'STOP LINE SEEN' and time.time() - t_stop < float(opts.get('linger', 0)):
        time.sleep(0.5)
        if yield_to_user and someone_there():
            status = 'STOPPED: SOMEBODY IS USING THE PC'
    if sampler is not None:
        try:
            sampler.wait(timeout=sample_s + 120)      # it needs the live process to turn addresses into names
        except subprocess.TimeoutExpired:
            sampler.kill()
    time.sleep(1.0)
    if os.path.isfile(log):
        txt = io.open(log, encoding='latin-1').read()
    rep = bench.finish(quiet=True)
    print('%s after %.0f s  (%s)' % (status, time.time() - t0, name))
    for line in txt.splitlines():
        if re.match(r'(START|KILLHUMAN|P \d+ end|FP |T \d|HOOKERROR|FATAL|DONE|SAVETEST|LOADED|GAP |  File|\w*Error)', line):
            print('  ' + line[:230])
    for r in rep:
        print(r)


if __name__ == '__main__':
    main()
