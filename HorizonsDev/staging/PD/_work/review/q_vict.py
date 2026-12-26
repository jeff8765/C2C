import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pd_lib import *
def xml(e, tag):
    el = e.el(tag)
    return re.sub(r'\s+', ' ', re.sub(r'</?[A-Za-z]+[^>]*>', ' ', etree.tostring(el, encoding='unicode'))).strip() if el is not None else None
print('--- buildings with VictoryPrereq / VictoryThresholds')
for r in rows:
    e = r['e']
    vp = e.get('VictoryPrereq')
    vt = xml(e, 'VictoryThresholds')
    if (vp and vp != 'NONE') or vt:
        td = techs.get(r['pt'], {})
        print('  %s | %s | live=%s | cls=%s | tech=%s x%s %s | VictoryPrereq=%s | thresholds=%s | cats=%s' % (r['t'], eng(e.get('Description')), r['live'], r['cls'], td.get('en'), r['x'], 'ok' if td.get('enabled') else 'DISABLED', vp, vt, cat_s(r)))
print('--- projects')
s = open(os.path.join(M.XML, 'GameInfo', 'CIV4ProjectInfo.xml'), encoding='utf-8', errors='replace').read()
s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
for blk in re.findall(r'<ProjectInfo>(.*?)</ProjectInfo>', s, re.S):
    d = dict(re.findall(r'<(\w+)>([^<]*)</\1>', blk))
    vt = re.findall(r'<VictoryThreshold>.*?</VictoryThreshold>', blk, re.S)
    tp = d.get('TechPrereq')
    td = techs.get(tp, {})
    print('  %s | %s | VictoryPrereq=%s | tech=%s x%s %s era=%s | spaceship=%s | thresholds=%s' % (d.get('Type'), eng(d.get('Description')), d.get('VictoryPrereq'), td.get('en'), td.get('x'), 'ok' if td.get('enabled') else 'DISABLED', td.get('era'),
          d.get('bSpaceship'), [re.sub(r'\s+', '', re.sub(r'<[^>]+>', ' ', v)).strip() for v in vt]))
