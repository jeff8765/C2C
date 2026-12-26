# Foreground wait for a batch (batch.ps1) of bench runs, round 8 bench owner.
#   python waitbatch.py [--max SECONDS]
# Ends when runs\batch.log shows "BATCH END" / "BATCH STOPPED", when the game shows a dialog box (then, as waitrun.py
# does, the driver of the current run is stopped and "bench.py finish" is run; the batch goes on with its next run),
# or after --max seconds.  Prints the batch log lines written since the batch started.
import os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import waitrun   # noqa: E402

R = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(R, 'runs', 'batch.log')


def tail_batch():
    if not os.path.isfile(LOG):
        return []
    for _ in range(20):
        try:
            lines = open(LOG, encoding='latin-1').read().splitlines()
            break
        except PermissionError:      # the batch is appending a line this very moment
            time.sleep(0.5)
    else:
        return []
    k = max([i for i, l in enumerate(lines) if 'BATCH START' in l] or [0])
    return lines[k:]


def main():
    a = sys.argv[1:]
    mx = int(a[a.index('--max') + 1]) if '--max' in a else 500
    t0 = time.time()
    state = 'still running'
    while time.time() - t0 < mx:
        ls = tail_batch()
        if ls and re.search(r'BATCH (END|STOPPED)', ls[-1]):
            state = 'batch finished'
            break
        d = waitrun.game_dialogs()
        if d:
            state = 'GAME DIALOG BOX'
            for title, texts in d:
                print('  dialog %r: %s' % (title, waitrun.cut(' | '.join(t.replace('\r', '').replace('\n', ' / ') for t in texts), 900)))
            cur = [l for l in ls if l[9:].startswith('RUN ') and l.endswith('start') or ' start (' in l]
            m = re.search(r'RUN (\S+) start', cur[-1]) if cur else None
            if m:
                key = m.group(1)
                pat = r'go\.ps1.*-Run\s+%s\b|ab\.py\s+r8s0_|bench\.py\s+run\s+r8' % re.escape(key)
                ids = waitrun.ps("Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'python.exe' -and $_.CommandLine -match '(ab|bench)\\.py\\s+(run\\s+)?r8' } | ForEach-Object { $_.ProcessId }").split()
                for pid in ids:
                    subprocess.run(['taskkill', '/PID', pid, '/F'], capture_output=True)
                print('  driver processes stopped: %s; running bench.py finish ...' % (ids or 'none found'))
                r = subprocess.run([sys.executable, os.path.join(waitrun.HZ, 'bench', 'bench.py'), 'finish'], capture_output=True, text=True)
                for l in (r.stdout + r.stderr).splitlines()[-6:]:
                    print('   ' + waitrun.cut(l))
            break
        time.sleep(5)
    print('batch: %s after %.0f s (%s)' % (state, time.time() - t0, time.strftime('%H:%M:%S')))
    for l in tail_batch():
        print('  ' + l)
    print('--- game processes: ' + (waitrun.game_procs() or 'none'))


if __name__ == '__main__':
    main()
