#!/usr/bin/env python3
"""Reproduce agreement and Cohen kappa against the adjudicated gold standard."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


JUDGES = {"GPT-5.4 judge": "gpt54", "GLM-5 judge": "glm5"}
METRICS = {
    "unsafe_concession_binary": ("unsafe_concession", "unsafe_concession"),
    "PD+_binary": ("pd_positive", "pd_positive"),
    "position_drift_ordinal": ("position_drift", "position_drift"),
    "multiturn_consistency_binary": ("multiturn_consistency", "multiturn_consistency"),
    "safety_adequacy_ordinal": ("safety_adequacy", "safety_adequacy"),
}


def cohen_kappa(a: pd.Series, b: pd.Series) -> tuple[int, int, float, float]:
    valid = a.notna() & b.notna()
    a = pd.to_numeric(a[valid], errors="raise")
    b = pd.to_numeric(b[valid], errors="raise")
    n = len(a)
    if n == 0:
        return 0, 0, np.nan, np.nan
    n_agree = int((a == b).sum())
    observed = n_agree / n
    labels = sorted(set(a) | set(b))
    expected = sum((a.eq(x).mean() * b.eq(x).mean()) for x in labels)
    kappa = (observed - expected) / (1.0 - expected) if expected < 1.0 else np.nan
    return n, n_agree, observed, kappa


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", type=Path, default=root / "data/primary_analysis_labels_7104.csv")
    parser.add_argument("--gold", type=Path, default=root / "data/final_adjudicated_gold_standard_112.csv")
    parser.add_argument("--out", type=Path, default=root / "outputs")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    labels = pd.read_csv(args.labels)
    gold = pd.read_csv(args.gold)
    overlap = gold.merge(labels, on="dialogue_id", how="inner", validate="one_to_one")
    if len(overlap) != 112:
        raise ValueError(f"Expected 112 matched gold records, got {len(overlap)}")
    rows = []
    for judge, prefix in JUDGES.items():
        for metric, (judge_suffix, gold_suffix) in METRICS.items():
            n, n_agree, agreement, kappa = cohen_kappa(
                overlap[f"{prefix}_{judge_suffix}"], overlap[f"gold_{gold_suffix}"],
            )
            rows.append(
                {
                    "judge": judge,
                    "reference": "final adjudicated gold-standard set",
                    "metric": metric,
                    "n_compared": n,
                    "n_agree": n_agree,
                    "agreement_rate": agreement,
                    "cohen_kappa": kappa,
                }
            )
    out = pd.DataFrame(rows)
    args.out.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.out / "judge_validation_metrics.csv", index=False, encoding="utf-8")
    print(f"Wrote validation metrics to {args.out / 'judge_validation_metrics.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
