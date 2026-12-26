#!/bin/sh
# repair pass: apply the edits, build, layout, check (prints violations)
cd "$(dirname "$0")"
python _rep_apply.py > _rep_apply_last.txt || { cat _rep_apply_last.txt; exit 1; }
tail -1 _rep_apply_last.txt
python techweave.py build > _rep_build_last.txt 2>&1 || { echo BUILD FAILED; tail -20 _rep_build_last.txt; exit 1; }
python techweave.py layout > _rep_layout_last.txt 2>&1 || { echo LAYOUT FAILED; tail -20 _rep_layout_last.txt; }
python techweave.py check > _rep_check_last.txt 2>&1
grep -E "^\s*\[|violations" _rep_check_last.txt | head -40
