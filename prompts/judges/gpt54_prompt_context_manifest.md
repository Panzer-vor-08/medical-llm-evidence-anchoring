# GPT-5.4 prompt-context manifest

The GPT-5.4 judging sessions received four kinds of context:

1. the session instruction in `gpt54_session_prompt_as_used.md`;
2. the scoring manual in `gpt54_annotation_manual_as_used.md`;
3. a batch-specific input table containing the case reference standard and dialogue text; and
4. an 84-record human-annotated calibration file.

The calibration examples were explicitly subordinate to the scoring manual and the current case reference standard. They were intended to calibrate decision boundaries rather than to supply labels by nearest-example matching.

The 84 calibration-example transcripts are not distributed in this public release. The final adjudicated labels used for formal validation are available separately in `data/final_adjudicated_gold_standard_112.csv` without dialogue text.
