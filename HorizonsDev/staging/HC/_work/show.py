# compact dump of live building entries: python show.py TYPE [TYPE...]   (or @file with one type per line)
import sys, os, glob, pickle
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
BDIR = os.path.join(MOD, 'Assets', 'XML', 'Buildings')
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bcache.pkl')
def ln(e):
    return e.tag.rsplit('}',1)[-1] if isinstance(e.tag, str) else None
def compact(e):
    ch = [c for c in e if ln(c)]
    if not ch:
        return (e.text or '').strip()
    names = [ln(c) for c in ch]
    # list of simple leaves with same name -> a,b,c
    if all(len(c)==0 for c in ch) and len(set(names))==1:
        return '[' + ', '.join((c.text or '').strip() for c in ch) + ']'
    return '{' + '; '.join('%s=%s' % (ln(c), compact(c)) for c in ch) + '}'
def load():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE,'rb'))
    d = {}
    for f in sorted(glob.glob(os.path.join(BDIR, '*CIV4BuildingInfos.xml'))):
        root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for b in root.iter():
            if ln(b) != 'BuildingInfo': continue
            t = None
            lines = []
            for c in b:
                n = ln(c)
                if n is None: continue
                if n == 'Type': t = (c.text or '').strip()
                lines.append('%s: %s' % (n, compact(c)))
            if t and t not in d:
                d[t] = (os.path.basename(f), b.sourceline, lines)
    pickle.dump(d, open(CACHE,'wb'))
    return d
if __name__ == '__main__':
    d = load()
    args = sys.argv[1:]
    types = []
    for a in args:
        if a.startswith('@'):
            types += [l.strip() for l in open(a[1:]) if l.strip()]
        else:
            types.append(a)
    skip = set(('MapCategoryTypes','Description','Civilopedia','ArtDefineTag','MovieDefineTag','iMaxGlobalInstances'))
    for t in types:
        if t not in d:
            print('### %s NOT FOUND' % t); continue
        f, line, lines = d[t]
        print('### %s  (%s:%d)' % (t, f, line))
        for l in lines:
            if l.split(':',1)[0] in skip: continue
            print('   ' + l)
