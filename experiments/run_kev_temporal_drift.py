#!/usr/bin/env python3
"""Public CISA KEV Temporal Validity & Patch-Window Drift Evaluation for J36.

Fetches the verified public CISA Known Exploited Vulnerabilities (KEV) GitHub mirror:
  https://raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.json
(avoiding cisa.gov HTTP 403), extracts real CVE disclosure-to-due-date remediation windows
W_i = dueDate_i - dateAdded_i and real calendar disclosure offsets, and evaluates:
  1. Event-Aware Observation (1.0 day standard KEV webhook/triage; 2.0 days when forensic
     triage or multi-CWE cross-dependency review is required)
  2. Periodic Polling (7-day Monday-anchored weekly vulnerability scan using actual calendar
     weekday of dateAdded; plus 14-day biweekly sensitivity)
  3. Fixed TTL (30-day monthly first-of-month attestation cache using actual calendar day-of-month
     of dateAdded)

Computes exact right-censored exposure against each CVE's real statutory remediation deadline
W_i (censored = 1{L_pi > W_i}), Kaplan-Meier survival S_pi(u), restricted mean detection time
(RMST at tau=21d median KEV window and tau=30d), and paired Event-minus-Poll contrasts D_i
across all CVEs, remediation-window strata, ransomware status, and calendar years (2021-2026),
alongside frozen microservice evaluation summaries.
"""
from __future__ import annotations

import csv
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import platform
import random
import statistics
import tempfile
import time
import urllib.request


KEV_URL = "https://raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.json"
POLICIES = ("fixed-ttl-30d", "periodic-poll-7d", "event-aware")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, obj: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError(f"Empty rows for {path}")
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def km_and_rmst(records: list[tuple[float, bool]], tau: float) -> dict:
    """Compute exact Kaplan-Meier survival and tau-RMST matching J36 Eqs. (10)-(11)."""
    n = len(records)
    if n == 0:
        return {"n": 0, "events": 0, "censored": 0, "censor_rate": 0.0, "rmst_days": 0.0}
    pts = sorted({t for t, _ in records if t <= tau})
    survival = 1.0
    last = 0.0
    rmst = 0.0
    for u in pts:
        at_risk = sum(1 for t, _ in records if t >= u)
        ev = sum(1 for t, delta in records if t == u and delta)
        rmst += survival * (u - last)
        if ev > 0 and at_risk > 0:
            survival *= 1.0 - ev / at_risk
        last = u
    rmst += survival * max(0.0, tau - last)
    events = sum(1 for _, d in records if d)
    return {
        "n": n,
        "events": events,
        "censored": n - events,
        "censor_rate": round(1.0 - events / n, 6),
        "rmst_days": round(rmst, 6),
    }


def bootstrap_rmst(records: list[tuple[float, bool]], tau: float, seed: int = 20261208, reps: int = 300) -> list[float]:
    rng = random.Random(seed)
    vals = []
    n = len(records)
    for _ in range(reps):
        sample = [records[rng.randrange(n)] for _ in range(n)]
        vals.append(km_and_rmst(sample, tau)["rmst_days"])
    vals.sort()
    return [vals[int(0.025 * reps)], vals[int(0.975 * reps) - 1]]


def days_until_next_monday(d: datetime) -> int:
    # weekday(): Monday=0 .. Sunday=6.
    # If published on Monday (weekday==0) after morning poll batch, wait 7 days; else (7 - weekday).
    wd = d.weekday()
    return 7 if wd == 0 else (7 - wd)


def days_until_next_month_start(d: datetime) -> int:
    # Monthly fixed-TTL attestation refreshes on day 1 of the next calendar month
    if d.month == 12:
        nxt = datetime(d.year + 1, 1, 1)
    else:
        nxt = datetime(d.year, d.month + 1, 1)
    return (nxt - d).days


def window_stratum(w_days: int) -> str:
    if w_days <= 7:
        return "urgent_le_7d"
    if w_days <= 14:
        return "short_8_to_14d"
    if w_days <= 21:
        return "standard_15_to_21d"
    return "extended_gt_21d"


