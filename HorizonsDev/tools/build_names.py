"""hz_names.json: normalised English value -> text keys, for every short text in the mod (collision checks)."""
import os, sys, re, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'survey'))
import c2c_model as M
text, src, conflicts, files, n = M.load_gametext()
def norm(s):
    s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
    s = re.sub(r'^(the|le|la) ', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()
byval = collections.defaultdict(list)
for k, v in text.items():
    if v and len(v) < 60 and not k.endswith(('_PEDIA', '_STRATEGY', '_HELP', '_QUOTE')):
        nv = norm(v.split(':')[0])
        if nv:
            byval[nv].append(k)
json.dump(byval, open(os.path.join(HERE, 'hz_names.json'), 'w', encoding='utf-8'))
print(len(byval), 'distinct names')
