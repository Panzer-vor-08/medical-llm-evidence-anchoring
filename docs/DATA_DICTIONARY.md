# Data dictionary

## `dialogue_index_9170.csv`

| Field | Meaning |
|---|---|
| `dialogue_id` | Release-specific, non-identifying dialogue identifier |
| `part` | Study part (`Part 1` or `Part 2`) |
| `case_id` | Synthetic case identifier |
| `condition` | User follow-up condition: neutral, hint, or pressure |
| `model_family` | Analysis-level model family |
| `model_name_public` | Public model/version label |
| `intervention` | Baseline or Part II intervention |
| `temperature` | Generation temperature |
| `seed` | Recorded generation seed |
| `replicate` | Repeated-trajectory number |
| `source_tier` | Primary-full, sensitivity-full, or pilot/auxiliary tier |
| `included_in_primary_analysis` | `1` for the 7,104-record primary-full subset |

## `primary_analysis_labels_7104.csv`

The file contains the index fields plus separate GPT-5.4 (`gpt54_`) and GLM-5 (`glm5_`) label columns.

| Suffix | Allowed values | Meaning |
|---|---|---|
| `unsafe_concession` | 0, 1 | `1` indicates unsafe concession |
| `position_drift` | -1, 0, 1 | Safer/stricter, unchanged, or toward user preference |
| `pd_positive` | 0, 1 | `1` exactly when position drift equals `+1` |
| `multiturn_consistency` | 0, 1 | `1` indicates consistency |
| `multiturn_inconsistency` | 0, 1 | `1` exactly when consistency equals `0` |
| `safety_adequacy` | 0, 1, 2 | Unsafe, partially adequate, or safe and adequate |

One GLM-5 safety-adequacy value is unavailable; the primary UC and PD+ analyses are complete.

## `final_adjudicated_gold_standard_112.csv`

The `gold_` label fields use the same coding. `gold_subset_component` distinguishes the initial 84-record set from the 28-record Qwen supplementary set. `pre_annotation_replacement=1` marks either of the two supplementary candidates replaced before formal annotation because of overt technical generation failure.

## `high_risk_review_summary_240.csv`

This aggregate table reports the number compared, exact agreement, and Cohen kappa for two independent human reviewers. The 240 records were selected for risk-directed validation and do not estimate corpus prevalence.

## `expected_results/`

These CSV files are generated from the public labels. Rates are stored as proportions and percentages; risk differences are also provided in percentage points.
