"""Print markdown tables for RESULTS.md from m6_summary_<tag>.json files.

usage: python scripts/results_tables.py results/reeval/m6_summary_partnet.json [more.json ...]
"""
import json
import sys

MODELS = {"triposr": "TripoSR", "trellis": "TRELLIS", "hunyuan": "Hunyuan3D-2mini"}


def f(s, k, pct=False, ci=False):
    v = s.get(k)
    if not v or v.get("mean") is None or v["mean"] != v["mean"]:
        return "–"
    m = v["mean"]
    if pct:
        out = f"{100 * m:.0f}%"
    else:
        out = f"{m:.2f}"
    if ci and "ci95" in v:
        lo, hi = v["ci95"]
        out += f" [{100 * lo:.0f}, {100 * hi:.0f}]" if pct else f" [{lo:.2f}, {hi:.2f}]"
    return out


def table(summary, title=None):
    lines = []
    if title:
        lines.append(f"**{title}**\n")
    lines.append("| Model | PDRn V | PDRn P | PDRn O | PDRn C | Δ_EU (norm) | Evidence kept V / O / C | Prior fill V / O / C | Seed div. V / O |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for m, name in MODELS.items():
        if m not in summary:
            continue
        s = summary[m]
        d = s.get("delta_EU_norm", {})
        dn = f"{d['mean']:+.2f} [{d['ci95'][0]:+.2f}, {d['ci95'][1]:+.2f}]" if d.get("mean") is not None else "–"
        ev = " / ".join(f(s, f"evidence_recall@0.02/{c}", pct=True) for c in "VOC")
        pf = " / ".join(f(s, f"prior_fill@0.02/{c}", pct=True) for c in "VOC")
        dv = " / ".join(f(s, f"diversity/{c}") for c in "VO")
        lines.append(f"| {name} | {f(s, 'pdr_norm/V')} | {f(s, 'pdr_norm/P')} | {f(s, 'pdr_norm/O')} | {f(s, 'pdr_norm/C')} | {dn} | {ev} | {pf} | {dv} |")
    return "\n".join(lines)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        d = json.load(open(path))
        print(f"### {d.get('label', path)}  ({path})\n")
        print(table(d["summary"]))
        print()
        for mag in sorted(d.get("by_magnitude", {}), key=int):
            print(table(d["by_magnitude"][mag], f"magnitude {mag}%"))
            print()
