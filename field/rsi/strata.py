"""Post-selection, paired prompt-length analysis of the burst replay.

Run python field/rsi/strata.py. Uses only tasks.csv from effects.py.
"""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from statistics import median

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "tasks.csv"


def load():
    groups = defaultdict(list)
    identities = set()
    with SOURCE.open(encoding="utf-8", newline="") as file:
        for item in csv.DictReader(file):
            cohort = item["cohort"]
            if (cohort not in {"FreeInference-07", "FreeInference-08"}
                    or item["updated"] != "1" or item["timing"] != "primary"):
                continue
            row = {k: float(v) for k, v in item.items() if k not in ("timing", "cohort")}
            block, job = int(item["block"]), int(item["job"])
            # effects.py uses the next 32 positions after each calibration set.
            key = (cohort, 64 * block + 32 + job)
            assert key not in identities
            identities.add(key)
            assert min(row[k] for k in ("old", "new", "fifo", "deadline", "initial_prompt")) > 0
            assert row["twice"] == (row["new"] > 2 * row["old"])
            assert row["half"] == (row["old"] > 2 * row["new"])
            assert row["newly_late"] == (row["old"] <= row["deadline"] < row["new"])
            assert row["rescued"] == (row["new"] <= row["deadline"] < row["old"])
            groups[cohort, block].append(row)
    assert len(groups) == 65 and len(identities) == 2080
    for rows in groups.values():
        assert len(rows) == 32 and {r["job"] for r in rows} == set(range(32))
        assert len({r["deadline"] for r in rows}) == 1
        rows.sort(key=lambda r: (r["initial_prompt"], r["job"]))
    return dict(sorted(groups.items()))


def outcomes(records, choice):
    def severe(r):
        return r[choice] > 2 * r["old"]

    a = {
        "over_twice": sum(map(severe, records)),
        "under_half": sum(2 * r[choice] < r["old"] for r in records),
        "median_completion_ratio": median(r[choice] / r["old"] for r in records),
        "late": sum(r[choice] > r["deadline"] for r in records),
        "newly_late": sum(r["old"] <= r["deadline"] < r[choice] for r in records),
        "rescued": sum(r[choice] <= r["deadline"] < r["old"] for r in records),
    }
    assert a["late"] == sum(r["old"] > r["deadline"] for r in records) + a["newly_late"] - a["rescued"]
    return a


def summarize(records):
    return {
        "jobs": len(records),
        "calls": int(sum(r["turns"] for r in records)),
        "seed_late": sum(r["old"] > r["deadline"] for r in records),
        "selected": outcomes(records, "new"),
        "fifo_control": outcomes(records, "fifo"),
        "selected_over_twice_and_later_first_start": sum(
            r["new"] > 2 * r["old"] and r["new_start"] > r["old_start"] for r in records),
        "no_longer_over_twice_under_fifo": sum(
            r["new"] > 2 * r["old"] >= r["fifo"] for r in records),
        "newly_over_twice_under_fifo": sum(
            r["fifo"] > 2 * r["old"] >= r["new"] for r in records),
        "selected_newly_late_made_timely_by_fifo": sum(
            r["old"] <= r["deadline"] < r["new"] and r["fifo"] <= r["deadline"] for r in records),
    }


def by_rank(blocks):
    return {f"Q{q + 1}": summarize([r for b in blocks for r in b[8*q:8*q+8]]) for q in range(4)}


def gap(blocks, policy):
    # A matched block contributes eight jobs per extreme quartile.
    def count(rows):
        return sum(r[policy] > 2 * r["old"] for r in rows)

    diffs = [count(b[-8:]) - count(b[:8]) for b in blocks]
    rng = Random(26)
    sampled = sorted(100 * sum(rng.choices(diffs, k=len(diffs))) / (8 * len(diffs))
                     for _ in range(10000))
    return {"Q4_minus_Q1_pp": 100 * sum(diffs) / (8 * len(diffs)),
            "bootstrap_95_pp": [sampled[249], sampled[9749]],
            "more_in_Q4": sum(d > 0 for d in diffs),
            "equal": diffs.count(0),
            "more_in_Q1": sum(d < 0 for d in diffs)}


def main():
    groups = load()
    blocks = list(groups.values())
    quarters = by_rank(blocks)
    totals = summarize([r for b in blocks for r in b])
    assert totals["calls"] == 31893 and totals["selected"]["over_twice"] == 315
    assert totals["selected"]["newly_late"] == 122 and totals["fifo_control"]["over_twice"] == 67
    report = {
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "selection": "FreeInference-07/08, primary simultaneous arrival, updated=1",
        "blocks": len(groups),
        "blocks_by_month": dict(Counter(k[0] for k in groups)),
        "boundary_ties": sum(b[j-1]["initial_prompt"] == b[j]["initial_prompt"]
                             for b in blocks for j in (8, 16, 24)),
        "all": totals,
        "quartiles": quarters,
        "by_month": {m: by_rank([v for k,v in groups.items() if k[0] == m])
                     for m in sorted({k[0] for k in groups})},
        "severe_gap_selected": gap(blocks, "new"),
        "severe_gap_fifo_control": gap(blocks, "fifo"),
    }
    (ROOT / "strata.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(report["severe_gap_selected"], report["severe_gap_fifo_control"])
    for m, result in report["by_month"].items():
        print(m, [(r["jobs"], r["selected"]["over_twice"]) for r in result.values()])


if __name__ == "__main__":
    main()
