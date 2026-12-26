# reviewer r17-rev3: print the source sentences around claimed facts (read only)
import os, re, sys
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
Q = [
    ('Savings_bank', r'1801|1816|1818|1819|Ruthwell|1861'),
    ('Henry_Duncan_minister_', r'success|Act of|act of'),
    ('North_West_Mounted_Police', r'1873|Cypress|March West'),
    ('School_of_Musketry', r'1849|1853|1854|1855|yards|Hay'),
    ("Freedmen_s_Bureau", r'90,000|five million|\$5|Hampton|March 3'),
    ('Steam_hammer', r'1784|1839|1840|1842|Creusot|Patricroft'),
    ('SS_Great_Eastern', r'1852|692|1899|4,000|Babe|1889|floating city'),
    ('Manchester_Steam_Users_Association', r'.'),
    ('Boiler_explosion', r'500|700|Fairbairn|1854|1855|insurance'),
    ('Union_Army_Balloon_Corps', r'June 1[0-9], 1861|telegraph|seven|1863'),
    ('Royal_Aircraft_Establishment', r'1905|1906|Cody|1908|1912'),
    ('Mersey_Docks_and_Harbour_Board', r'1709|1857|1858|Birkenhead|politicians|users'),
    ('London_Salvage_Corps', r'1842|1833|1861|1865|1866|disband|198'),
    ('Tire', r'Thomson|Dunlop|241|1895|1892|May Street'),
    ('James_Young_chemist_', r'1847|1848|1850|1851|1856|Meldrum|lubricat'),
    ('Ignacy_Lukasiewicz', r'Golden Star|1853|1854|1856|street lamp|wealth|2020|Monument|spa|oldest'),
    ('Nicolaus_Otto', r'1860|1864|1867|1869|1875|634|1876|headroom|metre'),
    ('Bertha_Benz', r'1886|1888|39|ligroin|garter|hat pin|leather|106|gear|thirteen|fifteen|Richard|Eugen'),
    ('Bertha_Benz_Memorial_Route', r'2008'),
    ('Karl_Schapper', r'Fein|1839|1840|Educational|Harney|1847|Manifesto'),
    ('Das_Kapital', r'Meissner|1,000|four years|1872|1885|1894|most influential'),
    ('Ben_Nevis', r'Wragge|Inclement|1883|1904|fog|hotel|Wilson|Meteorological Society'),
    ('Bakelite', r'1872|Yonkers|1907|1909|thousand'),
    ('Linoleum', r'1855|1860|1863|1864|Staines|Kirkcaldy|1877'),
    ('Barbed_wire', r'DeKalb|1873|1874|Haish|Washburn|Winner|grindstone'),
    ('Girton_College', r'1862|1869|Hitchin|Benslow|1948|honours|Tripos'),
    ('Gertie_the_Dinosaur', r'flip|1911|dinosaur|keyframe|Registry|Library of Congress|live-action'),
    ('Die_Brucke', r'1905|1906|linocut|lino|Durer|D.rer|museum|Museum|1913|portfolio'),
    ('Jewel_bearing', r'1704|Verneuil|1902|half|friction|decades'),
    ('Royal_Economic_Society', r'1889|1890|1891|Foxwell|Marshall|1902|1871'),
    ('Johan_Hjort', r'1900|Michael Sars|1902|1914|1909|1910|actuar|Murray'),
    ('Wilhelm_Ostwald', r'1887|1906|Noyes|Whitney|Ikeda|1909|mole|Perrin|Brownian'),
    ('Torrens_title', r'1858|Hubbe|guarantee|conclusive'),
    ('Credit_Foncier_de_France', r'1852|Wolowski|Branicki|2019|monopoly|communes'),
]
only = sys.argv[1:]
for f, rx in Q:
    if only and f not in only:
        continue
    p = os.path.join(SRC, f + '.txt')
    if not os.path.exists(p):
        print('== %s MISSING' % f); continue
    s = open(p, encoding='utf-8', errors='replace').read()
    sents = re.split(r'(?<=[.!?])\s+', s)
    print('== ' + f)
    seen = 0
    for x in sents:
        if re.search(rx, x):
            print('  - ' + x.strip()[:260].encode('ascii', 'replace').decode())
            seen += 1
            if seen > 14:
                break
