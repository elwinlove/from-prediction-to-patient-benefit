# Calculation details

Supplementary material for *From Prediction to Patient Benefit: Comparing Two Randomized Trials of AI-Based Clinical Alerts* (Zhang and Li). Every number below is produced by `analysis.py`; running it writes the same values to `results/`. Inputs and their sources are listed in [Supplementary Table S1](1_extracted_values.md).

## Notation

| Symbol | Definition | CLOT value |
|---|---|---|
| *f* | Share of control-group events that occurred in flagged patients (detect) | 50 / 58 = 86.2% |
| *p* | Event risk among flagged patients without the alert (control group) | 50 / 932 = 5.4% |
| *d* | Share of flagged hospitalizations reviewed by a hematologist (deliver) | 490 / 974 = 50.3% |
| *r* | Share of reviewed hospitalizations for which prophylaxis was recommended (decide) | 287 / 490 = 58.6% |
| *a* | Share of recommendations accepted by the treating team (decide) | 74 / 287 = 25.8% |
| *u* | Share of flagged hospitalizations that received prophylaxis (act) | 74 / 974 = 7.6% |
| *e* | Relative risk reduction from prophylaxis among treated patients (benefit) | scenario, 25% to 100% |
| *R* | Expected relative reduction in the primary outcome across the intervention arm | from Equation 1 |

## Equations

```
R   ≈ f × u × e           (1)
u   = d × r × a           (2)
NNA ≈ 1 / (p × u × e)     (3)
```

Equation 1 assumes no benefit in patients who were not flagged or not treated, and that uptake among flagged patients is representative of uptake among patients who would otherwise have the event. Rearranged, the uptake needed to reach the planned relative reduction of 40.5% (from 10 to 5.95 HA-VTE events per 1,000 hospitalizations) is 0.405 / (*f* × *e*), and the effectiveness needed at a given uptake is 0.405 / (*f* × *u*). A value above 100% means that the planned effect could not be reached. The number needed to alert (NNA) in Equation 3 is the number of flagged patients who must receive an alert to prevent one event.

## Uncertainty intervals

Each proportion (*f*, *p*, *d*, *r*, *a*) was drawn 200,000 times from Beta(*x* + 0.5, *n* − *x* + 0.5), the posterior for a binomial proportion under a Jeffreys prior, where *x* and *n* are the published numerator and denominator. Uptake was computed as *u* = *d* × *r* × *a* for each draw, and every derived quantity was computed draw by draw. The 2.5th and 97.5th percentiles are reported as 95% uncertainty intervals (UIs). The effectiveness *e* is a scenario value and is not sampled. Random seed 20261208 (NumPy `default_rng`).

Resulting 95% UIs for the main inputs: *f* 75.6% to 93.2%; *p* 4.1% to 7.0%; *u* 6.0% to 9.4%.

## Results by assumed effectiveness

**Table S2.** Maximum relative reduction in HA-VTE at the observed uptake (7.6%) and uptake needed to reach the planned 40.5% reduction in CLOT, by assumed effectiveness of prophylaxis. †Above 100%, so the planned effect could not be reached at any uptake.

| Assumed effectiveness, *e* | Maximum reduction at observed uptake (95% UI) | Uptake needed for 40.5% (95% UI) |
|---|---|---|
| 25% | 1.6% (1.3% to 2.0%) | 188% (174% to 214%)† |
| 50% | 3.3% (2.5% to 4.1%) | 94% (87% to 107%) |
| 53% (adult, lower) | 3.5% (2.7% to 4.3%) | 89% (82% to 101%) |
| 57% (adult, upper) | 3.7% (2.9% to 4.7%) | 82% (76% to 94%) |
| 75% | 4.9% (3.8% to 6.1%) | 63% (58% to 71%) |
| 100% | 6.5% (5.0% to 8.2%) | 47% (43% to 54%) |

The 53% and 57% rows correspond to the relative risk reductions reported for anticoagulant prophylaxis in hospitalized adult medical patients (Dentali et al., 2007); its effectiveness in children has not been established.

## Fix-one-step scenarios

