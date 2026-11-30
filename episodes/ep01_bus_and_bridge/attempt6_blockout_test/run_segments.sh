#!/bin/bash
# usage: run_segments.sh seg2 seg3   -- renders each named segment from prompts/NAME.json into segments/NAME.mp4
cd "$(dirname "$0")"; PY=../../../tools/.venv/bin/python; HF=../../../tools/hf.py
export HF_KEY_FILE="../../../key.txt"
for n in "$@"; do
  [ -f segments/$n.mp4 ] && mkdir -p segments/earlier_takes && mv segments/$n.mp4 segments/earlier_takes/${n}_$(date +%H%M%S).mp4
  ( $PY $HF run bytedance/seedance-2.5/reference-to-video prompts/$n.json segments/$n.mp4 2>&1 | grep -v objc | tail -3 > segments/$n.log ) &
done
wait
for n in "$@"; do echo "$n: $(cut -c1-110 segments/$n.log | head -2 | tr '\n' ' ')"; done; ls -la segments
