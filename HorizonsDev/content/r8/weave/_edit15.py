p='place_r8_ovr.py'
s=open(p,encoding='utf-8').read()
s+='''
# ---- seventh pass -------------------------------------------------------------------------------------------------
_UPD7 = {
    'TECH_HZ_HEAVY_CHEMICALS': {'era': 'RENAISSANCE',
                                'ors': [('Chemistry', 'draft'),
                                        ('Hot Air Balloon', 'Charles filled his balloon (1783) with hydrogen made from '
                                                            'iron and oil of vitriol')],
                                'dev': 'ERA moved from Industrial to Renaissance: the Industrial era has no free cell its '
                                       'arrows can reach, and the industry it names began in the 18th century '
                                       '(Roebuck 1746, Leblanc 1791, Tennant 1799)'},
    'TECH_HZ_E_GOVERNMENT': {'tos': [('Digitization', 'draft'), ('Binary Legislation', 'the state run as code')]},
}
for _k, _v in _UPD7.items():
    OVR.setdefault(_k, {}).update(_v)
'''
open(p,'w',encoding='utf-8',newline='\n').write(s)
p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""        era = tw.PLAN_ERA.get(d['era'], d['era'])
        gw = tw.GATEWAY.get(era)
        why0 = []"""
new="""        if o.get('era'):
            d = dict(d)
            d['era'] = o['era']
        era = tw.PLAN_ERA.get(d['era'], d['era'])
        gw = tw.GATEWAY.get(era)
        why0 = []"""
assert old in s; s=s.replace(old,new)
s=s.replace("""        return (tw.ERAS.index(tw.PLAN_ERA.get(d['era'], d['era'])), OVR.get(d['type'], {}).get('prio', 50),""","""        e = OVR.get(d['type'], {}).get('era') or d['era']
        return (tw.ERAS.index(tw.PLAN_ERA.get(e, e)), OVR.get(d['type'], {}).get('prio', 50),""")
# write the era into the source when it differs
s=s.replace("""        L.append('N(%s, %s, %d, %s, %s, %s%s%s)' % (q(r['type']), q(pl.cols.label(r['x'])), r['y'], q(pl.nm(r['or'])),""","""        L.append('N(%s, %s, %d, %s, %s, %s%s%s%s)' % (q(r['type']), q(pl.cols.label(r['x'])), r['y'], q(pl.nm(r['or'])),""")
s=s.replace("""                                                 (',\\n  dev=' + q(dev)) if dev else '', ', leaf=True' if r['leaf'] else ''))""","""                                                 (',\\n  dev=' + q(dev)) if dev else '', ', leaf=True' if r['leaf'] else '',
                                                 (', era=%s' % q(r['era'])) if OVR.get(r['type'], {}).get('era') else ''))""")
open(p,'w',encoding='utf-8',newline='\n').write(s)
