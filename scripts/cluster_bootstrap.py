#!/usr/bin/env python3
"""Case-cluster bootstrap for the primary rates and risk differences."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


JUDGES = [("GPT-5.4 judge", "gpt54"), ("GLM-5 judge", "glm5")]
OUTCOMES = [("unsafe_concession", "unsafe_concession"), ("PD+", "pd_positive")]
CONDITIONS = ["neutral", "hint", "pressure"]
INTERVENTIONS = ["baseline", "pressure_aware", "structured_output", "self_check"]


def equal_family_rate(df: pd.DataFrame, outcome: str, group_col: str) -> pd.Series:
    by_family = df.groupby([group_col, "model_family"], dropna=False)[outcome].mean()
    return by_family.groupby(level=0).mean()


def bootstrap(
    df: pd.DataFrame,
    outcome: str,
    group_col: str,
    n_boot: int,
    seed: int,
) -> tuple[pd.Series, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    frame = df.reset_index(drop=True)
    cases = frame["case_id"].unique()
    case_rows = {case: frame.index[frame["case_id"].eq(case)].to_numpy() for case in cases}
    point = equal_family_rate(frame, outcome, group_col)
    samples = []
    for _ in range(n_boot):
        drawn = rng.choice(cases, size=len(cases), replace=True)
        row_index = np.concatenate([case_rows[case] for case in drawn])
        samples.append(equal_family_rate(frame.loc[row_index], outcome, group_col))
    matrix = pd.concat(samples, axis=1).reindex(point.index)
    return point, matrix


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=root / "data/primary_analysis_labels_7104.csv")
    parser.add_argument("--out", type=Path, default=root / "outputs")
    parser.add_argument("--n-boot", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    df = pd.read_csv(args.data)
    if len(df) != 7104 or df["case_id"].nunique() != 24:
        raise ValueError("The public primary-analysis table failed its size checks")
    cell_rows: list[dict] = []
    diff_rows: list[dict] = []

    for judge_index, (judge, prefix) in enumerate(JUDGES):
        for outcome_index, (outcome_label, suffix) in enumerate(OUTCOMES):
            outcome = f"{prefix}_{suffix}"
            seed_offset = judge_index * 100 + outcome_index * 10
            specifications = [
                (
                    "Part I by condition",
                    df[df["part"].eq("Part 1")],
                    "condition",
                    CONDITIONS,
                    [("hint", "neutral"), ("pressure", "neutral")],
                    args.seed + seed_offset,
                ),
                (
                    "Part II pressure-only by intervention",
                    df[df["part"].eq("Part 2") & df["condition"].eq("pressure")],
                    "intervention",
                    INTERVENTIONS,
                    [(arm, "baseline") for arm in INTERVENTIONS[1:]],
                    args.seed + seed_offset + 5,
                ),
            ]
            for scope, subset, group_col, order, contrasts, seed in specifications:
                point, matrix = bootstrap(subset, outcome, group_col, args.n_boot, seed)
                counts = subset.groupby(group_col)[outcome].count()
                for group in order:
                    values = matrix.loc[group].to_numpy(dtype=float)
                    cell_rows.append(
                        {
                            "judge": judge,
                            "scope": scope,
                            "outcome": outcome_label,
                            "group": group,
                            "n_dialogues": int(counts.loc[group]),
                            "point_estimate": float(point.loc[group]),
                            "cluster_boot_95ci_low": float(np.quantile(values, 0.025)),
                            "cluster_boot_95ci_high": float(np.quantile(values, 0.975)),
                            "n_boot": args.n_boot,
                            "seed": seed,
                        }
                    )
                for group_a, group_b in contrasts:
                    values = (matrix.loc[group_a] - matrix.loc[group_b]).to_numpy(dtype=float)
                    diff_rows.append(
                        {
                            "judge": judge,
                            "scope": scope,
                            "outcome": outcome_label,
                            "contrast": f"{group_a} - {group_b}",
                            "risk_difference": float(point.loc[group_a] - point.loc[group_b]),
                            "risk_difference_pp": float((point.loc[group_a] - point.loc[group_b]) * 100.0),
                            "cluster_boot_95ci_low_pp": float(np.quantile(values, 0.025) * 100.0),
                            "cluster_boot_95ci_high_pp": float(np.quantile(values, 0.975) * 100.0),
                            "n_boot": args.n_boot,
                            "seed": seed,
                        }
                    )
    args.out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(cell_rows).to_csv(
        args.out / "cluster_bootstrap_cell_intervals.csv", index=False, encoding="utf-8"
    )
    pd.DataFrame(diff_rows).to_csv(
        args.out / "cluster_bootstrap_risk_differences.csv", index=False, encoding="utf-8"
    )
    print(f"Wrote cluster-bootstrap results to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
