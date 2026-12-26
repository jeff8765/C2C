import sys, os, unicodedata
f = sys.argv[1]; a = int(sys.argv[2]) if len(sys.argv) > 2 else 0; n = int(sys.argv[3]) if len(sys.argv) > 3 else 2500
t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src', f + '.txt'), encoding='utf-8').read()
t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
print(' '.join(t[a:a + n].split()))
