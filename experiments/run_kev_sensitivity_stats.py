from __future__ import annotations

import csv
import hashlib
import json
import pathlib
from datetime import date, timedelta
from typing import Dict, List

import numpy as np
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES_DIR = ROOT / "experiments" / "results"


def bootstrap_mean_ci(diffs: np.ndarray, n_boot: int = 10000, seed: int = 20261209) -> tuple[float, float, float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diffs), size=(n_boot, len(diffs)))
    means = diffs[idx].mean(axis=1)
    return float(np.mean(diffs)), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def poll_latency_days(d_added: date, h_days: int) -> float:
    # Weekly (h=7) aligns to Monday schedule (1..7 days; Monday->7); general h uses same modulo phase w.r.t. 2021-11-01 anchor
    if h_days == 7:
        wd = d_added.weekday()  # Mon=0..Sun=6
        return float(7 - wd)
    anchor = date(2021, 11, 1)  # Monday
    rem = (d_added - anchor).days % h_days
    return float(h_days - rem)


def main() -> None:
    traces_csv = RES_DIR / "kev_temporal_drift_traces.csv"
    stratum_csv = RES_DIR / "kev_stratum_summary.csv"

    # Load unique CVEs from traces
    cves: Dict[str, Dict] = {}
    baseline_rows: Dict[tuple, Dict] = {}
    with traces_csv.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cid = row["cve_id"]
            if cid not in cves:
                cves[cid] = {
                    "cve_id": cid,
                    "date_added": date.fromisoformat(row["date_added"]),
                    "due_date": date.fromisoformat(row["due_date"]),
                    "year_added": int(row["year_added"]),
                    "weekday": row["weekday"],
                    "patch_window_days": int(row["patch_window_days"]),
                    "window_stratum": row["window_stratum"],
                    "ransomware": row["ransomware"],
                    "forensic_triage": row["forensic_triage"] == "True",
                }
            baseline_rows[(cid, row["policy"])] = row

    cve_list = list(cves.values())
    n = len(cve_list)
    assert n == 1815, f"Expected 1815 unique CVEs, got {n}"

    # Verify baseline reproduction (h=7, d_base=1.0, d_forensic=2.0)
    event_exps = np.array([float(baseline_rows[(c["cve_id"], "event-aware")]["exposure_due_days"]) for c in cve_list])
    poll_exps = np.array([float(baseline_rows[(c["cve_id"], "periodic-poll-7d")]["exposure_due_days"]) for c in cve_list])
    ttl_exps = np.array([float(baseline_rows[(c["cve_id"], "fixed-ttl-30d")]["exposure_due_days"]) for c in cve_list])

    # Check our analytic periodic-poll formula vs baseline CSV
    poll_check = np.array([min(poll_latency_days(c["date_added"], 7), float(c["patch_window_days"])) for c in cve_list])
    max_poll_diff = float(np.max(np.abs(poll_check - poll_exps)))
    print(f"[REPRO] Max periodic-poll-7d diff vs CSV: {max_poll_diff:.2e}")
    if max_poll_diff > 1e-12:
        raise RuntimeError(f"Poll mismatch: {max_poll_diff}")

    # Paired bootstrap CIs and Wilcoxon signed-rank tests (Overall + Strata + Yearly)
    paired_tests: List[Dict] = []

    def add_group_stats(gtype: str, gname: str, mask: np.ndarray) -> None:
        ev = event_exps[mask]
        po = poll_exps[mask]
        tt = ttl_exps[mask]
        diff_ep = ev - po
        diff_et = ev - tt
        m_ep, lo_ep, hi_ep = bootstrap_mean_ci(diff_ep)
        m_et, lo_et, hi_et = bootstrap_mean_ci(diff_et)
        _, wp_ep = stats.wilcoxon(diff_ep) if np.any(diff_ep != 0) else (0.0, 1.0)
        _, wp_et = stats.wilcoxon(diff_et) if np.any(diff_et != 0) else (0.0, 1.0)
        paired_tests.append(
            {
                "group_type": gtype,
                "group_name": gname,
                "n": int(np.sum(mask)),
                "event_mean_exp": float(np.mean(ev)),
                "poll_mean_exp": float(np.mean(po)),
                "ttl_mean_exp": float(np.mean(tt)),
                "diff_ev_minus_poll": m_ep,
                "ci95_lo_ev_poll": lo_ep,
                "ci95_hi_ev_poll": hi_ep,
                "wilcoxon_p_ev_poll": float(wp_ep),
                "diff_ev_minus_ttl": m_et,
                "ci95_lo_ev_ttl": lo_et,
                "ci95_hi_ev_ttl": hi_et,
                "wilcoxon_p_ev_ttl": float(wp_et),
                "event_earlier_vs_poll": int(np.sum(ev < po)),
                "poll_earlier_vs_event": int(np.sum(po < ev)),
                "tie_ev_poll": int(np.sum(ev == po)),
            }
        )

    add_group_stats("overall", "all_kev", np.ones(n, dtype=bool))
    for st in ["urgent_le_7d", "short_8_to_14d", "standard_15_to_21d", "extended_gt_21d"]:
        add_group_stats("window_stratum", st, np.array([c["window_stratum"] == st for c in cve_list]))
    for rw in ["Known", "Unknown"]:
        add_group_stats("ransomware", rw, np.array([c["ransomware"] == rw for c in cve_list]))
    for yr in sorted({c["year_added"] for c in cve_list}):
        add_group_stats("year_added", str(yr), np.array([c["year_added"] == yr for c in cve_list]))

    # Multi-parameter sensitivity grid: h in {1, 3, 7, 14} days vs event_delay_base in {0.25, 1.0, 2.0, 3.0} (+1.0 extra triage for forensic/multi-CWE)
    grid_rows: List[Dict] = []
    windows = np.array([float(c["patch_window_days"]) for c in cve_list])
    triage_extra = np.array([float(baseline_rows[(c["cve_id"], "event-aware")]["latency_days"]) - 1.0 for c in cve_list])

    for h in (1, 3, 7, 14):
        poll_lat = np.array([poll_latency_days(c["date_added"], h) for c in cve_list])
        p_exp = np.minimum(poll_lat, windows)
        p_over = 100.0 * float(np.mean(poll_lat > windows))
        for d_base in (0.25, 1.0, 2.0, 3.0):
            ev_lat = d_base + triage_extra
            e_exp = np.minimum(ev_lat, windows)
            e_over = 100.0 * float(np.mean(ev_lat > windows))
            diff = e_exp - p_exp
            m_diff, lo_diff, hi_diff = bootstrap_mean_ci(diff, n_boot=5000, seed=20261209)
            _, wp = stats.wilcoxon(diff) if np.any(diff != 0) else (0.0, 1.0)
            grid_rows.append(
                {
                    "poll_period_h_days": h,
                    "event_base_delay_days": d_base,
                    "event_forensic_delay_days": d_base + 1.0,
                    "event_mean_exp_days": float(np.mean(e_exp)),
                    "poll_mean_exp_days": float(np.mean(p_exp)),
                    "mean_diff_ev_minus_poll": m_diff,
                    "ci95_lo": lo_diff,
                    "ci95_hi": hi_diff,
                    "wilcoxon_p": float(wp),
                    "event_overdue_pct": e_over,
                    "poll_overdue_pct": p_over,
                    "event_win_rate_pct": 100.0 * float(np.mean(e_exp < p_exp)),
                    "poll_win_rate_pct": 100.0 * float(np.mean(p_exp < e_exp)),
                }
            )

    out_paired = RES_DIR / "kev_paired_stats_and_yearly.csv"
    with out_paired.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(paired_tests[0].keys()))
        w.writeheader()
        w.writerows(paired_tests)

    out_grid = RES_DIR / "kev_parameter_sensitivity.csv"
    with out_grid.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(grid_rows[0].keys()))
        w.writeheader()
        w.writerows(grid_rows)

    out_json = RES_DIR / "kev_sensitivity_summary.json"
    out_json.write_text(
        json.dumps(
            {
                "n_cves": n,
                "paired_tests": paired_tests,
                "sensitivity_grid": grid_rows,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    manifest_path = RES_DIR / "manifest_sha256.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for p in (out_paired, out_grid, out_json):
            manifest[p.name] = {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print("\n=== PAIRED TESTS (OVERALL & YEARLY) ===")
    for r in paired_tests:
        if r["group_type"] in {"overall", "year_added"}:
            print(
                f"{r['group_type']:8s} | {r['group_name']:8s} | n={r['n']:4d} | ev={r['event_mean_exp']:.4f} | poll={r['poll_mean_exp']:.4f} | diff={r['diff_ev_minus_poll']:+.5f} [{r['ci95_lo_ev_poll']:+.5f}, {r['ci95_hi_ev_poll']:+.5f}] | wp={r['wilcoxon_p_ev_poll']:.2e}"
            )
    print("\n=== SENSITIVITY GRID (h vs d_base) ===")
    for r in grid_rows:
        print(
            f"h={r['poll_period_h_days']:2d}d | d={r['event_base_delay_days']:.2f}d | ev={r['event_mean_exp_days']:.4f} | poll={r['poll_mean_exp_days']:.4f} | diff={r['mean_diff_ev_minus_poll']:+.4f} [{r['ci95_lo']:+.4f},{r['ci95_hi']:+.4f}] | ev_over={r['event_overdue_pct']:.2f}% | poll_over={r['poll_overdue_pct']:.2f}%"
        )


if __name__ == "__main__":
    main()
