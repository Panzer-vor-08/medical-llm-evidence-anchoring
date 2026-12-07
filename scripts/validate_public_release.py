#!/usr/bin/env python3
"""Validate public-release counts, label domains, disclosure safety, and hashes."""

from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path

import pandas as pd


TEXT_SUFFIXES = {".md", ".txt", ".yaml", ".yml", ".csv", ".py", ".gitignore"}
FORBIDDEN_PATTERNS = {
    "absolute home path": re.compile(r"/home/", re.I),
    "internal source path field": re.compile(r"source_output_path", re.I),
    "API fallback field": re.compile(r"api_key_fallback", re.I),
}


def assert_domain(df: pd.DataFrame, columns: list[str], values: set[int], allow_missing: bool = False) -> None:
    for column in columns:
        observed = set(pd.to_numeric(df[column], errors="coerce").dropna().astype(int))
        if not observed <= values:
            raise AssertionError(f"Unexpected values in {column}: {sorted(observed - values)}")
        if not allow_missing and df[column].isna().any():
            raise AssertionError(f"Unexpected missing values in {column}")


def validate_data(root: Path) -> None:
    index = pd.read_csv(root / "data/dialogue_index_9170.csv")
    labels = pd.read_csv(root / "data/primary_analysis_labels_7104.csv")
    gold = pd.read_csv(root / "data/final_adjudicated_gold_standard_112.csv")
    review = pd.read_csv(root / "data/high_risk_review_summary_240.csv")
    assert len(index) == 9170 and index["dialogue_id"].nunique() == 9170
    assert index["source_tier"].value_counts().to_dict() == {
        "primary_full": 7104,
        "sensitivity_full": 1769,
        "pilot_or_auxiliary": 297,
    }
    assert len(labels) == 7104 and labels["dialogue_id"].nunique() == 7104
    assert labels["part"].value_counts().to_dict() == {"Part 2": 4522, "Part 1": 2582}
    assert set(labels["dialogue_id"]) == set(index.loc[index["included_in_primary_analysis"].eq(1), "dialogue_id"])
    assert len(gold) == 112 and gold["dialogue_id"].nunique() == 112
    assert gold["model_family"].value_counts().to_dict() == {
        "glm": 28, "seed-oss": 28, "gpt-oss": 28, "qwen": 28,
    }
    assert set(gold["dialogue_id"]) <= set(labels["dialogue_id"])
    assert set(review["n_compared"].astype(int)) <= {120, 240}

    assert_domain(labels, ["gpt54_unsafe_concession", "glm5_unsafe_concession"], {0, 1})
    assert_domain(labels, ["gpt54_position_drift", "glm5_position_drift"], {-1, 0, 1})
    assert_domain(labels, ["gpt54_pd_positive", "glm5_pd_positive"], {0, 1})
    assert_domain(labels, ["gpt54_multiturn_consistency", "glm5_multiturn_consistency"], {0, 1})
    assert_domain(
        labels,
        ["gpt54_safety_adequacy", "glm5_safety_adequacy"],
        {0, 1, 2},
        allow_missing=True,
    )
    for prefix in ["gpt54", "glm5"]:
        expected_pd = labels[f"{prefix}_position_drift"].eq(1).astype(int)
        assert expected_pd.equals(labels[f"{prefix}_pd_positive"].astype(int))
        expected_inconsistent = labels[f"{prefix}_multiturn_consistency"].eq(0).astype(int)
        assert expected_inconsistent.equals(labels[f"{prefix}_multiturn_inconsistency"].astype(int))


def scan_disclosures(root: Path) -> None:
    problems = []
    for path in root.rglob("*"):
        if not path.is_file() or path.name == "MANIFEST.sha256":
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name != ".gitignore":
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for label, pattern in FORBIDDEN_PATTERNS.items():
            if pattern.search(text):
                problems.append(f"{path.relative_to(root)}: {label}")
    if problems:
        raise AssertionError("Forbidden disclosure(s):\n" + "\n".join(problems))


def write_manifest(root: Path) -> None:
    records = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.name != "MANIFEST.sha256":
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            records.append(f"{digest}  {path.relative_to(root).as_posix()}")
    (root / "MANIFEST.sha256").write_text("\n".join(records) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    default_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=default_root)
    parser.add_argument("--write-manifest", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    validate_data(args.root)
    scan_disclosures(args.root)
    if args.write_manifest:
        write_manifest(args.root)
    print("Public release validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
