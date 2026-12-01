"""Pre-flight checks for wave 4 (used by scripts/preflight_wave4.sbatch).

  preflight_compare.py <chk tag> <base subset file>   compare a *_chk dose build with its base set (same ids, part, sign)
  preflight_compare.py --mvtest m6|region2             the synthetic two-view tag must give M == V and N == O
"""
import json
import os
import sys

if sys.argv[1] == "--mvtest":
    if sys.argv[2] == "m6":
        s = json.load(open("data/outputs/m6_summary_mvtest.json"))["summary"]["trellis"]
        vals = {c: round(s[f"pdr_norm/{c}"]["mean"], 4) for c in "VMNOC" if f"pdr_norm/{c}" in s}
        print("m6_eval pdr_norm:", vals)
        ok = abs(s["pdr_norm/M"]["mean"] - s["pdr_norm/V"]["mean"]) < 1e-9 and abs(s["pdr_norm/N"]["mean"] - s["pdr_norm/O"]["mean"]) < 1e-9
        print("m6_eval M==V and N==O:", ok)
    else:
        s = json.load(open("data/outputs/region2_summary_mvtest.json"))["summary"]["trellis"]
        k = "prior_fill@0.02"
        vals = {c: (round(s[f"{k}/{c}"]["mean"], 4) if s.get(f"{k}/{c}") else None) for c in "VMNOC"}
        print("score_region", k, vals)
        print("score_region M==V and N==O:", vals["M"] == vals["V"] and vals["N"] == vals["O"] and vals["M"] is not None)
    sys.exit(0)

chk, base = sys.argv[1], sys.argv[2]
ids = open(f"configs/subsets/{chk}.txt").read().split()
base_ids = open(base).read().split()
base_tag = os.path.basename(base)[:-4]
same = 0
for i in ids:
    a = json.load(open(f"data/built/{chk}/{i}/record.json"))["spec"]["params"]
    b = json.load(open(f"data/built/{base_tag}/{i}/record.json"))["spec"]["params"]
    ok = a.get("index") == b.get("index")
    if "angle_deg" in a:
        ok = ok and (a["angle_deg"] > 0) == (b["angle_deg"] > 0)
    if "offset" in a:
        ok = ok and (a["offset"][0] > 0) == (b["offset"][0] > 0)
    same += ok
print(f"{chk}: {len(ids)} built of {len(base_ids)} base objects; all ids in base: {set(ids) <= set(base_ids)}; "
      f"same part and sign as base: {same}/{len(ids)}")
