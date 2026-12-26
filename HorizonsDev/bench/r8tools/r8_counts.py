# Round 8 bench owner: the validator's view of the INSTALLED game, for Stage 1.1 / 2.1 "counts of every kind".
#   python r8_counts.py <out folder>
# Writes <out>\kinds_expected.tsv (kind, distinct Types in the core XML + every switched-on module = the count the
# engine must hold, the round-8 staged Types of that kind: new / merge entries) and <out>\r8_types.tsv (kind, Type,
# batch, merge) - every Type a round-8 batch defines, for the in-game scenario to resolve one by one.
# Uses the round-8 validator's own readers (tools\hz_validate_r8.py: live_by_type = core + switched-on modules in load
# order, staged_r8 = every round-8 staging folder); technologies come from the installed tech files (core + module).
import collections, io, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import hz_r8  # noqa: E402
import hz_validate_r8 as V  # noqa: E402
import xml.etree.ElementTree as ET  # noqa: E402

MOD = os.path.dirname(HZ)


def tech_types():
    """Types of the core tech file + every module tech file the validator's model loads"""
    out = collections.OrderedDict()
    for p in V.live_files('civ4techinfos'):
        try:
            r = ET.parse(p).getroot()
        except Exception:
            continue
        for el in r.iter():
            if el.tag.rsplit('}', 1)[-1] == 'TechInfo':
                ts = [c for c in el if c.tag.rsplit('}', 1)[-1] == 'Type']
                if ts and ts[0].text and ts[0].text.strip() not in out:
                    out[ts[0].text.strip()] = p
    return out


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    staged = V.staged_r8()
    rows = ['kind\tlive_total\tr8_new\tr8_merge\tr8_types_missing_from_live']
    trows = ['kind\ttype\tbatch\tmerge']
    for kind in hz_r8.KINDS8:
        try:
            live = V.live_by_type(kind)
        except Exception as e:
            rows.append('%s\tERROR %s\t\t\t' % (kind, e))
            continue
        st = staged.get(kind, {})
        new = [t for t, infos in st.items() if not all(i['merge'] for i in infos)]
        merge = [t for t, infos in st.items() if all(i['merge'] for i in infos)]
        missing = [t for t in new if t not in live]
        rows.append('%s\t%d\t%d\t%d\t%s' % (kind, len(live), len(new), len(merge), ' '.join(missing[:20])))
        for t, infos in sorted(st.items()):
            trows.append('%s\t%s\t%s\t%d' % (kind, t, infos[0]['batch'], int(all(i['merge'] for i in infos))))
    techs = tech_types()
    plan = hz_r8.read_tsv(os.path.join(hz_r8.R8, 'TECH_PLAN_R8.tsv'))
    r8t = [r['type'] for r in plan if r.get('round', '').strip() == '8']
    rows.append('TechInfo\t%d\t%d\t0\t%s' % (len(techs), len(r8t), ' '.join([t for t in r8t if t not in techs][:20])))
    for t in r8t:
        trows.append('TechInfo\t%s\tplan\t0' % t)
    io.open(os.path.join(out, 'kinds_expected.tsv'), 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
    io.open(os.path.join(out, 'r8_types.tsv'), 'w', encoding='utf-8').write('\n'.join(trows) + '\n')
    print('\n'.join(rows))
    print('%d round-8 Types listed; %.0f s' % (len(trows) - 1, time.time() - t0))


if __name__ == '__main__':
    main()
