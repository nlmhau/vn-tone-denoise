#!/usr/bin/env bash
# Usage: bash scripts/setup.sh [core|audio|phowhisper]   (run from the repo root; Linux, macOS or WSL2)
#   core        Python env + restore saved results/features into work/   (enough for every analysis script)
#   audio       + FLEURS vi, VIVOS, ESC-50, denoisers, zipformer (~5 GB download, ~14 GB on disk; needed to re-run experiments)
#   phowhisper  + PhoWhisper-small. Gated: accept the terms on its Hugging Face page first, then `hf auth login`
set -euo pipefail; cd "$(dirname "$0")/.."; W=work; mode=${1:-core}; mkdir -p $W/{models,fleurs,vivos,esc,big,wav}
if [ ! -x .venv/bin/python ]; then
  if command -v uv >/dev/null; then uv venv .venv --python 3.13; uv pip install --python .venv/bin/python -r requirements.txt
  else python3 -m venv .venv; .venv/bin/pip install -r requirements.txt; fi
fi
.venv/bin/python scripts/restore_work.py
get(){ [ -s "$2" ] || { echo "download $2"; curl -fL --retry 4 -o "$2.part" "$1"; mv "$2.part" "$2"; }; }
if [ "$mode" = audio ]; then
  B=https://github.com/k2-fsa/sherpa-onnx/releases/download; Z=sherpa-onnx-zipformer-vi-int8-2025-04-20
  get $B/speech-enhancement-models/gtcrn_simple.onnx $W/models/gtcrn.onnx
  get $B/speech-enhancement-models/dpdfnet2.onnx $W/models/dpdfnet2.onnx
  get $B/asr-models/$Z.tar.bz2 $W/models/z.tar.bz2; [ -d $W/models/$Z ] || tar xjf $W/models/z.tar.bz2 -C $W/models
  get https://codeload.github.com/karolpiczak/ESC-50/zip/refs/heads/master $W/esc/esc.zip; ls -d $W/esc/*/audio >/dev/null 2>&1 || (cd $W/esc && unzip -q esc.zip '*/audio/*' '*/meta/esc50.csv')
  get https://storage.googleapis.com/xtreme_translations/FLEURS102/vi_vn.tar.gz $W/fleurs/vi.tar.gz; [ -d $W/fleurs/vi_vn/audio/train ] || tar xzf $W/fleurs/vi.tar.gz -C $W/fleurs
  get https://huggingface.co/datasets/AILAB-VNUHCM/vivos/resolve/main/data/vivos.tar.gz $W/vivos/v.tgz; [ -d $W/vivos/vivos/test ] || tar xzf $W/vivos/v.tgz -C $W/vivos vivos/test
fi
if [ "$mode" = phowhisper ]; then
  if command -v uv >/dev/null; then uv pip install --python .venv/bin/python -r requirements-convert.txt; else .venv/bin/python -m pip install -r requirements-convert.txt; fi
  .venv/bin/hf download vinai/PhoWhisper-small --local-dir $W/models/phow
  .venv/bin/ct2-transformers-converter --model $W/models/phow --output_dir $W/models/phow_ct2 --copy_files tokenizer.json preprocessor_config.json --quantization int8 --force
fi
echo "setup $mode: OK"
