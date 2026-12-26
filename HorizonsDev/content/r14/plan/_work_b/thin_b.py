"""List pack techs in the census thin columns with their ordinary building counts.  python thin_b.py out"""
import csv
import os
import sys

OUT = sys.argv[1]
THIN = [40, 45, 46, 52, 57, 58, 59, 60, 65, 68, 74, 75, 76, 77, 86] + list(range(89, 96)) + [102, 108] + list(range(113, 120)) + \
    [122, 126, 129, 133, 136, 137, 146, 150, 151, 165, 166]
R = list(csv.DictReader(open(os.path.join(OUT, 'techs_b.tsv'), encoding='utf-8'), delimiter='\t'))
n = 0
with open(os.path.join(OUT, 'thin_techs_b.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('col\tera\ttype\tname\tsrc\tbatch\tglobal\tn_ord\tn_ww\tn_nw\tord_names\n')
    for r in R:
        if int(r['col']) in THIN and r['dis'] == '0':
            f.write('\t'.join(r[k] for k in ['col', 'era', 'type', 'name', 'src', 'batch', 'global', 'n_ord', 'n_ww', 'n_nw', 'ord_names']) + '\n')
            if r['src'] == 'pack':
                n += 1
print('pack thin techs', n)
