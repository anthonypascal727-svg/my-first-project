import csv
import math
import os
from collections import defaultdict

folder = os.path.join(os.path.expanduser("~"), "Documents", "RustLab Ecology")
dune_path = os.path.join(folder, "dune.csv")
env_path = os.path.join(folder, "dune.env.csv")

with open(dune_path, mode="r", newline="", encoding="utf-8") as f:
    dune_rows = list(csv.reader(f))

with open(env_path, mode="r", newline="", encoding="utf-8") as f:
    env_rows = list(csv.reader(f))

dune_header = dune_rows[0]
env_header = env_rows[0]
mgmt_idx = env_header.index("Management")

site_records = []
for d_row, e_row in zip(dune_rows[1:], env_rows[1:]):
    if not d_row or not e_row:
        continue
    vals = [float(x) for x in d_row]
    richness_s = sum(1 for v in vals if v > 0)
    total_cover = sum(vals)

    shannon_h = 0.0
    for v in vals:
        if v > 0:
            p = v / total_cover
            shannon_h -= p * math.log(p)

    hill_n1 = math.exp(shannon_h)

    rec = {}
    for i, col in enumerate(env_header):
        rec[col] = e_row[i]
    rec["richness_S"] = richness_s
    rec["shannon_H"] = shannon_h
    rec["hill_N1"] = hill_n1
    rec["total_cover"] = total_cover
    site_records.append(rec)

grouped = defaultdict(list)
for r in site_records:
    grouped[r["Management"]].append(r)

print("Management summary:")
summary_rows = []
for mgmt in sorted(grouped.keys()):
    rows = grouped[mgmt]
    n = len(rows)
    s_vals = [x["richness_S"] for x in rows]
    h_vals = [x["shannon_H"] for x in rows]
    n1_vals = [x["hill_N1"] for x in rows]
    cov_vals = [x["total_cover"] for x in rows]

    mean_s = sum(s_vals) / n
    mean_h = sum(h_vals) / n
    sd_h = math.sqrt(sum((x - mean_h) ** 2 for x in h_vals) / (n - 1)) if n > 1 else 0.0
    mean_n1 = sum(n1_vals) / n
    mean_cov = sum(cov_vals) / n

    print(
        "  {}: n={}, S_mean={:.2f}, H_mean={:.4f}, H_sd={:.4f}, N1_mean={:.2f}".format(
            mgmt, n, mean_s, mean_h, sd_h, mean_n1
        )
    )
    summary_rows.append({
        "Management": mgmt,
        "n": n,
        "richness_S_mean": round(mean_s, 4),
        "shannon_H_mean": round(mean_h, 4),
        "shannon_H_sd": round(sd_h, 4),
        "hill_N1_mean": round(mean_n1, 4),
        "total_cover_mean": round(mean_cov, 4),
    })

out_sites = os.path.join(folder, "site_diversity_metrics.csv")
with open(out_sites, mode="w", newline="", encoding="utf-8") as f:
    fieldnames = env_header + ["richness_S", "shannon_H", "hill_N1", "total_cover"]
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for r in site_records:
        out_r = dict(r)
        out_r["shannon_H"] = round(out_r["shannon_H"], 6)
        out_r["hill_N1"] = round(out_r["hill_N1"], 6)
        writer.writerow(out_r)

out_summary = os.path.join(folder, "management_diversity_summary.csv")
with open(out_summary, mode="w", newline="", encoding="utf-8") as f:
    s_fields = ["Management", "n", "richness_S_mean", "shannon_H_mean", "shannon_H_sd", "hill_N1_mean", "total_cover_mean"]
    writer = csv.DictWriter(f, fieldnames=s_fields)
    writer.writeheader()
    writer.writerows(summary_rows)

print("Saved site_diversity_metrics.csv and management_diversity_summary.csv")
