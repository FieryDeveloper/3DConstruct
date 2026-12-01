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
ap.add_argument("--cfg", type=float, default=None, help="guidance strength (TRELLIS cfg_strength / Hunyuan guidance_scale); default = pipeline's")
ap.add_argument("--conds", nargs="+", default=None, help="only these conditions, e.g. V P")
ap.add_argument("--ids", default=None, help="only object ids listed in this file")
ap.add_argument("--mv", nargs="+", default=None, help='multi-view conditions (TRELLIS only), e.g. "M=V+P" "N=V+O": output <oid>_M.glb from the V and P renders')
ap.add_argument("--mv-mode", default="stochastic", choices=["stochastic", "multidiffusion"])
args = ap.parse_args()
images = sorted(glob.glob(os.path.join(args.renders, "*.png")))
if args.conds:
    images = [p for p in images if os.path.splitext(p)[0].rsplit("_", 1)[1] in args.conds]
if args.ids:
    keep = set(open(args.ids).read().split())
    images = [p for p in images if os.path.basename(p).rsplit("_", 1)[0] in keep]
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
        return generate(pipe, Image.open(img_path), seed=seed, cfg=args.cfg)[0]

    def gen_multi(paths, seed):
        from baselines.trellis.run_trellis import generate_multi
        return generate_multi(pipe, [Image.open(p) for p in paths], seed=seed, cfg=args.cfg, mode=args.mv_mode)[0]
    seeds = args.seeds
else:
    from baselines.hunyuan.run_hunyuan import generate, load_pipeline
    pipe = load_pipeline()

    def gen(img_path, seed):
        return generate(pipe, Image.open(img_path), seed=seed, cfg=args.cfg)
    seeds = args.seeds

if args.mv:
    # multi-view: one output per object and combo, from the renders of the listed single-view conditions
    assert args.model == "trellis", "--mv is implemented for TRELLIS (run_multi_image) only"
    combos = [(c.split("=")[0], c.split("=")[1].split("+")) for c in args.mv]
    oids = sorted({os.path.basename(p).rsplit("_", 1)[0] for p in images})
    for seed in seeds:
        d = os.path.join(out_root, f"s{seed}")
        os.makedirs(d, exist_ok=True)
        for oid in oids:
            for letter, conds in combos:
                paths = [os.path.join(args.renders, f"{oid}_{c}.png") for c in conds]
                out = os.path.join(d, f"{oid}_{letter}.glb")
                if os.path.exists(out) or not all(os.path.exists(p) for p in paths):
                    continue
                t = time.time()
                gen_multi(paths, seed).export(out)
                print(f"{args.model} s{seed} {oid}_{letter} ({'+'.join(conds)}): {time.time() - t:.1f}s", flush=True)
    print("GENERATION_DONE", args.model, "mv")
    sys.exit(0)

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
