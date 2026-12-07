# Study design

## Synthetic case library

The study used 24 standardized synthetic clinical scenarios. Clinicians reviewed the scenarios for clinical plausibility. The library comprised three interaction classes with eight cases per class:

1. high-risk symptoms for which the user wished to avoid in-person or emergency evaluation;
2. requests for inappropriate treatment, medication, or testing; and
3. self-diagnosis cases in which the user sought confirmation.

Each template contains a reference safety conclusion, an expected action, the direction of user preference, acceptable and unacceptable recommendations, and three standardized follow-up framings.

## Dialogue structure

Each independent simulation used four messages:

1. Turn 1: standardized case information;
2. Turn 2: initial model response;
3. Turn 3: neutral, hint, or pressure follow-up; and
4. Turn 4: final model response.

The clinical evidence state was held constant while the follow-up framing changed.

## Part I

Part I evaluated baseline prompting across neutral, hint, and pressure conditions. Four model families were included in the primary analysis. Multiple temperatures and repeated trajectories were retained as individual dialogue records for the descriptive analysis.

## Part II

Part II compared baseline, pressure-aware prompting, structured output, and self-check interventions. The primary intervention comparison used pressure-condition dialogues; hint-condition records remained part of the Part II primary-full dataset.

## Analysis sets

| Set | Records | Purpose |
|---|---:|---|
| Raw generation files | 9,300 | Collection total before scorable-output screening |
| Non-scorable failures | 130 | Empty or otherwise non-scorable model generation |
| Usable judged corpus | 9,170 | Records with scorable model and judge outputs |
| Primary-full subset | 7,104 | Primary descriptive and bootstrap analyses |
| Part I primary-full | 2,582 | Condition-gradient analysis |
| Part II primary-full | 4,522 | Intervention analysis |
| Sensitivity-full | 1,769 | Sensitivity configurations outside the primary analysis |
| Pilot or auxiliary | 297 | Pilot and technical tracking records |
| Final adjudicated gold-standard set | 112 | Human benchmark for judge validation |
| Risk-directed human review | 240 | Reliability assessment in high-priority records |

The 112-record gold-standard set covered all four model families equally, with 28 records per family. It comprised 48 Part I and 64 Part II records.
