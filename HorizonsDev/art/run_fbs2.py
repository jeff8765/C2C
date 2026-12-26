"""Low-memory runner for icons_fbs2 (fewer worker processes)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if __name__ == '__main__':
    from sheet import run
    run('icons_fbs2', os.environ.get('FBS2_PREFIX', 'fbs2'), procs=int(os.environ.get('FBS2_PROCS', '3')))
