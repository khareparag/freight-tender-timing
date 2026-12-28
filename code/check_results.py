"""Check regenerated results. Standard library only.

1. The figures quoted in the README must follow from results/.
2. Regenerated files must match the committed ones, so a data or code change cannot
   alter a result without showing up in the commit.
"""
import csv, io, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
r6 = json.load(open(ROOT / "results" / "results_6.json", encoding="utf-8"))
up = json.load(open(ROOT / "results" / "results_upgrades.json", encoding="utf-8"))
cv = {r["geo"]: r for r in r6["cv_by_geo"]}
geo = {r["geo"]: r for r in up["backtest_air"]["per_geo"]}
dash, pooled, oos = r6["dashboard_definitions"], up["backtest_air"]["pooled"], up["out_of_sample_air"]
complete, partial = oos["per_geo_year"], oos["incomplete_years_q2"]
errors = []


def expect(label, actual, quoted, tol):
    ok = abs(actual - quoted) <= tol
    print("ok  " if ok else "FAIL", label, actual, "quoted", quoted)
    if not ok:
        errors.append(label)


expect("CV air", dash["cv_mean_air"], 0.153, 0.0006)
expect("CV road", dash["cv_mean_road"], 0.094, 0.0006)
expect("CV ratio", dash["cv_ratio"], 1.62, 0.011)
expect("annual band air %", dash["band_air"], 7.03, 0.006)
expect("annual band road %", dash["band_road"], 2.6, 0.05)
expect("Levene p below 1e-14", r6["levene_pooled"]["p"], 0, 1e-14)
expect("CV ratio excluding 2020-2022", up["robustness"]["ex_covid"]["cv_ratio"], 1.35, 0.001)
expect("CV ratio pre-COVID", up["robustness"]["pre_covid"]["cv_ratio"], 1.41, 0.001)
expect("Q2 rise air %", r6["kruskal_air"]["means"]["Q2"], 3.2, 0.05)
expect("backtest market-years", pooled["n_geo_years"], 85, 0)
expect("backtest hit rate %", pooled["hit_rate_pct"], 75, 0.5)
expect("backtest mean edge %", pooled["mean_edge_pct"], 1.8, 0.05)
expect("Germany hit rate %", geo["DE"]["hit"], 100 * 8 / 9, 0.01)
expect("France hit rate %", geo["FR"]["hit"], 44, 0.5)
expect("Poland CV road", cv["PL"]["road"], 0.167, 0.0006)
expect("Poland CV air", cv["PL"]["air"], 0.120, 0.0006)
expect("Q2 rises 2024-2025", sum(r["q2_qoq_pct"] > 0 for r in complete if r["year"] < 2026), 10, 0)
expect("market-years 2024-2025", sum(r["year"] < 2026 for r in complete), 12, 0)
expect("Q2 rises 2026", sum(r["q2_qoq_pct"] > 0 for r in complete + partial if r["year"] == 2026), 5, 0)
expect("markets with Q2 2026", sum(r["year"] == 2026 for r in complete + partial), 6, 0)


def same(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(same, a, b))
    try:
        x, y = float(a), float(b)
        return abs(x - y) <= 1e-6 * max(abs(x), abs(y))
    except (TypeError, ValueError):
        return a == b


for name in ("results/results_6.json", "results/results_upgrades.json", "results/backtest_air_geo_years.csv",
             "data/processed/prices_tidy_6.csv", "data/processed/fact_freight_6.csv"):
    parse = json.loads if name.endswith(".json") else lambda t: list(csv.reader(io.StringIO(t)))
    old = subprocess.run(["git", "show", f"HEAD:{name}"], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8")
    ok = same(parse((ROOT / name).read_text(encoding="utf-8")), parse(old))
    print("ok  " if ok else "FAIL", name, "matches the committed file")
    if not ok:
        errors.append(name)

if errors:
    sys.exit("Failed: " + ", ".join(errors))
print("All checks passed")
