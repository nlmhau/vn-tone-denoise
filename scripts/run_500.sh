#!/usr/bin/env bash
# Re-run or resume the 500-sentence experiment (finished sentences are skipped). Needs: setup.sh audio + phowhisper. ~3 h on 4 CPU cores.
set -euo pipefail; cd "$(dirname "$0")/.."; export OMP_NUM_THREADS=1; J=${1:-4}; P=.venv/bin/python
for k in $(seq 0 $((J-1))); do $P code/prep5.py work $k $J 500 & done; wait
$P code/pho5.py work 500
$P code/big5.py work | tee results/results_500.txt; cp work/big_results.jsonl results/results_500.jsonl
