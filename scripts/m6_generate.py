"""M6 generation: one model over all renders (<oid>_<cond>.png) x seeds -> data/outputs/<model>_<tag>/s<seed>/."""
import argparse
import glob
import os
import sys
import time

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True, choices=["triposr", "trellis", "hunyuan"])
ap.add_argument("--renders", default="data/renders/pilot_chair_5leg/_flat")
ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
ap.add_argument("--tag", default="pilot", help="output set name: data/outputs/<model>_<tag>/")
args = ap.parse_args()
images = sorted(glob.glob(os.path.join(args.renders, "*.png")))
out_root = f"data/outputs/{args.model}_{args.tag}"

if args.model == "triposr":
    import torch
    from baselines.triposr.run_triposr import TSR, preprocess
    model = TSR.from_pretrained("stabilityai/TripoSR", config_name="config.yaml", weight_name="model.ckpt")
    model.renderer.set_chunk_size(8192)
    model.to("cuda")

    def gen(img_path, seed):
        with torch.no_grad():
            codes = model([preprocess(img_path)], device="cuda")
        return model.extract_mesh(codes, True, resolution=256)[0]
    seeds = [0]  # feed-forward and deterministic: extra seeds would be identical
elif args.model == "trellis":
    from baselines.trellis.run_trellis import generate, load_pipeline
    pipe = load_pipeline()

    def gen(img_path, seed):
        return generate(pipe, Image.open(img_path), seed=seed)[0]
    seeds = args.seeds
else:
    from baselines.hunyuan.run_hunyuan import generate, load_pipeline
    pipe = load_pipeline()

    def gen(img_path, seed):
        return generate(pipe, Image.open(img_path), seed=seed)
    seeds = args.seeds

for seed in seeds:
    d = os.path.join(out_root, f"s{seed}")
    os.makedirs(d, exist_ok=True)
    for p in images:
        name = os.path.splitext(os.path.basename(p))[0]
        out = os.path.join(d, f"{name}.glb")
        if os.path.exists(out):
            continue
        t = time.time()
        gen(p, seed).export(out)
        print(f"{args.model} s{seed} {name}: {time.time() - t:.1f}s", flush=True)
print("GENERATION_DONE", args.model)
