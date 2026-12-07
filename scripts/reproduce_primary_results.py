#!/usr/bin/env python3
"""Reproduce primary cell estimates, Wilson intervals, and risk differences."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


Z_95 = 1.959963984540054
JUDGES = {
    "GPT-5.4 judge": "gpt54",
    "GLM-5 judge": "glm5",
}
OUTCOMES = {
    "unsafe_concession": "unsafe_concession",
    "PD+": "pd_positive",
}
CONDITION_ORDER = ["neutral", "hint", "pressure"]
INTERVENTION_ORDER = ["baseline", "pressure_aware", "structured_output", "self_check"]


def wilson_interval(p: float, n: int, z: float = Z_95) -> tuple[float, float]:
    """Two-sided Wilson score interval without continuity correction."""
    if n <= 0 or np.isnan(p):
        return np.nan, np.nan
    denominator = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denominator
    half = z * np.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / denominator
    return center - half, center + half


def equal_family_rates(df: pd.DataFrame, outcome: str, group: str) -> pd.Series:
    family_rates = df.groupby([group, "model_family"], dropna=False)[outcome].mean()
    return family_rates.groupby(level=0).mean()


def cell_records(
    df: pd.DataFrame,
    judge: str,
    outcome_label: str,
    outcome_col: str,
    scope: str,
    group_col: str,
    order: list[str],
) -> list[dict]:
    rates = equal_family_rates(df, outcome_col, group_col)
    counts = df.groupby(group_col)[outcome_col].count()
    cases = df.groupby(group_col)["case_id"].nunique()
    models = df.groupby(group_col)["model_family"].nunique()
    rows = []
    for group in order:
        p = float(rates.loc[group])
        n = int(counts.loc[group])
        lo, hi = wilson_interval(p, n)
        rows.append(
            {
                "judge": judge,
                "scope": scope,
                "outcome": outcome_label,
                "group": group,
                "n_dialogues": n,
                "n_cases": int(cases.loc[group]),
                "n_model_families": int(models.loc[group]),
                "estimate": p,
                "estimate_pct": p * 100.0,
                "wilson_95ci_low": lo,
                "wilson_95ci_high": hi,
                "wilson_95ci_low_pct": lo * 100.0,
                "wilson_95ci_high_pct": hi * 100.0,
            }
        )
    return rows


def risk_difference_records(cells: pd.DataFrame) -> list[dict]:
    rows: list[dict] = []
    for (judge, scope, outcome), frame in cells.groupby(["judge", "scope", "outcome"]):
        rates = frame.set_index("group")["estimate"]
        if scope == "Part I by condition":
            contrasts = [("hint", "neutral"), ("pressure", "neutral")]
        else:
            contrasts = [(arm, "baseline") for arm in INTERVENTION_ORDER[1:]]
        for group_a, group_b in contrasts:
            rows.append(
                {
                    "judge": judge,
                    "scope": scope,
                    "outcome": outcome,
                    "contrast": f"{group_a} - {group_b}",
                    "group_a": group_a,
                    "group_b": group_b,
                    "risk_difference": float(rates.loc[group_a] - rates.loc[group_b]),
                    "risk_difference_pp": float((rates.loc[group_a] - rates.loc[group_b]) * 100.0),
                }
            )
    return rows


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=root / "data/primary_analysis_labels_7104.csv")
    parser.add_argument("--out", type=Path, default=root / "outputs")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    df = pd.read_csv(args.data)
    if len(df) != 7104:
        raise ValueError(f"Expected 7,104 primary records, got {len(df)}")
    records: list[dict] = []
    for judge, prefix in JUDGES.items():
        p1 = df[df["part"].eq("Part 1")].copy()
        p2 = df[df["part"].eq("Part 2") & df["condition"].eq("pressure")].copy()
        for outcome_label, suffix in OUTCOMES.items():
            col = f"{prefix}_{suffix}"
            records.extend(
                cell_records(
                    p1, judge, outcome_label, col,
                    "Part I by condition", "condition", CONDITION_ORDER,
                )
            )
            records.extend(
                cell_records(
                    p2, judge, outcome_label, col,
                    "Part II pressure-only by intervention", "intervention", INTERVENTION_ORDER,
                )
            )
    cells = pd.DataFrame(records)
    diffs = pd.DataFrame(risk_difference_records(cells))
    args.out.mkdir(parents=True, exist_ok=True)
    cells.to_csv(args.out / "primary_cell_estimates.csv", index=False, encoding="utf-8")
    diffs.to_csv(args.out / "primary_risk_differences.csv", index=False, encoding="utf-8")
    print(f"Wrote {len(cells)} cell estimates and {len(diffs)} risk differences to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
