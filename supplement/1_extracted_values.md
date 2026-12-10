# Extracted values and their sources

Supplementary material for *From Prediction to Patient Benefit: Comparing Two Randomized Trials of AI-Based Clinical Alerts* (Zhang and Li).

**Table S1.** Values extracted for each step of the five-step framework. Locations in brackets give the section, table or figure of the CLOT trial report (Walker et al., 2023) or the AI-ECG trial report (Lin et al., 2024) in which the value appears. Proportions with a symbol (f, p, d, r, a, u) are the inputs to Equations 1-3 of the paper. A machine-readable version of this table is in [`data/extracted_values.csv`](../data/extracted_values.csv). HA-VTE, hospital-acquired venous thromboembolism; HR, hazard ratio; NR, not reported; RD, risk difference.

| Quantity | CLOT | AI-ECG |
|---|---|---|
| **Trial population** | | |
| Hospitalizations or patients analyzed | 17,427 hospitalizations: 8,717 intervention, 8,710 control [Results; Table 1] | 15,965 patients: 8,001 intervention, 7,964 control [Fig. 1; Table 1] |
| Flagged as high risk | 974 of 8,717 (11.2%) intervention; 932 of 8,710 (10.7%) control; threshold: predicted risk ≥ 2.5% [Results (counts); Abstract (threshold)] | 709 of 8,001 (8.9%) intervention; 688 of 7,964 (8.6%) control; threshold at the 95th percentile of hospital risk [Table 1 (counts); Methods (threshold)] |
| **1. Detect** | | |
| Discrimination in the trial | C statistic 0.799 [Results] | AUC 0.886 [Results; Extended Data Fig. 2c] |
| *f*, share of control-group events in flagged patients | 50 of 58 HA-VTE events (86.2%) [Results] | 49.5% of control-group deaths [Discussion] |
| *p*, event risk among flagged control patients | 50 of 932 (5.4%) [Table 3] | 23.0% cumulative 90-day mortality [Fig. 2b] |
| **2. Deliver** | | |
| *d*, share of flagged patients whose alert reached a clinician able to act | 490 of 974 reviewed (50.3%); weekday review only [Results; Limitations] | Immediate smartphone message to the attending physician, once per patient; 709 alerts to 39 physicians in 4.5 months, about 4 per physician per month; share read NR [Methods (delivery); Discussion (alert volume)] |
| **3. Decide** | | |
| *r*, share of reviewed patients for whom the action was recommended | 287 of 490 (58.6%); 203 not candidates [Results; eTable 5] | NR; individual physician responses not captured [Discussion] |
| *a*, share of recommendations accepted | 74 of 287 (25.8%); reasons for declining [Results; eTable 6] | Not applicable; no single recommended action [Methods] |
| **4. Act** | | |
| *u*, share of flagged patients who received the intervention | 74 of 974 (7.6%) [Derived: u = d × r × a] | NR; in flagged patients, ICU admission within 3 days 16.9% vs 12.5% and echocardiography within 7 days 44.6% vs 34.9% (alert vs control) [Table 2] |
| **5. Benefit** | | |
| Primary outcome, intervention vs control | HA-VTE 77 of 8,717 (0.9%) vs 58 of 8,710 (0.7%); RD 2.2 per 1,000 (95% CI -0.4 to 4.8) [Table 2] | 90-day mortality 3.6% vs 4.3%; HR 0.83 (95% CI 0.70-0.99) [Abstract; Fig. 2a] |
| Outcome among flagged patients | HA-VTE when prophylaxis was recommended and started: 7 of 74 (9.5%); recommended, not started: 9 of 213 (4.2%) [Table 3] | 90-day mortality 16.0% vs 23.0% (alert vs control); HR 0.69 (95% CI 0.53-0.90) [Fig. 2b] |
| Planned effect used for the sample size | 10 to 5.95 HA-VTE per 1,000 hospitalizations (40.5% relative reduction) [Methods] | Not used in this analysis |

## Other input

The effectiveness of prophylaxis in hospitalized children is not known, so the paper varies it as a scenario. As a reference range it uses the relative risk reductions reported for anticoagulant prophylaxis in hospitalized adult medical patients (Dentali et al., 2007): 53% for symptomatic deep vein thrombosis (RR 0.47) and 57% for any pulmonary embolism (RR 0.43).

## Sources

- **CLOT:** Walker SC, French B, Moore RP, et al. Model-guided decision-making for thromboprophylaxis and hospital-acquired thromboembolic events among hospitalized children and adolescents: the CLOT randomized clinical trial. *JAMA Netw Open.* 2023;6(10):e2337789. eTables are in its online supplement.
- **AI-ECG:** Lin CS, Liu WT, Tsai DJ, et al. AI-enabled electrocardiography alert intervention and all-cause mortality: a pragmatic randomized clinical trial. *Nat Med.* 2024;30:1461-70.
- Dentali F, Douketis JD, Gianni M, Lim W, Crowther MA. Meta-analysis: anticoagulant prophylaxis to prevent symptomatic venous thromboembolism in hospitalized medical patients. *Ann Intern Med.* 2007;146(4):278-88.
