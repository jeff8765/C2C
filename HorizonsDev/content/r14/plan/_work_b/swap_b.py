"""One-off name swaps after check_b.py round 1 (names found taken or too close)."""
import os

PLAN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SW = {
    'infill_r14.tsv': [
        ('Water Board\telected polder authority (Dutch waterschap, 13th c.)', "Dike Reeve's Court\tcourt of the dike reeve and heemraden running a polder water board (Dutch waterschap, 13th c.)"),
        ('Orangery\theated gallery for citrus trees at a court (17th-18th c.)\tculture; happiness', 'Masquing House\thall built for court masques (Whitehall, 1637)\tculture; happiness; great artist points'),
        ('Nautical Almanac Office\toffice computing lunar tables for navigators (1767)', 'Board of Longitude Office\tboard rewarding and testing longitude methods (1714); published the Nautical Almanac from 1767'),
        ('Wafer Fab\tclean-room factory making silicon wafers into chips\tproduction; research\tneeds Photomask Shop', 'Chip Packaging Plant\tplant bonding and sealing chips into packages\tproduction; commerce\tneeds Photomask Shop'),
        ('Think Tank\tindependent policy research institute', 'Strategic Studies Institute\tinstitute modelling conflict and bargaining (1950s-60s)'),
        ('Fertility Clinic\tclinic treating infertility', 'Assisted Conception Unit\thospital unit for infertility treatment (IVF from 1978)'),
        ('Market Research Bureau\tbureau surveying buyers\tcommerce', 'Exit Poll Centre\tcentre polling voters leaving the booth\thappiness; less unhappiness from government'),
        ('Sample Receiving Facility\tsealed laboratory for returned extraterrestrial samples (Lunar Receiving Laboratory 1969; Mars proposals)', 'Sample Curation Facility\tclean store and lab for extraterrestrial samples (NASA astromaterials curation, 1969 on)'),
        ('Data Embassy\tstate data centre abroad with embassy status (Estonia 2017)', 'Digital Continuity Office\toffice keeping state records running in a crisis (government digital continuity)'),
        ('Police Gazette Office\toffice printing wanted notices (Hue and Cry, 1772)', 'Hue and Cry Office\toffice printing wanted notices (Hue and Cry, 1772)'),
        ('Interceptor Battery\tbattery of anti-missile interceptors', 'Anti-Ballistic Missile Battery\tbattery of anti-missile interceptors (1970s on)'),
    ],
    'civics_r14.tsv': [
        ('CIVIC_HZ_LEGAL_AID\tLegal Aid\t', 'CIVIC_HZ_RIGHT_TO_COUNSEL\tRight to Counsel\t'),
        ('CIVIC_HZ_OMBUDSMAN\tOmbudsman\t', 'CIVIC_HZ_PARLIAMENTARY_OMBUDSMAN\tParliamentary Ombudsman\t'),
        ('CIVIC_HZ_GROSS_NATIONAL_HAPPINESS\tGross National Happiness\tTECH_PLANETARY_ECONOMICS\t148\tBhutan: Fourth King\'s phrase 1970s, GNH index from 2008',
         'CIVIC_HZ_WELLBEING_BUDGET\tWellbeing Budget\tTECH_PLANETARY_ECONOMICS\t148\tNew Zealand Wellbeing Budget 2019; Bhutan GNH index 2008 as forerunner'),
    ],
}
for fn, pairs in SW.items():
    p = os.path.join(PLAN, fn)
    s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        if a not in s:
            print('NOT FOUND in', fn, ':', a[:50])
        s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('done')
