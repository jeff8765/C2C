def sub(p, old, new):
    s=open(p,encoding='utf-8').read()
    assert old in s, (p, old[:70])
    s=s.replace(old,new,1)
    open(p,'w',encoding='utf-8',newline='\n').write(s)
p='weave_build.py'
sub(p, """        rows[t] = {'thread': d['thread'], 'type': t, 'name': d['name'], 'era': d['era'], 'x_new': x, 'y': e['y'],""",
"""        era = e.get('era') or d['era']
        rows[t] = {'thread': d['thread'], 'type': t, 'name': d['name'], 'era': era, 'x_new': x, 'y': e['y'],
                   'leaf': bool(e.get('leaf')), 'era_draft': d['era'],""")
sub(p, """        if r['ors'] != d_from:
            diffs.append('arrow from %s (draft: %s)' % (nm(r['ors']), nm(d_from)))""",
"""        if r['ors'] != d_from:
            diffs.append('arrow from %s (draft: %s)' % (nm(r['ors']), nm(d_from)))
        if r['era'] != r['era_draft']:
            diffs.append('era %s (draft: %s)' % (r['era'], r['era_draft']))""")
sub(p, """            if r['ors'] != d_from:
                kinds.append('arrow')""", """            if r['ors'] != d_from:
                kinds.append('arrow')
            if r['era'] != r['era_draft']:
                kinds.append('era')""")
sub(p, """            'required_by': tw.format_req(r['req']), 'note': r['note'], 'round': rnd}""",
"""            'required_by': tw.format_req(r['req']), 'note': r['note'], 'round': rnd, 'leaf': '1' if r.get('leaf') else ''}""")
sub(p, """    if src8 is not None and os.path.exists(conf.R8_DRAFT) and not conf.R8_EMPTY:
        draft8 = collections.OrderedDict((r['type'], r) for r in tw.read_tsv(conf.R8_DRAFT))""",
"""    if src8 is not None and os.path.exists(conf.R8_DRAFT) and not conf.R8_EMPTY:
        draft8 = collections.OrderedDict((r['type'], r) for r in tw.read_tsv(conf.R8_DRAFT)
                                         if not r['thread'].startswith(conf.R8_SKIP_THREADS))
        skipped = [r['type'] for r in tw.read_tsv(conf.R8_DRAFT) if r['thread'].startswith(conf.R8_SKIP_THREADS)]
        if skipped:
            print('build: %d draft rows of threads %s not placed yet (Stage 2b): %s'
                  % (len(skipped), '/'.join(conf.R8_SKIP_THREADS), ' '.join(skipped)))
        # the religion leaves: the faith authors' tables are their draft rows
        for p_ in conf.R8_LEAF_TABLES:
            if os.path.exists(p_):
                th = os.path.basename(p_)[len('techs_'):-4]
                for r in tw.read_tsv(p_):
                    under = r['leaf_under'].split()
                    draft8[r['type']] = {'thread': th, 'type': r['type'], 'name': r['name'], 'era': r['era'],
                                         'from': under[0], 'also': ';'.join(under[1:]), 'to': '',
                                         'note': (r.get('note') or '').strip()}""")
