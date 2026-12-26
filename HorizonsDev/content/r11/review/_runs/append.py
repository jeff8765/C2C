"""append a text file to INTEGRATION_R11.md (keeps the report's own line endings)"""
import io, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'INTEGRATION_R11.md')
s = io.open(sys.argv[1], encoding='utf-8').read()
with io.open(R, 'a', encoding='utf-8') as f:
    f.write(s if s.endswith('\n') else s + '\n')
print('appended %d chars' % len(s))
