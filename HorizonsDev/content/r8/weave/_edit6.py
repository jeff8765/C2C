for p in ('place_r8.py','explore_r8.py'):
    s=open(p,encoding='utf-8').read()
    s=s.replace("draft = tw.read_tsv(conf.R8_DRAFT) + ","draft = [d for d in tw.read_tsv(conf.R8_DRAFT) if not d['thread'].startswith(SKIP_THREADS)] + " if p=='place_r8.py' else "draft = [d for d in tw.read_tsv(conf.R8_DRAFT) if not d['thread'].startswith(P.SKIP_THREADS)] + ")
    if p=='place_r8.py':
        s=s.replace("LEAF_TABLES = [","# Part 2b (the destinies, threads D*) is placed later: skipped while SKIP_THREADS holds 'D'\nSKIP_THREADS = ('D',)\nLEAF_TABLES = [")
    open(p,'w',encoding='utf-8',newline='\n').write(s)
