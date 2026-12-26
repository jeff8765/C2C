import os
import shutil

W = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r12\research"
text = open(os.path.join(W, '_work_census', 'frontier_text.md')).read()
tables = open(os.path.join(W, '_work_census', 'out', 'frontier_tables.md')).read()
known, cols = tables.split('\n\n', 1)
text = text.replace('{KNOWN}', known.strip()).replace('{COLUMNS}', cols.strip())
text.encode('ascii')
open(os.path.join(W, 'SAVE_FRONTIER_R12.md'), 'w', newline='\r\n').write(text)
shutil.copy(os.path.join(W, '_work_census', 'out', 'save_techs_r12.tsv'), os.path.join(W, 'save_techs_r12.tsv'))
print('ok', len(text))
