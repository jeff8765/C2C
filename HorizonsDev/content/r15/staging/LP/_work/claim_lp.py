# Claim the 18 story names of batch LP with the round-15 names tool.   python -B claim_lp.py
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_lp
R15 = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
args = ['EVENTTRIGGER_HZ_LP_%s=%s' % (s[0], s[1]) for s in gen_lp.STORIES]
r = subprocess.run([sys.executable, '-B', os.path.join(R15, 'tools', 'names_r15.py'), '--mine', 'LP'] + args,
                   capture_output=True, text=True)
print(r.stdout[-3000:], r.stderr[-1500:], 'exit', r.returncode)
