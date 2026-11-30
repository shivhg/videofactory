#!/bin/bash
# Two tests of a richer look: (A) Wan 3.0 from a busy still with a moving camera, (B) Seedance 2.5 multi-shot from references.
cd "$(dirname "$0")"; PY=../../../tools/.venv/bin/python; HF=../../../tools/hf.py
export HF_KEY_FILE="../../../key.txt"
( $PY $HF run bytedance/seedance-2.5/reference-to-video prompts/seedance_rich_10s.json shots/B_seedance_rich_10s.mp4 2>&1 | grep -v objc | tail -3 > shots/B_seedance.log ) &
$PY $HF run kling-image/v4.0/edit prompts/still_R1_busy_street.json stills/R1_busy_street.png 2>&1 | grep -v objc | tail -1 > stills/R1_busy_street.url
python3 -I - <<'PYEOF'
import json
u=open('stills/R1_busy_street.url').read().strip()
p=("3D animated family film, rich cinematic lighting, lively and full of movement in every part of the frame. Generate single shot. Real-time motion, no slow motion. "
"The bus travels from screen-left to screen-right for the whole shot and never reverses or stops. "
"Low side tracking shot racing alongside the yellow school bus at the same speed, the camera shaking slightly with the speed. The bus races down the busy street, wheels spinning, bouncing on its springs, dust trailing. "
"Buildings, awnings, lamp posts and bunting rush past behind it from right to left. The townspeople on the pavement jump back and point, each in a different way; the fruit seller clutches his cart as oranges roll off it; the small dog runs along barking; the pigeons burst upward and fly across the frame; the bunting flaps in the wind of the passing bus. "
"The frightened children at the windows shout together, loudly and clearly: \"Help! Help! Help!\" "
"Sound: children shouting \"Help!\", engine roar, crowd gasps, pigeons flapping, a dog barking. No music.")
json.dump({"prompt":p,"image_url":u,"duration":5,"resolution":"480p","aspect_ratio":"16:9","generate_audio":True},open('prompts/wan_rich_5s.json','w'),indent=1)
PYEOF
$PY $HF run alibaba/wan-3.0/image-to-video prompts/wan_rich_5s.json shots/A_wan_rich_5s.mp4 2>&1 | grep -v objc | tail -3 > shots/A_wan.log
wait
echo "A:"; cut -c1-200 shots/A_wan.log; echo "B:"; cut -c1-200 shots/B_seedance.log; ls -la shots stills
