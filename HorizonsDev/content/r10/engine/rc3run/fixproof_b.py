# fixproof_b.py: proof B of the bench own-game fix (2026-11-17, r10-bench).  While the bench's own run fixproof_b plays:
# the state file is replaced for a few seconds by one that names the game's pid with a WRONG creation time and no open
# run - exactly what a game the bench did not launch looks like - and "bench.py finish" is called: the game must be
# left alone and reported.  Then the real state goes back and "bench.py finish" closes the bench's own game.
import json, os, subprocess, sys, time
B = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'bench'))
sys.path.insert(0, B)
import bench
ST = os.path.join(B, 'state.json')
env = dict(os.environ, PYTHONIOENCODING='utf-8')


def fin():
    r = subprocess.run([sys.executable, os.path.join(B, 'bench.py'), 'finish'], capture_output=True, text=True, env=env, cwd=B)
    return [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]


real = json.load(open(ST))
pid = real['game_pid']
print('real state: dirty %s, game_pid %s, game_ctime %s' % (real.get('dirty'), pid, real.get('game_ctime')))
fake = {'dirty': False, 'last': 'fixproof_b', 'game_pid': pid, 'game_ctime': real['game_ctime'] - 10000000}
json.dump(fake, open(ST, 'w'), indent=1)
print('fake state written: same pid, creation time 1 s off, no open run')
try:
    for l in fin():
        print('  finish (fake state): ' + l)
    time.sleep(3)
    alive = pid in bench.all_games()
    print('game pid %d still running after finish with the fake state: %s' % (pid, alive))
finally:
    json.dump(real, open(ST, 'w'), indent=1)
    print('real state put back')
for l in fin():
    print('  finish (real state): ' + l)
time.sleep(3)
print('game pid %d running after finish with the real state: %s' % (pid, pid in bench.all_games()))
