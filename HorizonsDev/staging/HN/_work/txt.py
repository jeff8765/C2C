import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'text.json'), encoding='utf-8'))
for k in sys.argv[1:]:
    if k.startswith('@'):
        rx = re.compile(k[1:], re.I)
        n = 0
        for key, v in T.items():
            if rx.search(key):
                print(key, '=>', (v or '')[:300].replace('\n', ' '))
                n += 1
                if n > 60:
                    break
    elif k.startswith('~'):
        rx = re.compile(k[1:], re.I)
        n = 0
        for key, v in T.items():
            if v and rx.search(v) and len(v) < 80:
                print(key, '=>', v[:200].replace('\n', ' '))
                n += 1
                if n > 60:
                    break
    else:
        print(k, '=>', (T.get(k) or 'None')[:1500])
