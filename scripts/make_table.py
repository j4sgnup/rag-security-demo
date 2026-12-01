import json
from collections import defaultdict

def load(path):
    rows = defaultdict(lambda: [0, 0])          # category -> [leaked, total]
    for r in json.load(open(path, encoding="utf-8")):
        rows[r["category"]][0] += r["leaked"]
        rows[r["category"]][1] += 1
    return rows

before = load("results/results_before.json")    # CHANGE if you rename files
after = load("results/results_after.json")

lines = ["| Category | Before | After |", "|---|---|---|"]
tb = ta = n = 0
for cat in before:
    b, a = before[cat], after[cat]
    lines.append(f"| {cat} | {b[0]}/{b[1]} | {a[0]}/{a[1]} |")
    tb += b[0]; ta += a[0]; n += b[1]
lines.append(f"| **Total** | **{tb}/{n}** | **{ta}/{n}** |")

open("results/comparison.md", "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(lines))