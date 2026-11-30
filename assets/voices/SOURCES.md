# Where the voice samples came from

IndicF5 copies the voice in a short reference recording, given with its transcript. The cast in
`series/minchu/cast.json` points at these files. Do not change a file that a posted episode used:
the character's voice would change with it.

| File | What it is | Used for |
|---|---|---|
| `samples/indicf5_official_KAN_F_HAPPY.wav` and `.txt` | The Kannada woman's reference recording and its transcript, published by the IndicF5 makers (AI4Bharat) with their model | The narrator |
| `samples/indicf5_KAN_F_HAPPY_younger.wav` | Made here from the file above by raising its pitch: ffmpeg `asetrate=48000*R,aresample=48000,atempo=1/R` with R = 1.335 (`LEARNINGS.md`, attempt 9). It uses the same transcript | Chukki, and one of the children's voices |
| `samples/indicf5_KAN_F_HAPPY_young.wav` | The same with R = 1.189 | Not used yet |
| `samples/indicf5_KAN_F_HAPPY_older.wav` | The same with R = 0.89: a lower, older-sounding voice (30 Nov 2026) | Shanta, in `series/sukha_samsara/cast.json` |
| `samples/indicf5_bundled_PAN_F_HAPPY.wav` and `.txt` | A Punjabi reference recording that comes with IndicF5, used for the first test | Not used |
| `samples/maya2_official_kn_satvik.wav` | A Kannada sample from Maya Research's own Maya2 material, heard while choosing voices | Not used |
| `reference_sentence_kn.txt` | The sentence every candidate voice read, so they could be compared | Choosing voices |

Minchu, Kitti and the driver are not recordings: they are Microsoft's `kn-IN-GaganNeural` voice
from edge-tts at the pitch and speed written in `cast.json`.
