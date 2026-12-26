# -*- coding: ascii -*-
import live_tv as L
live = L.Live()
tx = live.texts()
for t, (e, f) in sorted(live.infos('specialist').items()):
    def lst(tag, sub):
        c = L.kid(e, tag)
        return '/'.join((x.text or '0').strip() for x in c if L.ln(x) == sub) if c is not None else '-'
    pm = L.kid(e, 'PropertyManipulators')
    props = []
    if pm is not None:
        for ps in pm:
            if L.ln(ps) == 'PropertySource':
                props.append('%s %s' % (L.kidtxt(ps, 'PropertyType', '?').replace('PROPERTY_', ''), L.kidtxt(ps, 'iAmountPerTurn', '?')))
    print('%-40s %-26s visible %s  Y %-8s C %-10s gpp %-28s %s xp %s  tech %s  %s' % (
        t, tx.get(L.kidtxt(e, 'Description', ''), ''), L.kidtxt(e, 'bVisible', '?'), lst('Yields', 'iYield'), lst('Commerces', 'iCommerce'),
        L.kidtxt(e, 'GreatPeopleUnitType', '-'), L.kidtxt(e, 'iGreatPeopleRateChange', '0'), L.kidtxt(e, 'iExperience', '0'),
        L.kidtxt(e, 'TechPrereq', '-'), '; '.join(props)))