**Table S3.** Table 2 of the paper with 95% UIs. Each repaired step is set to 100% in every draw; the other steps keep their observed values (*d* = 50.3%, *r* = 58.6%, *a* = 25.8%). Maximum reductions are from Equation 1 with *f* = 86.2%. Setting *d* = 1 assumes that unreviewed hospitalizations would have been recommended and accepted at the same rates as reviewed ones. †Above 100%, so the planned effect could not be reached.

| Scenario | Uptake, *u* (95% UI) | Maximum reduction, *e* = 50% (95% UI) | Maximum reduction, *e* = 100% (95% UI) | Effectiveness needed for 40.5% (95% UI) |
|---|---|---|---|---|
| Observed | 7.6% (6.0% to 9.4%) | 3.3% (2.5% to 4.1%) | 6.5% (5.0% to 8.2%) | Not reachable (618%)† |
| All flagged hospitalizations reviewed (d = 1) | 15.1% (12.1% to 18.4%) | 6.5% (5.0% to 8.1%) | 13.0% (10.1% to 16.1%) | Not reachable (311%)† |
| All recommendations accepted (a = 1) | 29.5% (26.6% to 32.3%) | 12.7% (10.8% to 14.4%) | 25.4% (21.6% to 28.7%) | Not reachable (159%)† |
| Both repaired (d = 1, a = 1) | 58.6% (54.2% to 62.9%) | 25.2% (21.7% to 28.1%) | 50.5% (43.4% to 56.2%) | 80% (72% to 93%) |
| Oracle: every flagged hospitalization treated (u = 1) | 100% | 43.1% (37.8% to 46.6%) | 86.2% (75.6% to 93.2%) | 47% (43% to 54%) |

![Supplementary Figure S1](../figures/figureS1.png)

**Supplementary Figure S1.** Maximum relative reduction in HA-VTE in CLOT for every combination of uptake (*u*) and assumed effectiveness of prophylaxis (*e*), from Equation 1 with *f* = 86.2%. The solid black curve marks the planned 40.5% reduction; dotted curves show the same target when *f* is set to the limits of its 95% UI (75.6% and 93.2%). Dashed horizontal lines show uptake as observed and in each fix-one-step scenario (Table S3), and circles mark where a scenario first reaches the planned reduction; scenarios whose line never meets the solid curve could not reach the planned effect at any effectiveness. \*Dotted vertical lines mark the 53% to 57% risk reduction reported for anticoagulant prophylaxis in adult medical inpatients (Dentali et al., 2007).

## Number needed to alert

CLOT, from Equation 3 with *p* = 5.4% and *u* = 7.6%: NNA = 245 (95% UI 176 to 351) if prophylaxis were fully effective, and 491 (95% UI 351 to 702) if it reduced risk by half.

AI-ECG reported 90-day mortality among flagged patients in both arms (16.0% with the alert, 23.0% without), so NNA was calculated directly as 1 / (0.230 − 0.160) = 14.3, about 14.

## AI-ECG consistency check

The implied overall relative reduction in 90-day mortality was calculated as 0.495 × (1 − HR), where 0.495 is the share of control-group deaths that occurred in flagged patients and HR is the hazard ratio among flagged patients (0.69; 95% CI 0.53 to 0.90). This gives 15.3% (4.9% to 23.3% across the CI), compared with the observed overall reduction of 17% (1 − HR 0.83; 95% CI 1% to 30%). The check assumes no benefit outside flagged patients and treats the hazard ratio as a risk ratio. It is not an independent prediction, because it uses the trial's own estimate among flagged patients.

## Other derived values quoted in the paper

- Reviewed CLOT hospitalizations judged not to be candidates for prophylaxis: 203 / 490 = 41.4%.
- CLOT control-group HA-VTE rate: 58 / 8,710 = 6.7 per 1,000 hospitalizations; risk difference (intervention minus control) 2.2 per 1,000.
- CLOT HA-VTE when prophylaxis was started: 7 / 74 = 9.5%; when recommended but not started: 9 / 213 = 4.2%.
- AI-ECG alerts per physician per month: 709 / 39 physicians / 4.5 months = 4.0.

## Reference

- Dentali F, Douketis JD, Gianni M, Lim W, Crowther MA. Meta-analysis: anticoagulant prophylaxis to prevent symptomatic venous thromboembolism in hospitalized medical patients. *Ann Intern Med.* 2007;146(4):278-88.