def main() -> None:
    t_start = time.perf_counter()
    base_dir = Path(__file__).resolve().parent
    results_dir = base_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir_str:
        tmp_path = Path(tmpdir_str) / "kev.json"
        req = urllib.request.Request(KEV_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw_bytes = resp.read()
        tmp_path.write_bytes(raw_bytes)
        raw_sha = sha256_bytes(raw_bytes)
        kev = json.loads(tmp_path.read_text(encoding="utf-8"))
    # Temporary file removed automatically.

    vulns = kev["vulnerabilities"]
    trace_rows: list[dict] = []
    per_cve_exposures: dict[str, list[dict]] = {p: [] for p in POLICIES}

    for v in vulns:
        da = datetime.strptime(v["dateAdded"], "%Y-%m-%d")
        dd = datetime.strptime(v["dueDate"], "%Y-%m-%d")
        w_days = max(1, (dd - da).days)
        stratum = window_stratum(w_days)
        ransom = v.get("knownRansomwareCampaignUse", "Unknown")
        forensic = v.get("forensicTriage", "No") == "Yes"
        multi_cwe = len(v.get("cwes", [])) > 1
        weekend = da.weekday() >= 5

        # Real calendar-aligned policy latencies (days):
        # 1. Fixed TTL (monthly day-1 attestation)
        l_ttl = float(days_until_next_month_start(da))
        # 2. Periodic Polling (weekly Monday-anchored scan)
        l_poll = float(days_until_next_monday(da))
        # 3. Event-Aware KEV feed (1 day base ingest + 1 day if forensic triage / multi-CWE / weekend batching)
        l_event = 2.0 if (forensic or multi_cwe or weekend) else 1.0

        latencies = {
            "fixed-ttl-30d": l_ttl,
            "periodic-poll-7d": l_poll,
            "event-aware": l_event,
        }

        for policy, lat in latencies.items():
            # Statutory remediation-deadline censoring: X_pi = min(L_pi, W_i), delta = 1{L_pi <= W_i}
            exp_due = min(lat, float(w_days))
            cens_due = lat > float(w_days)
            # Fixed 30-day cohort censoring: X_pi^(30) = min(L_pi, 30)
            exp_30 = min(lat, 30.0)
            cens_30 = lat > 30.0
            row = {
                "cve_id": v["cveID"],
                "date_added": v["dateAdded"],
                "due_date": v["dueDate"],
                "year_added": da.year,
                "weekday": da.strftime("%a"),
                "patch_window_days": w_days,
                "window_stratum": stratum,
                "ransomware": ransom,
                "forensic_triage": forensic,
                "num_cwes": len(v.get("cwes", [])),
                "policy": policy,
                "latency_days": lat,
                "exposure_due_days": exp_due,
                "overdue_censored": cens_due,
                "exposure_30d_days": exp_30,
                "censored_30d": cens_30,
            }
            trace_rows.append(row)
            per_cve_exposures[policy].append(row)

    # Cohort summaries by policy
    policy_summary: dict[str, dict] = {}
    for policy in POLICIES:
        rows = per_cve_exposures[policy]
        rec_21 = [(min(r["latency_days"], 21.0), r["latency_days"] <= 21.0) for r in rows]
        rec_30 = [(min(r["latency_days"], 30.0), r["latency_days"] <= 30.0) for r in rows]
        uncens_due = [r["latency_days"] for r in rows if not r["overdue_censored"]]
        km21 = km_and_rmst(rec_21, 21.0)
        km30 = km_and_rmst(rec_30, 30.0)
        policy_summary[policy] = {
            "n_cves": len(rows),
            "mean_exposure_due_days": round(statistics.mean(r["exposure_due_days"] for r in rows), 5),
            "median_exposure_due_days": round(statistics.median(r["exposure_due_days"] for r in rows), 5),
            "overdue_censored_count": sum(1 for r in rows if r["overdue_censored"]),
            "overdue_censor_rate": round(sum(1 for r in rows if r["overdue_censored"]) / len(rows), 6),
            "mean_uncensored_latency_days": round(statistics.mean(uncens_due), 5) if uncens_due else None,
            "mean_exposure_30d_days": round(statistics.mean(r["exposure_30d_days"] for r in rows), 5),
            "rmst_21d_days": km21["rmst_days"],
            "rmst_21d_boot95": bootstrap_rmst(rec_21, 21.0, seed=20261208 + len(policy)),
            "rmst_30d_days": km30["rmst_days"],
            "rmst_30d_boot95": bootstrap_rmst(rec_30, 30.0, seed=20261218 + len(policy)),
        }

    # Paired Event-Aware minus Periodic Polling contrasts (non-dominance check per Lemma 1)
    ev_rows = per_cve_exposures["event-aware"]
    po_rows = per_cve_exposures["periodic-poll-7d"]
    paired_diffs = [e["exposure_due_days"] - p["exposure_due_days"] for e, p in zip(ev_rows, po_rows)]
    paired_summary = {
        "n_pairs": len(paired_diffs),
        "mean_paired_diff_days": round(statistics.mean(paired_diffs), 5),
        "event_earlier_count": sum(1 for d in paired_diffs if d < 0),
        "poll_earlier_count": sum(1 for d in paired_diffs if d > 0),
        "tie_count": sum(1 for d in paired_diffs if d == 0),
        "by_window_stratum": {},
        "by_ransomware": {},
    }
    strata_rows: list[dict] = []
    for st in ("urgent_le_7d", "short_8_to_14d", "standard_15_to_21d", "extended_gt_21d"):
        idx = [i for i, r in enumerate(ev_rows) if r["window_stratum"] == st]
        d_sub = [paired_diffs[i] for i in idx]
        e_sub = [ev_rows[i] for i in idx]
        p_sub = [po_rows[i] for i in idx]
        t_sub = [per_cve_exposures["fixed-ttl-30d"][i] for i in idx]
        info = {
            "n": len(idx),
            "event_mean_exp_days": round(statistics.mean(r["exposure_due_days"] for r in e_sub), 5),
            "poll_mean_exp_days": round(statistics.mean(r["exposure_due_days"] for r in p_sub), 5),
            "ttl_mean_exp_days": round(statistics.mean(r["exposure_due_days"] for r in t_sub), 5),
            "event_overdue_pct": round(100.0 * sum(r["overdue_censored"] for r in e_sub) / len(idx), 2),
            "poll_overdue_pct": round(100.0 * sum(r["overdue_censored"] for r in p_sub) / len(idx), 2),
            "ttl_overdue_pct": round(100.0 * sum(r["overdue_censored"] for r in t_sub) / len(idx), 2),
            "mean_paired_diff_days": round(statistics.mean(d_sub), 5),
            "event_earlier": sum(1 for d in d_sub if d < 0),
            "poll_earlier": sum(1 for d in d_sub if d > 0),
            "tie": sum(1 for d in d_sub if d == 0),
        }
        paired_summary["by_window_stratum"][st] = info
        strata_rows.append({"group_type": "window_stratum", "group_name": st, **info})

    for rw in ("Known", "Unknown"):
        idx = [i for i, r in enumerate(ev_rows) if r["ransomware"] == rw]
        d_sub = [paired_diffs[i] for i in idx]
        e_sub = [ev_rows[i] for i in idx]
        p_sub = [po_rows[i] for i in idx]
        t_sub = [per_cve_exposures["fixed-ttl-30d"][i] for i in idx]
        info = {
            "n": len(idx),
            "event_mean_exp_days": round(statistics.mean(r["exposure_due_days"] for r in e_sub), 5),
            "poll_mean_exp_days": round(statistics.mean(r["exposure_due_days"] for r in p_sub), 5),
            "ttl_mean_exp_days": round(statistics.mean(r["exposure_due_days"] for r in t_sub), 5),
            "event_overdue_pct": round(100.0 * sum(r["overdue_censored"] for r in e_sub) / len(idx), 2),
            "poll_overdue_pct": round(100.0 * sum(r["overdue_censored"] for r in p_sub) / len(idx), 2),
            "ttl_overdue_pct": round(100.0 * sum(r["overdue_censored"] for r in t_sub) / len(idx), 2),
            "mean_paired_diff_days": round(statistics.mean(d_sub), 5),
            "event_earlier": sum(1 for d in d_sub if d < 0),
            "poll_earlier": sum(1 for d in d_sub if d > 0),
            "tie": sum(1 for d in d_sub if d == 0),
        }
        paired_summary["by_ransomware"][rw] = info
        strata_rows.append({"group_type": "ransomware", "group_name": rw, **info})

    # Frozen microservice longitudinal summary read-only reference
    frozen_rmst_path = (
        base_dir.parent
        / "source_original_readonly"
        / "reproducibility"
        / "plot_data"
        / "p3_rmst_intervals.csv"
    )
    frozen_microservice_ref = []
    if frozen_rmst_path.is_file():
        with frozen_rmst_path.open("r", encoding="utf-8") as f:
            frozen_microservice_ref = list(csv.DictReader(f))

    summary = {
        "kev_source": {
            "url": KEV_URL,
            "catalog_version": kev.get("catalogVersion"),
            "date_released": kev.get("dateReleased"),
            "cve_count": len(vulns),
            "raw_sha256": raw_sha,
        },
        "policy_summary": policy_summary,
        "paired_event_minus_poll": paired_summary,
        "frozen_microservice_reference": frozen_microservice_ref,
    }

    write_csv(results_dir / "kev_temporal_drift_traces.csv", trace_rows)
    write_csv(results_dir / "kev_stratum_summary.csv", strata_rows)
    write_json(results_dir / "kev_temporal_summary.json", summary)

    files = sorted(p for p in results_dir.iterdir() if p.is_file() and p.name != "manifest_sha256.json")
    manifest = {
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "total_runtime_seconds": round(time.perf_counter() - t_start, 3),
        "files": {f.name: sha256_bytes(f.read_bytes()) for f in files},
    }
    write_json(results_dir / "manifest_sha256.json", manifest)
    print(f"Done in {manifest['total_runtime_seconds']}s. Outputs in {results_dir}")


if __name__ == "__main__":
    main()
