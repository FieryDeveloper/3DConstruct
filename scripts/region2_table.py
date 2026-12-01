import json, os
M = ["triposr", "trellis", "hunyuan"]
SETS = ("pilot partnet fiveleg_b chair_3leg chair_fatleg chair_cylleg chair_backtilt chair_tallback shortleg shortleg_b onearm onearm_b "
        "table_5leg table_3leg table_shortleg mug_2handle mug_nohandle lamp_2shade lamp_flipshade faucet_2spout faucet_spoutup "
        "bottle_neckoff bottle_2neck scissors_3blade scissors_longblade eyeglasses_3lens eyeglasses_1lens cultural repair repair_b").split()
def f(v): return " - " if not v else f"{v['mean']:.2f}"
for t in SETS:
    p = f"results/region2/region2_summary_{t}.json"
    if not os.path.exists(p): print(t, "missing"); continue
    S = json.load(open(p))["summary"]
    for k in ("evidence_kept@0.02", "prior_fill@0.02"):
        c = S["calibration"].get(k)
        if not c or c["n_gap_ok"] < max(5, c["n_obj"] // 2): continue
        cells = [" / ".join(f(S[m].get(f"{k}/{x}/norm")) for m in M) for x in "VPOC"]
        n = [max((S[m].get(f"{k}/{x}/norm") or {}).get("n_obj", 0) for m in M) for x in "VPOC"]
        print(f"| {t} | {k.split('@')[0]} | {c['n_gap_ok']}/{c['n_obj']} | {cells[0]} | {cells[1]} | {cells[2]} | {cells[3]} | {'/'.join(map(str,n))} | {c['copy_cf_mean']['mean']:.2f} / {c['copy_canon_mean']['mean']:.2f} |")
