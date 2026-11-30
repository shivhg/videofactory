"""Make instrumental music with the ACE-Step 1.5 model (local, free). Run it with the model's own environment:

  cd tools/ext/ACE-Step-1.5 && uv run python ../../make_music.py --caption "..." --seconds 15 --bpm 150 \
      --out-dir ../../../episodes/.../sound/music_takes --takes 3 --seed 11

--bpm fixes the tempo, so beats fall every 60/bpm seconds and can be lined up with the film's cuts.
The model's shortest length is 10 seconds. Each take is saved as take1.wav, take2.wav, ...
"""
import argparse, glob, os, shutil, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ext", "ACE-Step-1.5")
ap = argparse.ArgumentParser()
ap.add_argument("--caption", required=True); ap.add_argument("--seconds", type=float, required=True)
ap.add_argument("--bpm", type=int, default=None); ap.add_argument("--key", default="")
ap.add_argument("--takes", type=int, default=2); ap.add_argument("--seed", type=int, default=11)
ap.add_argument("--steps", type=int, default=8); ap.add_argument("--no-planner", action="store_true",
                help="skip the language model that plans the piece (faster, usually plainer music)")
ap.add_argument("--out-dir", required=True)
a = ap.parse_args()
out_dir = os.path.abspath(a.out_dir); os.makedirs(out_dir, exist_ok=True)
sys.path.insert(0, ROOT); os.chdir(ROOT)

from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music

dit = AceStepHandler()
print("model:", dit.initialize_service(project_root=ROOT, config_path="acestep-v15-turbo", device="auto"))
llm = LLMHandler()
if not a.no_planner:
    print("planner:", llm.initialize(checkpoint_dir=os.path.join(ROOT, "checkpoints"), lm_model_path="acestep-5Hz-lm-1.7B",
                                     backend="mlx", device="auto"))
params = GenerationParams(caption=a.caption, lyrics="[Instrumental]", instrumental=True, bpm=a.bpm, keyscale=a.key,
                          timesignature="4", duration=a.seconds, inference_steps=a.steps, seed=a.seed,
                          thinking=not a.no_planner, use_cot_caption=False)
config = GenerationConfig(batch_size=a.takes, use_random_seed=False, seeds=[a.seed + i for i in range(a.takes)], audio_format="wav")
tmp = os.path.join(out_dir, "_raw"); os.makedirs(tmp, exist_ok=True)
result = generate_music(dit, llm, params, config, save_dir=tmp)
if not result.success:
    sys.exit("music generation failed: %s" % result.error)
for i, audio in enumerate(result.audios, 1):
    dst = os.path.join(out_dir, f"take{i}.wav"); shutil.move(audio["path"], dst)
    print(f"take {i}: seed {audio['params'].get('seed')} -> {dst}")
for leftover in glob.glob(os.path.join(tmp, "*")): os.remove(leftover)
os.rmdir(tmp)
