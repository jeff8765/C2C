"""Client for h1_dev.py:  python h1_req.py <icon|splash|event> [ids ... | all | quit]"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
mode = sys.argv[1]
req = os.path.join(HERE, 'h1_req_%s.txt' % mode)
done = os.path.join(HERE, 'h1_done_%s.txt' % mode)
if os.path.exists(done):
    os.remove(done)
with open(req + '.tmp', 'w') as f:
    f.write(' '.join(sys.argv[2:]) or 'all')
os.replace(req + '.tmp', req)
if sys.argv[2:] == ['quit']:
    sys.exit(0)
t = time.time()
while not os.path.exists(done):
    time.sleep(0.3)
    if time.time() - t > 570:
        print('TIMEOUT waiting for server')
        sys.exit(1)
print(open(done).read())
