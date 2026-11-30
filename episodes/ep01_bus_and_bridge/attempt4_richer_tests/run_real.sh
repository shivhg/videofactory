#!/bin/bash
# Photorealistic test: four realistic stills made from the cartoon stills (same layout), then two Wan 3.0 clips from them.
cd "$(dirname "$0")"; PY=../../../tools/.venv/bin/python; HF=../../../tools/hf.py
export HF_KEY_FILE="../../../key.txt"
for n in real_street_bus real_kids_closeup real_bridge_high real_bus_bridge_side; do
  ( $PY $HF run kling-image/v4.0/edit prompts/still_$n.json stills/$n.png 2>&1 | grep -v objc | tail -1 > stills/$n.url ) &
done
wait
for n in real_street_bus real_kids_closeup; do
  python3 -I - "$n" <<'PYEOF'
import json,sys
n=sys.argv[1]; v=json.load(open('prompts/real_videos.json'))[n]
u=open(f'stills/{n}.url').read().strip()
json.dump({"prompt":v[1],"image_url":u,"duration":v[0],"resolution":"480p","aspect_ratio":"16:9","generate_audio":True},open(f'prompts/wan_{n}.json','w'),indent=1)
PYEOF
  ( $PY $HF run alibaba/wan-3.0/image-to-video prompts/wan_$n.json shots/C_wan_$n.mp4 2>&1 | grep -v objc | tail -2 > shots/C_wan_$n.log ) &
done
wait
for f in stills/real_*.url shots/C_*.log; do echo "$f: $(cut -c1-120 $f | tail -1)"; done; ls -la stills shots
