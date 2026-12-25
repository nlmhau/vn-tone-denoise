#!/bin/bash
# Writes the generated parts of the supplementary material into paper/supp/, in both languages, from the stored result files.
# usage (from the repository root): bash scripts/build_supplement.sh      then: cd paper && latexmk -pdf supplement.tex supplement_vi.tex
# PY names the Python to use (default .venv/bin/python). The figures and tables of earlier versions are drawn in a temporary folder; only the five that the supplement prints are copied.
set -e
PY=${PY:-.venv/bin/python}; T=$(mktemp -d); mkdir -p paper/supp
for l in en vi; do
  $PY code/paper_figs.py . "$T" $l extra > /dev/null
  $PY code/paper_tables.py . "$T" $l extra > /dev/null
  cp "$T/fig_layers_$l.pdf" "$T/fig_example_$l.pdf" "$T/tab_joint_$l.tex" "$T/tab_probes_$l.tex" "$T/tab_tones_$l.tex" paper/supp/
  $PY code/paper_supp.py . paper/supp $l
done
