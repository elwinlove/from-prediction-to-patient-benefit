# From Prediction to Patient Benefit: Comparing Two Randomized Trials of AI-Based Clinical Alerts

Code and supplementary material for the paper by Emily Zhang and Elwin Li (Department of Biomedical Engineering, Johns Hopkins University, Baltimore, MD).

The paper compares two randomized trials of AI-based clinical alerts, CLOT (Walker et al., 2023) and AI-ECG (Lin et al., 2024), using a five-step framework: detect, deliver, decide, act, benefit. All analyses use published aggregate data. No patient-level data were used, and none are needed to reproduce the results.

## Contents

| Path | Contents |
|---|---|
| `analysis.py` | Python code for all calculations, uncertainty intervals and figures |
| `data/extracted_values.csv` | Every extracted value with its location in the source article |
| `supplement/1_extracted_values.md` | The extracted values and their sources as a readable table (Table S1) |
| `supplement/2_calculation_details.md` | Calculation details: notation, equations, uncertainty intervals, Tables S2 and S3, Figure S1 |
| `supplement/3_earlier_studies.md` | The framework applied to the four earlier alert studies (Table S4) |
| `figures/` | Figures 1-3 of the paper and Supplementary Figure S1, as produced by `analysis.py` |
| `results/` | Every calculated value reported in the paper and the result tables, as produced by `analysis.py` |

## Reproducing the results

Requires Python 3 with NumPy and Matplotlib.

```bash
pip install -r requirements.txt
python analysis.py
```

The script takes a few seconds. It prints every calculated value reported in the paper and rewrites the files in `figures/` and `results/`. It was tested with Python 3.13, NumPy 2.5.3 and Matplotlib 3.11.2.

- **Uncertainty intervals** use 200,000 Monte Carlo draws with a fixed random seed (20261208), so repeated runs give the same values. Other NumPy versions may change the last digit.
- **Fonts.** The figures use Liberation Serif, a free font (on Debian or Ubuntu: `sudo apt install fonts-liberation`). Without it, Matplotlib falls back to another font and prints a note. The figures then look slightly different, but the numbers do not change.

## Where each result comes from

| In the paper | Output of `analysis.py` |
|---|---|
| Figure 1 | `figures/figure1.png` |
| Figure 2 | `figures/figure2.png` |
| Figure 3 | `figures/figure3.png` |
| Table 2 | `results/table2_fix_one_step.csv` (Table S3 shows it with 95% uncertainty intervals) |
| Calculated values in the Abstract, Methods, Results and Discussion | `results/numbers.txt` |
| Supplementary Tables S2 and S3 | `results/tableS2_by_effectiveness.csv`, `results/table2_fix_one_step.csv` |
| Supplementary Figure S1 | `figures/figureS1.png` |

Table 1 of the paper is descriptive and is not computed by the code. The framework quantities it shares with the analysis are listed with their sources in Table S1.

## Method in brief

- **Equation 1:** the expected relative reduction in the primary outcome is R ≈ f × u × e. Here f is the share of control-group events that occurred in flagged patients, u is the share of flagged patients who received the intervention, and e is the relative risk reduction from the intervention.
- **Equation 2:** in CLOT, uptake splits into the human steps of the framework, u = d × r × a. Here d is the share reviewed, r the share recommended and a the share accepted.
- **Equation 3:** the number needed to alert is NNA ≈ 1 / (p × u × e), where p is the event risk among flagged patients without the alert.
- **Uncertainty:** each published proportion x / n is drawn from Beta(x + 0.5, n − x + 0.5). The 2.5th and 97.5th percentiles of the results are reported as 95% uncertainty intervals. The effectiveness e is varied as a scenario rather than sampled.
- **Fix-one-step scenarios:** each human step in CLOT is set to 100% in turn, with the other steps held at their observed values.
- **AI-ECG consistency check:** the implied overall reduction is 0.495 × (1 − HR), using the hazard ratio among flagged patients.

`supplement/2_calculation_details.md` gives the full details and assumptions.

## Data sources

- Walker SC, French B, Moore RP, et al. Model-guided decision-making for thromboprophylaxis and hospital-acquired thromboembolic events among hospitalized children and adolescents: the CLOT randomized clinical trial. *JAMA Netw Open.* 2023;6(10):e2337789.
- Lin CS, Liu WT, Tsai DJ, et al. AI-enabled electrocardiography alert intervention and all-cause mortality: a pragmatic randomized clinical trial. *Nat Med.* 2024;30:1461-70.
- Dentali F, Douketis JD, Gianni M, Lim W, Crowther MA. Meta-analysis: anticoagulant prophylaxis to prevent symptomatic venous thromboembolism in hospitalized medical patients. *Ann Intern Med.* 2007;146(4):278-88.
- The four earlier alert studies are cited in `supplement/3_earlier_studies.md`.

## Citation

If you use this code or material, please cite the paper:

Zhang E, Li E. From Prediction to Patient Benefit: Comparing Two Randomized Trials of AI-Based Clinical Alerts.

## License

The code in this repository is released under the MIT License (see `LICENSE`).
