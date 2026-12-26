# Python 3 host for the revision 4 jobs: python -B run4_py3.py <jobs> <out> <stub data>
# (run_py3.py of revision 2 plus the path of the rules module; the script under test is ..\C2C_Sol.py)
import os
import sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "staging", "DM", "Python", "Contrib"))
sys.path.insert(0, HERE)
import ast
import host3
jobs = ast.literal_eval(open(sys.argv[1]).read())
host3.run_jobs(os.path.join(os.path.dirname(HERE), "C2C_Sol.py"), jobs, os.path.abspath(sys.argv[2]), sys.argv[3])
print("written", sys.argv[2])
