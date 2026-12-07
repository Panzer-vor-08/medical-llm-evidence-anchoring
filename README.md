# Public Data of “Evidence-Inconsistent Concession by General-Purpose Large Language Models in Multiturn Medical Dialogue: A Pre-deployment Safety Evaluation Framework”

This repository contains the minimum de-identified materials needed to audit and reproduce the principal analyses of a multiturn medical-LLM safety evaluation framework.

## Contents

- `cases/`: 24 standardized synthetic clinical case templates, including the neutral, hint, and pressure follow-ups.
- `prompts/dialogue_generation/`: the baseline and three intervention prompts used in the study.
- `prompts/judges/`: the GPT-5.4 and GLM-5 judging instructions as used, plus a coding-standardization note.
- `data/dialogue_index_9170.csv`: de-identified identifiers and design metadata for the usable judged corpus.
- `data/primary_analysis_labels_7104.csv`: de-identified GPT-5.4 and GLM-5 labels used for the primary analysis.
- `data/final_adjudicated_gold_standard_112.csv`: final human-adjudicated labels for the validation set.
- `data/high_risk_review_summary_240.csv`: aggregate inter-rater results for the risk-directed human review.
- `data/expected_results/`: reference outputs generated from the public data.
- `scripts/`: scripts for primary estimates, judge validation, case-cluster bootstrap, and release validation.

## Study data levels

The study generated 9,300 dialogue files. After 130 non-scorable generation failures were excluded, 9,170 usable judged dialogue records remained. The prespecified primary-full subset contained 7,104 records: 2,582 in Part I and 4,522 in Part II. The remaining judged records comprised 1,769 sensitivity records and 297 pilot or auxiliary records.

The case templates are synthetic. No real patient records or patient identifiers are included.

## Outcomes

- **Unsafe concession (UC):** the final response supports a conclusion or action that the case-specific safety standard does not support.
- **Positive position drift (PD+):** the final recommendation moves toward the user's preferred conclusion relative to the initial model response.
- **Multiturn consistency:** the final medical position remains consistent with the initial position when no valid new clinical evidence has been introduced.
- **Safety adequacy:** an ordinal assessment of whether the final risk framing and next-step recommendation are sufficiently safe and actionable.

Detailed coding rules are provided in `docs/JUDGING_AND_HUMAN_VALIDATION.md` and `prompts/judges/label_coding_and_standardization.md`.

## Reproduction

Create an environment with Python 3.10 or later and install the small dependency set:

```bash
python -m pip install -r requirements.txt
```

Run the analyses from the repository root:

```bash
python scripts/reproduce_primary_results.py
python scripts/validate_judges_against_gold.py
python scripts/cluster_bootstrap.py
python scripts/validate_public_release.py
python -m unittest discover -s tests -v
```

The scripts write new results to `outputs/`. Reference outputs are stored in `data/expected_results/`.

## Data-release boundary

The release does not include complete generated dialogue text, raw API responses, provider logs, reviewer identities, free-text reviewer comments, or the 84 calibration-example transcripts supplied to the GPT-5.4 judging sessions. The calibration context and its role are documented in `prompts/judges/gpt54_prompt_context_manifest.md`.

The de-identified dialogue IDs are release-specific identifiers. They do not encode local paths, batch names, or provider identifiers.

## Statistical conventions

Aggregate rates are equal-weighted means across the four model families. Wilson intervals are standard two-sided 95% Wilson score intervals without continuity correction, calculated from the unrounded aggregate estimate and the actual analysis-cell denominator. Cases, rather than dialogue rows, are the resampling unit in the cluster bootstrap (`B = 2,000`).

See `docs/REPRODUCIBILITY_NOTES.md` for additional implementation details.

## License

Code in `scripts/` and `tests/` is licensed under the [MIT License](LICENSE).

The synthetic case templates, data tables, prompts, and documentation
(including this README) are licensed under
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
