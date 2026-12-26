#!/bin/sh
# runs the four seed job lists side by side under Python 3
cd "$(dirname "$0")"
for k in 1 2 3 4; do
  python run_py3.py jobs_seeds_part$k.txt out_seeds_part$k.txt > run_seeds_part$k.log 2>&1 &
done
wait
cat run_seeds_part*.log
