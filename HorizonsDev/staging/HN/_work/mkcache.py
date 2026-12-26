import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(S, 'survey'))
import c2c_model as M
t0 = time.time()
m = M.build()
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
def comp(e):
    ch = [c for c in e if M.ln(c)]
    if not ch:
        return '%s=%s' % (M.ln(e), (e.text or '').strip())
    return '%s{%s}' % (M.ln(e), '; '.join(comp(c) for c in ch))
out = {}
for t, e in m.buildings.items():
    rb = R['buildings'].get(t, {})
    tech = e.get('PrereqTech')
    x = R['techs'][tech]['x'] if tech in R['techs'] else -1
    tags = {}
    for k, v in e.tags.items():
        if k == 'Type':
            continue
        tags[k] = comp(v)
    out[t] = {'name': rb.get('name'), 'cls': rb.get('cls'), 'tech': tech, 'x': x, 'live': rb.get('live'), 'cats': rb.get('cats'), 'file': os.path.basename(e.defined_in), 'tags': tags}
json.dump(out, open(os.path.join(HERE, 'cache.json'), 'w', encoding='utf-8'))
# text too
json.dump(m.text, open(os.path.join(HERE, 'text.json'), 'w', encoding='utf-8'))
print(len(out), 'buildings cached in', round(time.time() - t0, 1), 's')
