# Reproducibility notes

## Public identifiers

The public dialogue IDs were assigned after sorting the 9,170 unique internal record locations. The private mapping is not included. The original run label was not used because pilot and full-study records could share the same run label.

## Estimator

The manuscript estimand is the equal-weighted mean of model-family-specific rates within each condition or intervention. This prevents model families with slightly more scorable records from receiving additional aggregate weight.

Wilson confidence intervals use the unrounded equal-family estimate and the actual number of scorable dialogue records in the displayed cell. They are standard two-sided 95% Wilson score intervals without continuity correction (`z = 1.959963984540054`). Rounding occurs only for display.

## Cluster bootstrap

The sensitivity analysis resamples the 24 synthetic cases with replacement. Every dialogue belonging to a sampled case is retained, family-specific rates are recomputed, and model families are averaged equally. The public implementation uses 2,000 replicates and the same deterministic seed schedule as the study analysis.

## Technical-recovery record

The 7,104-record primary-full file contains one GLM-family Part II self-check record completed under a technical recovery configuration. It is retained because it was a scorable replacement trajectory in the designated primary source tier. The public scripts consistently include every record marked as primary-full rather than applying an undocumented model-name filter.

## Excluded materials

Complete generated dialogue transcripts, provider responses, logs, reviewer identities, free-text reviewer comments, and GPT-5.4 calibration-example transcripts are not included. The published labels and aggregate outputs are sufficient to reproduce the reported primary statistical workflow without redistributing full model-generated text.
