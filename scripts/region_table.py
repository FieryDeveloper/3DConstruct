"""One markdown table of Metric A across all sets: data/outputs/region_summary_*.json -> results/region/region_table.md"""
import glob
import json
import os

TAU = 0.02
os.makedirs("results/region", exist_ok=True)
lines = [f"Metric A at tau = {TAU} (2% of object size). Each cell: mean over objects (seeds averaged). "
         "V-C / O-C = paired difference against the same model's output for the normal object (C). "
         "* = 95% CI excludes 0.", ""]
for metric, title in (("evidence_kept", "Added part rebuilt (evidence kept)"), ("prior_fill", "Removed part put back (prior fill)")):
    lines += [f"### {title}", "", "| Set | Model | n obj | V | P | O | C | V-C | O-C |", "|---|---|---|---|---|---|---|---|---|"]
    for f in sorted(glob.glob("data/outputs/region_summary_*.json")):
        if f.endswith("_test.json"):
            continue
        d = json.load(open(f))
        for model, s in d["summary"].items():
            k = f"{metric}@{TAU}"
            if not s.get(f"{k}/V"):
                continue

            def cell(c):
                x = s.get(f"{k}/{c}")
                if not x:
                    return "-"
                star = "*" if "-" in c and (x["ci95"][0] > 0 or x["ci95"][1] < 0) else ""
                return f"{x['mean']:+.2f}{star}" if "-" in c else f"{x['mean']:.2f}"
            lines.append(f"| {d['tag']} | {model} | {s[f'{k}/V']['n_obj']} | " + " | ".join(cell(c) for c in ("V", "P", "O", "C", "V-C", "O-C")) + " |")
    lines.append("")
open("results/region/region_table.md", "w").write("\n".join(lines))
print("\n".join(lines))
