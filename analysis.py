"""From Prediction to Patient Benefit: Comparing Two Randomized Trials of AI-Based Clinical Alerts
Emily Zhang and Elwin Li, Department of Biomedical Engineering, Johns Hopkins University

Reproduces every calculation, uncertainty interval and figure in the paper. All inputs are published
aggregate values; no patient-level data are used.
  CLOT     Walker SC et al. JAMA Netw Open. 2023;6(10):e2337789.
  AI-ECG   Lin CS et al. Nat Med. 2024;30:1461-70.
  Adults   Dentali F et al. Ann Intern Med. 2007;146(4):278-88 (reference range for prophylaxis effectiveness)
The location of each input in its source article is listed in data/extracted_values.csv.

Usage:   python analysis.py
Output:  results/numbers.txt                    every calculated value reported in the paper
         results/table2_fix_one_step.csv        Table 2, with 95% uncertainty intervals
         results/tableS2_by_effectiveness.csv   Supplementary Table S2
         figures/figure1.png ... figure3.png    Figures 1-3
         figures/figureS1.png                   Supplementary Figure S1
"""
import csv
import os
import platform

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, 'figures')
RES_DIR = os.path.join(HERE, 'results')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(RES_DIR, exist_ok=True)

SEED = 20261208
N = 200_000                       # Monte Carlo draws per proportion
rng = np.random.default_rng(SEED)

_lines = []


def say(line=''):
    """Print a line and keep it for results/numbers.txt."""
    print(line)
    _lines.append(line)


# =====================================================================================
# 1. Inputs (published aggregate values; source locations in data/extracted_values.csv)
# =====================================================================================
# CLOT trial (Walker et al., 2023)
N_INT, N_CTRL = 8717, 8710               # hospitalizations analyzed, intervention / control
EV_INT, EV_CTRL = 77, 58                 # HA-VTE events, intervention / control
FLAG_INT, FLAG_CTRL = 974, 932           # flagged hospitalizations, intervention / control
EV_FLAG = 50                             # control-group HA-VTE events in flagged hospitalizations
FLAGGED, REVIEWED, RECOMMENDED, STARTED = 974, 490, 287, 74   # intervention arm, step by step
VTE_STARTED, VTE_NOT_STARTED = 7, 9      # HA-VTE when prophylaxis was started (of 74) / recommended but not started (of 213)
PLANNED = (10, 5.95)                     # HA-VTE per 1,000 assumed in the sample size calculation, control -> intervention
TARGET = (PLANNED[0] - PLANNED[1]) / PLANNED[0]   # planned relative reduction, 40.5%

# Anticoagulant prophylaxis in adult medical inpatients (Dentali et al., 2007):
# symptomatic DVT RR 0.47 (53% reduction), symptomatic PE RR 0.43 (57% reduction)
ADULT_E = (0.53, 0.57)

# AI-ECG trial (Lin et al., 2024)
AI_N_INT, AI_N_CTRL = 8001, 7964         # patients analyzed, intervention / control
AI_FLAG_INT, AI_FLAG_CTRL = 709, 688     # flagged (high risk), intervention / control
AI_F = 0.495                             # share of control-group deaths that occurred in flagged patients
AI_MORT_FLAG = (0.160, 0.230)            # 90-day mortality among flagged patients, alert / control
AI_HR_FLAG = (0.69, 0.53, 0.90)          # hazard ratio among flagged patients (95% CI)
AI_HR_ALL = (0.83, 0.70, 0.99)           # overall hazard ratio (95% CI)
AI_PHYSICIANS, AI_MONTHS = 39, 4.5       # participating physicians, trial duration in months

# Point estimates of the framework proportions (CLOT)
f_hat = EV_FLAG / EV_CTRL                # f: share of control-group events in flagged hospitalizations
p_hat = EV_FLAG / FLAG_CTRL              # p: event risk among flagged control hospitalizations
d_hat = REVIEWED / FLAGGED               # d: flagged hospitalizations reviewed
r_hat = RECOMMENDED / REVIEWED           # r: reviewed hospitalizations with prophylaxis recommended
a_hat = STARTED / RECOMMENDED            # a: recommendations accepted
u_hat = STARTED / FLAGGED                # u: flagged hospitalizations that received prophylaxis


# =====================================================================================
# 2. Sampling uncertainty: Beta(x + 0.5, n - x + 0.5) draws (Jeffreys prior)
# =====================================================================================
def beta(x, n):
    """Draws for a binomial proportion x/n under a Jeffreys prior."""
    return rng.beta(x + 0.5, n - x + 0.5, N)


f = beta(EV_FLAG, EV_CTRL)
p = beta(EV_FLAG, FLAG_CTRL)
d = beta(REVIEWED, FLAGGED)
r = beta(RECOMMENDED, REVIEWED)
a = beta(STARTED, RECOMMENDED)
u = d * r * a                            # Equation 2, draw by draw


def ui(v):
    """95% uncertainty interval: 2.5th and 97.5th percentiles."""
    lo, hi = np.percentile(v, [2.5, 97.5])
    return lo, hi


def pct(v, nd=1):
    return f'{100 * v:.{nd}f}%'


def pct_ui(lo, hi, nd=1):
    return f'95% UI {pct(lo, nd)}-{pct(hi, nd)}'


say('From Prediction to Patient Benefit: Comparing Two Randomized Trials of AI-Based Clinical Alerts')
say(f'Python {platform.python_version()}, NumPy {np.__version__}, Matplotlib {matplotlib.__version__}; '
    f'seed {SEED}, {N:,} draws')

# =====================================================================================
# 3. Values derived directly from the trial reports (Results; Table 1; Discussion)
# =====================================================================================
say('\n== Derived values (Results, Table 1, Discussion) ==')
say(f'CLOT flagged: {FLAG_INT}/{N_INT} = {pct(FLAG_INT / N_INT)} intervention; '
    f'{FLAG_CTRL}/{N_CTRL} = {pct(FLAG_CTRL / N_CTRL)} control')
say(f'CLOT HA-VTE: {EV_INT}/{N_INT} = {pct(EV_INT / N_INT)} vs {EV_CTRL}/{N_CTRL} = {pct(EV_CTRL / N_CTRL)} '
    f'({1000 * EV_CTRL / N_CTRL:.1f} per 1,000 in control); '
    f'risk difference {1000 * (EV_INT / N_INT - EV_CTRL / N_CTRL):.1f} per 1,000')
say(f'CLOT event risk if flagged (control), p = {EV_FLAG}/{FLAG_CTRL} = {pct(p_hat)} ({pct_ui(*ui(p))})')
say(f'CLOT reviewed but not candidates: {REVIEWED - RECOMMENDED}/{REVIEWED} = {pct(1 - r_hat)}')
say(f'CLOT HA-VTE when prophylaxis started: {VTE_STARTED}/{STARTED} = {pct(VTE_STARTED / STARTED)}; '
    f'recommended but not started: {VTE_NOT_STARTED}/{RECOMMENDED - STARTED} = '
    f'{pct(VTE_NOT_STARTED / (RECOMMENDED - STARTED))}')
say(f'CLOT planned relative reduction: ({PLANNED[0]} - {PLANNED[1]}) / {PLANNED[0]} = {pct(TARGET)}')
say(f'AI-ECG flagged: {AI_FLAG_INT}/{AI_N_INT} = {pct(AI_FLAG_INT / AI_N_INT)} intervention; '
    f'{AI_FLAG_CTRL}/{AI_N_CTRL} = {pct(AI_FLAG_CTRL / AI_N_CTRL)} control')
say(f'AI-ECG alerts per physician per month: {AI_FLAG_INT}/{AI_PHYSICIANS}/{AI_MONTHS} = '
    f'{AI_FLAG_INT / AI_PHYSICIANS / AI_MONTHS:.1f}')

# =====================================================================================
# 4. Equation 2: uptake decomposed into the human steps of the framework
# =====================================================================================
say('\n== Equations 1-2: framework proportions for CLOT (Methods) ==')
say(f'f = {EV_FLAG}/{EV_CTRL} = {pct(f_hat)} ({pct_ui(*ui(f))})')
say(f'd = {REVIEWED}/{FLAGGED} = {pct(d_hat)}   r = {RECOMMENDED}/{REVIEWED} = {pct(r_hat)}   '
    f'a = {STARTED}/{RECOMMENDED} = {pct(a_hat)}')
say(f'u = d x r x a = {d_hat:.3f} x {r_hat:.3f} x {a_hat:.3f} = {d_hat * r_hat * a_hat:.3f} '
    f'= {STARTED}/{FLAGGED} = {pct(u_hat)} ({pct_ui(*ui(u))})')

# =====================================================================================
# 5. Equation 1: maximum reduction R = f x u x e and uptake needed for the planned effect
#    (Results "Possible benefit in each trial"; Supplementary Table S2; Figure 2b)
# =====================================================================================
say('\n== Equation 1 by assumed effectiveness e (Results; Supplementary Table S2) ==')
say('e      max reduction R = f*u*e         uptake needed = 0.405/(f*e)')
E_ROWS = [(0.25, '25%'), (0.50, '50%'), (0.53, '53% (adult, lower)'), (0.57, '57% (adult, upper)'),
          (0.75, '75%'), (1.00, '100%')]
table_s2 = []
for e, label in E_ROWS:
    R_lo, R_hi = ui(f * u * e)
    need = TARGET / (f_hat * e)
    n_lo, n_hi = ui(TARGET / (f * e))
    say(f'{label:19s} {pct(f_hat * u_hat * e)} ({pct_ui(R_lo, R_hi)})   '
        f'{pct(need, 0)} ({pct_ui(n_lo, n_hi, 0)}){"  > 100%: not reachable" if need > 1 else ""}')
    table_s2.append({'assumed_effectiveness_e': label,
                     'max_reduction_pct': round(100 * f_hat * u_hat * e, 1),
                     'max_reduction_ui_low': round(100 * R_lo, 1), 'max_reduction_ui_high': round(100 * R_hi, 1),
                     'uptake_needed_pct': round(100 * need, 1),
                     'uptake_needed_ui_low': round(100 * n_lo, 1), 'uptake_needed_ui_high': round(100 * n_hi, 1),
                     'reachable': 'yes' if need <= 1 else 'no'})

# =====================================================================================
# 6. Fix-one-step scenarios (Table 2; Figure 3). A repaired step is set to 1 in every draw.
# =====================================================================================
ONE = np.ones(N)
SCENARIOS = [
    # name in Table 2,                                          d repaired, r repaired, a repaired
    ('Observed', False, False, False),
    ('All flagged hospitalizations reviewed (d = 1)', True, False, False),
    ('All recommendations accepted (a = 1)', False, False, True),
    ('Both repaired (d = 1, a = 1)', True, False, True),
    ('Oracle: every flagged hospitalization treated (u = 1)', True, True, True),
]
say('\n== Fix-one-step scenarios (Table 2; Figure 3) ==')
table2 = []
scenario_draws = {}
for name, fix_d, fix_r, fix_a in SCENARIOS:
    u_pt = (1.0 if fix_d else d_hat) * (1.0 if fix_r else r_hat) * (1.0 if fix_a else a_hat)
    uu = (ONE if fix_d else d) * (ONE if fix_r else r) * (ONE if fix_a else a)
    scenario_draws[name] = (u_pt, uu)
    u_lo, u_hi = ui(uu)
    e_need = TARGET / (f_hat * u_pt)
    e_lo, e_hi = ui(TARGET / (f * uu))
    reach = e_need <= 1
    say(f'{name}')
    u_txt = '100%' if u_pt == 1 else f'{pct(u_pt)} ({pct_ui(u_lo, u_hi)})'
    say(f'    u = {u_txt}; max reduction {pct(f_hat * u_pt * 0.5)} at e = 50%, '
        f'{pct(f_hat * u_pt)} at e = 100%; effectiveness needed for 40.5%: '
        + (f'{pct(e_need, 0)} ({pct_ui(e_lo, e_hi, 0)})' if reach else f'{pct(e_need, 0)} -> not reachable'))
    table2.append({'scenario': name, 'uptake_u_pct': round(100 * u_pt, 1),
                   'uptake_ui_low': round(100 * u_lo, 1), 'uptake_ui_high': round(100 * u_hi, 1),
                   'max_reduction_e50_pct': round(100 * f_hat * u_pt * 0.5, 1),
                   'max_reduction_e50_ui_low': round(100 * ui(f * uu * 0.5)[0], 1),
                   'max_reduction_e50_ui_high': round(100 * ui(f * uu * 0.5)[1], 1),
                   'max_reduction_e100_pct': round(100 * f_hat * u_pt, 1),
                   'max_reduction_e100_ui_low': round(100 * ui(f * uu)[0], 1),
                   'max_reduction_e100_ui_high': round(100 * ui(f * uu)[1], 1),
                   'effectiveness_needed_pct': round(100 * e_need, 1),
                   'effectiveness_needed_ui_low': round(100 * e_lo, 1),
                   'effectiveness_needed_ui_high': round(100 * e_hi, 1),
                   'reachable': 'yes' if reach else 'no'})

# =====================================================================================
# 7. Equation 3: number needed to alert, NNA = 1 / (p x u x e)
# =====================================================================================
say('\n== Equation 3: number needed to alert (Results) ==')
for e in (1.0, 0.5):
    lo, hi = ui(1 / (p * u * e))
    say(f'CLOT, e = {e:.0%}: NNA = {1 / (p_hat * u_hat * e):.0f} (95% UI {lo:.0f}-{hi:.0f})')
say(f'AI-ECG: NNA = 1 / ({AI_MORT_FLAG[1]:.3f} - {AI_MORT_FLAG[0]:.3f}) = '
    f'{1 / (AI_MORT_FLAG[1] - AI_MORT_FLAG[0]):.1f}')

# =====================================================================================
# 8. AI-ECG consistency check: implied overall reduction = share of deaths in flagged x (1 - HR)
# =====================================================================================
say('\n== AI-ECG consistency check (Results) ==')
hr, hr_lo, hr_hi = AI_HR_FLAG
say(f'Implied overall reduction = {AI_F} x (1 - HR {hr}) = {AI_F * (1 - hr):.1%} '
    f'({AI_F * (1 - hr_hi):.1%} to {AI_F * (1 - hr_lo):.1%} across the 95% CI of the HR)')
say(f'Observed overall reduction = 1 - HR {AI_HR_ALL[0]} = {1 - AI_HR_ALL[0]:.0%} '
    f'(95% CI {1 - AI_HR_ALL[2]:.0%} to {1 - AI_HR_ALL[1]:.0%})')

with open(os.path.join(RES_DIR, 'table2_fix_one_step.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(table2[0]))
    w.writeheader()
    w.writerows(table2)
with open(os.path.join(RES_DIR, 'tableS2_by_effectiveness.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(table_s2[0]))
    w.writeheader()
    w.writerows(table_s2)

# =====================================================================================
# 9. Figures
# =====================================================================================
BLUE, BAND, GRAY, INK = '#2b6cb0', '#dfe9f3', '#6b7280', '#1f2937'
try:
    font_manager.findfont('Liberation Serif', fallback_to_default=False)
except ValueError:
    say('\nNote: Liberation Serif is not installed, so the figures use a fallback font and will look '
        'slightly different from the published figures.')
plt.rcParams.update({'font.family': 'Liberation Serif', 'font.size': 13,
                     'axes.edgecolor': GRAY, 'axes.labelcolor': INK,
                     'xtick.color': INK, 'ytick.color': INK,
                     'mathtext.fontset': 'custom', 'mathtext.rm': 'Liberation Serif',
                     'mathtext.it': 'Liberation Serif:italic', 'mathtext.bf': 'Liberation Serif:bold',
                     'mathtext.cal': 'Liberation Serif:italic'})
say('')

# ---------------- Figure 1: the path of each trial's alert through the five steps ----------------
AMBER, AMBER_FILL, BOX_FILL, NR_EDGE = '#b5760c', '#fbf1de', '#e9f0f8', '#6b7280'
STEPS = [('1. Detect', 'Model flags the patients\nwho will have the event'),
         ('2. Deliver', 'Signal reaches someone\nwho can act, in time'),
         ('3. Decide', 'That person accepts the\nsignal and chooses to act'),
         ('4. Act', 'A specific action exists\nand is carried out'),
         ('5. Benefit', 'The action changes the\noutcome the trial measures')]
# box kinds: 'ok' = step completed, 'lost' = step where flagged CLOT hospitalizations were lost,
# 'nr' = not recorded by the trial; a leading '▼' draws the amber loss marker
LANES = [
 ('CLOT trial', '17,427 pediatric hospitalizations; outcome HA-VTE', [
   ('ok',   ['Logistic regression on 11 EMR variables',
             'Risk ≥ 2.5% flagged 11.2%; C statistic 0.799',
             'Captured 86.2% of control-group HA-VTE events']),
   ('lost', ['Score hidden from the treating team; a research',
             'hematologist reviewed on weekdays only',
             '▼490 of 974 flagged reviewed (50.3%)']),
   ('lost', ['▼Hematologist judged 287 of 490 candidates (58.6%)',
             '▼Treating team accepted 74 of 287 (25.8%)']),
   ('lost', ['One option: anticoagulant prophylaxis',
             '▼74 of 974 flagged treated (7.6%)']),
   ('ok',   ['HA-VTE 0.9% vs 0.7% (alert vs control)',
             'RD 2.2 per 1,000 (95% CI −0.4 to 4.8); P = .10'])]),
 ('AI-ECG trial', '15,965 adults; outcome 90-day mortality', [
   ('ok',   ['Deep learning model on 12-lead ECG',
             'Top 5% of risk flagged 8.9%; AUC 0.886',
             'Captured 49.5% of control-group deaths']),
   ('ok',   ['Automatic smartphone message to the',
             'attending physician, sent immediately',
             'About 4 alerts per physician per month']),
   ('nr',   ['Attending physician decides',
             'Individual decisions not recorded']),
   ('ok',   ['Flexible: test, monitor or escalate',
             'Flagged, alert vs control: ICU 16.9% vs 12.5%,',
             'echocardiography 44.6% vs 34.9%']),
   ('ok',   ['90-day mortality 3.6% vs 4.3% (HR 0.83)',
             'Flagged patients: 16.0% vs 23.0% (HR 0.69)'])]),
]
W, ROW, GAP, HEAD = 6.5, 0.50, 0.15, 0.42
LEFT_W, LANE_X, LANE_W = 1.40, (1.50, 4.05), 2.40
FOOT = 0.30
H = HEAD + 0.08 + 5 * ROW + 4 * GAP + 0.10 + FOOT
FS = 7.4

fig = plt.figure(figsize=(W, H), dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
fit = []   # (text artist, available width in inches) for the layout check below
top_rows = H - HEAD - 0.08


def row_top(i):
    return top_rows - i * (ROW + GAP)


for (title, sub, _), x0 in zip(LANES, LANE_X):
    ax.text(x0 + LANE_W / 2, H - 0.13, title, ha='center', va='center', fontsize=9, weight='bold', color=INK)
    t = ax.text(x0 + LANE_W / 2, H - 0.31, sub, ha='center', va='center', fontsize=7.4, color=GRAY)
    fit.append((t, LANE_W))
    ax.plot([x0, x0 + LANE_W], [H - HEAD - 0.02] * 2, color=GRAY, lw=0.6)

for i, (name, desc) in enumerate(STEPS):
    yc = row_top(i) - ROW / 2
    ax.text(0.02, yc + 0.12, name, ha='left', va='center', fontsize=8.6, weight='bold', color=INK)
    t = ax.text(0.02, yc - 0.07, desc, ha='left', va='center', fontsize=7.0, color=GRAY,
                style='italic', linespacing=1.15)
    fit.append((t, LEFT_W))

for (_, _, boxes), x0 in zip(LANES, LANE_X):
    for i, (kind, lines) in enumerate(boxes):
        yt = row_top(i)
        style = dict(ok=dict(fc=BOX_FILL, ec=BLUE, lw=0.8, ls='-'),
                     lost=dict(fc=AMBER_FILL, ec=AMBER, lw=1.4, ls='-'),
                     nr=dict(fc='white', ec=NR_EDGE, lw=0.9, ls=(0, (3, 2))))[kind]
        ax.add_patch(FancyBboxPatch((x0, yt - ROW), LANE_W, ROW, boxstyle='round,pad=0,rounding_size=0.06',
                                    fc=style['fc'], ec=style['ec'], lw=style['lw'], ls=style['ls']))
        n = len(lines)
        lh = 0.135
        for k, line in enumerate(lines):
            y = yt - ROW / 2 + (n - 1) * lh / 2 - k * lh
            x = x0 + 0.08
            if line.startswith('▼'):
                ax.plot(x + 0.035, y, marker='v', ms=4.2, color=AMBER, mec=AMBER)
                line, x = line[1:], x + 0.09
            t = ax.text(x, y, line, ha='left', va='center', fontsize=FS, color=INK)
            fit.append((t, LANE_W - (x - x0) - 0.05))
        if i < 4:
            xc = x0 + LANE_W / 2
            ax.annotate('', xy=(xc, row_top(i + 1) + 0.005), xytext=(xc, yt - ROW - 0.005),
                        arrowprops=dict(arrowstyle='-|>', color=GRAY, lw=0.8, mutation_scale=7))

ly = FOOT - 0.14
ax.add_patch(Rectangle((1.50, ly - 0.055), 0.2, 0.11, fc=AMBER_FILL, ec=AMBER, lw=1.2))
ax.plot(1.60, ly, marker='v', ms=4.2, color=AMBER)
ax.text(1.76, ly, 'Step where flagged CLOT hospitalizations were lost', va='center', fontsize=7.4, color=INK)
ax.add_patch(Rectangle((4.62, ly - 0.055), 0.2, 0.11, fc='white', ec=NR_EDGE, lw=0.9, ls=(0, (3, 2))))
ax.text(4.88, ly, 'Not recorded by the trial', va='center', fontsize=7.4, color=INK)

fig.canvas.draw()
renderer = fig.canvas.get_renderer()
over = [t.get_text() for t, wd in fit if t.get_window_extent(renderer).width / fig.dpi > wd - 0.02]
if over:
    say(f'Figure 1 layout check: text wider than its box: {over}')
fig.savefig(os.path.join(FIG_DIR, 'figure1.png'), facecolor='white')
plt.close(fig)
say('wrote figures/figure1.png')

# ---------------- Figure 2: (a) CLOT pathway, (b) uptake needed for the planned effect ----------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 3.9), dpi=200,
                               gridspec_kw={'width_ratios': [1.05, 1], 'wspace': 0.38})
labels = ['Flagged (p ≥ 2.5%)', 'Reviewed by\nhematologist', 'Prophylaxis\nrecommended', 'Prophylaxis\nstarted']
vals = [FLAGGED, REVIEWED, RECOMMENDED, STARTED]
drops = [f'−{FLAGGED - REVIEWED} not reviewed', f'−{REVIEWED - RECOMMENDED} not candidates',
         f'−{RECOMMENDED - STARTED} declined']
ypos = np.arange(4)[::-1]
ax1.barh(ypos, vals, color=BLUE, height=0.55)
for y, v in zip(ypos, vals):
    ax1.text(v + 15, y, f'{v} ({v / FLAGGED:.1%})'.replace('(100.0%)', '(100%)'), va='center', fontsize=12, color=INK)
for k, t in enumerate(drops):
    ax1.text(1230, ypos[k] - 0.5, t, ha='right', va='center', fontsize=11, color=GRAY, style='italic')
ax1.set_yticks(ypos, labels, fontsize=12)
ax1.set_xlim(0, 1250); ax1.set_xticks([0, 200, 400, 600, 800, 1000, 1200])
ax1.set_xlabel('Hospitalizations (CLOT intervention arm)', fontsize=12.5)
ax1.set_title('a. Where flagged patients dropped out', fontsize=14, color=INK)
for s in ('top', 'right'):
    ax1.spines[s].set_visible(False)
ax1.tick_params(labelsize=11.5)

es = np.linspace(0.25, 1.0, 151)
need = TARGET / (f_hat * es) * 100
band = np.array([np.percentile(TARGET / (f * e), [2.5, 97.5]) for e in es]) * 100   # 95% UI from f
ax2.axvspan(ADULT_E[0] * 100, ADULT_E[1] * 100, color=BAND, lw=0)
ax2.fill_between(es * 100, band[:, 0], band[:, 1], color=BLUE, alpha=0.16, lw=0)
ax2.plot(es * 100, need, color=BLUE, lw=2)
LBL = {0.5: (43.5, 84, 'left'), 0.75: (77, 67, 'left'), 1.0: (100, 59, 'right')}
for e in (0.5, 0.75, 1.0):
    v = TARGET / (f_hat * e) * 100
    ax2.plot(e * 100, v, 'o', color=BLUE, ms=6)
    xx, yy, ha = LBL[e]
    ax2.text(xx, yy, f'{v:.0f}%', fontsize=12, color=INK, ha=ha)
ulo, uhi = ui(u)
ax2.axhspan(ulo * 100, uhi * 100, color=INK, alpha=0.10, lw=0)
ax2.axhline(u_hat * 100, color=INK, ls='--', lw=1)
ax2.text(26.5, u_hat * 100 + 3.5, f'observed uptake {u_hat:.1%} (shaded: 95% UI)', fontsize=11, color=INK)
ax2.axhline(100, color=GRAY, ls=':', lw=1)
ax2.text(99, 103, '100% = all flagged treated', fontsize=11, color=GRAY, ha='right')
ax2.text(55, 112, 'adult\nefficacy*', fontsize=11, color=BLUE, ha='center')
ax2.text(26.5, 48, f'at 25%: {TARGET / (f_hat * 0.25):.0%}\n(off scale)', fontsize=11, color=INK)
ax2.set_xlim(24, 101)
ax2.set_ylim(0, 125)
ax2.set_xticks([25, 50, 75, 100])
ax2.set_xlabel('Assumed risk reduction from prophylaxis (%)', fontsize=12.5)
ax2.set_ylabel('Uptake needed (%)', fontsize=12.5)
ax2.set_title('b. Uptake needed to reach the design effect', fontsize=14, color=INK)
for s in ('top', 'right'):
    ax2.spines[s].set_visible(False)
ax2.tick_params(labelsize=11.5)
fig.savefig(os.path.join(FIG_DIR, 'figure2.png'), bbox_inches='tight', pad_inches=0.04, facecolor='white')
plt.close(fig)
say('wrote figures/figure2.png')

# ---------------- Figure 3: maximum reduction in each fix-one-step scenario ----------------
# dumbbell from e = 50% (open circle) to e = 100% (filled circle); shading spans the 95% UI limits
SOFT, NEUTRAL, NEUTRAL_SOFT, GRID = '#c9dbef', '#737c8a', '#e1e4e8', '#e7e9ee'
FW, FH = 6.5, 730 / 300                  # inches; 1950 x 730 px at 300 dpi
AX_L, AX_W = 1.72, 3.30
fig = plt.figure(figsize=(FW, FH), dpi=300)
bx = fig.add_axes([AX_L / FW, (FH - 2.03) / FH, AX_W / FW, 1.68 / FH])
tr = matplotlib.transforms.blended_transform_factory(bx.transAxes, bx.transData)
ROWS3 = [('Observed', 'Observed', ''),
         ('All flagged reviewed', 'All flagged hospitalizations reviewed (d = 1)', '$d$ = 1, '),
         ('All recommendations accepted', 'All recommendations accepted (a = 1)', '$a$ = 1, '),
         ('Both repaired', 'Both repaired (d = 1, a = 1)', '$d$ = $a$ = 1, '),
         ('Oracle: all flagged treated', 'Oracle: every flagged hospitalization treated (u = 1)', '')]
for i, (label, key, pre) in enumerate(ROWS3):
    pt, uu = scenario_draws[key]
    y = len(ROWS3) - 1 - i
    r50, r100 = f_hat * pt * 50, f_hat * pt * 100
    lo, hi = ui(f * uu * 0.5)[0] * 100, ui(f * uu * 1.0)[1] * 100
    reach = r100 >= TARGET * 100
    col, soft = (BLUE, SOFT) if reach else (NEUTRAL, NEUTRAL_SOFT)
    bx.plot([lo, hi], [y, y], color=soft, lw=9, solid_capstyle='butt', zorder=1)
    bx.plot([r50, r100], [y, y], color=col, lw=2.2, zorder=3)
    bx.plot(r50, y, 'o', ms=6.5, mfc='white', mec=col, mew=1.5, zorder=4)
    bx.plot(r100, y, 'o', ms=6.5, mfc=col, mec=col, zorder=4)
    u_txt = f'{pt:.1%}'.replace('100.0%', '100%')
    bx.text(-0.025, y + 0.17, label, transform=tr, ha='right', va='center', fontsize=8, color=INK)
    bx.text(-0.025, y - 0.22, f'{pre}$u$ = {u_txt}', transform=tr, ha='right', va='center', fontsize=7.1,
            color=GRAY)
    if reach:
        bx.text(1.03, y, f'reaches target if $e$ ≥ {TARGET / (f_hat * pt):.0%}', transform=tr,
                va='center', fontsize=7.6, color=INK)
    else:
        bx.text(1.03, y, 'cannot reach target', transform=tr, va='center', fontsize=7.6, color=NEUTRAL)
bx.vlines(TARGET * 100, -0.55, 4.3, color=INK, lw=0.9, ls=(0, (3, 2)), zorder=2)
bx.text(TARGET * 100, 4.36, 'planned 40.5%', ha='center', va='bottom', fontsize=7.5, color=INK)
bx.set_ylim(-0.55, 4.6)
bx.set_xlim(0, 95)
bx.set_xticks([0, 20, 40, 60, 80])
bx.set_xticklabels([f'{t}%' for t in [0, 20, 40, 60, 80]])
bx.set_yticks([])
for t in [0, 20, 40, 60, 80]:
    bx.axvline(t, color=GRID, lw=0.6, zorder=0)
for s in ('top', 'right', 'left'):
    bx.spines[s].set_visible(False)
bx.spines['bottom'].set_color(GRAY)
bx.spines['bottom'].set_linewidth(0.6)
bx.tick_params(axis='x', labelsize=7.5, color=GRAY, length=3)
bx.set_xlabel('Maximum relative reduction in HA-VTE', fontsize=8, color=INK, labelpad=3)
fig.text(0.06 / FW, (FH - 0.15) / FH, 'CLOT: what each repaired step could achieve', fontsize=9, color=INK,
         va='center')
fig.legend([plt.Line2D([], [], marker='o', ls='', mfc='white', mec=BLUE, mew=1.5, ms=6),
            plt.Line2D([], [], marker='o', ls='', mfc=BLUE, mec=BLUE, ms=6),
            Patch(facecolor=SOFT, edgecolor='none')],
           ['$e$ = 50%', '$e$ = 100%', '95% UI'], ncol=3, loc='center right',
           bbox_to_anchor=((AX_L + AX_W) / FW, (FH - 0.15) / FH), frameon=False, fontsize=7.5,
           handlelength=1.3, handleheight=0.9, columnspacing=1.3, handletextpad=0.45, borderaxespad=0)
fig.savefig(os.path.join(FIG_DIR, 'figure3.png'), facecolor='white')
plt.close(fig)
say('wrote figures/figure3.png')

# ---------------- Supplementary Figure S1: maximum reduction for every uptake x effectiveness ----------------
SEQ_BLUE = ['#cce3fd', '#b6d5f8', '#9dc8f7', '#84b9f3', '#6aabf1', '#519ced', '#338ced',
            '#257de0', '#2370cd', '#1b64be', '#1757ac', '#0f4a96', '#0e3d7e']   # one hue, light -> dark
cmap = LinearSegmentedColormap.from_list('seq_blue', SEQ_BLUE)
EE, UU = np.meshgrid(np.linspace(25, 100, 301), np.linspace(0, 100, 401))
RR = f_hat * (EE / 100) * (UU / 100) * 100          # Equation 1, in %
f_lo, f_hi = ui(f)

fig, ax = plt.subplots(figsize=(6.5, 3.5), dpi=300)
im = ax.pcolormesh(EE, UU, RR, cmap=cmap, vmin=0, vmax=90, shading='auto', rasterized=True)
c1 = ax.contour(EE, UU, RR, levels=[10, 20, 30], colors=GRAY, linewidths=0.5)
ax.clabel(c1, fmt='%d%%', fontsize=6.8, inline=True, inline_spacing=2,
          manual=[(90, 12), (90, 25), (90, 38)])
c2 = ax.contour(EE, UU, RR, levels=[50, 60, 70, 80], colors='white', linewidths=0.5)
ax.clabel(c2, fmt='%d%%', fontsize=6.8, inline=True, inline_spacing=2,
          manual=[(93, 62), (95, 74), (97, 84), (98, 95)])
for fb in (f_lo, f_hi):                              # planned-effect curve at the 95% UI limits of f
    ax.contour(EE, UU, fb * EE * UU / 100, levels=[TARGET * 100], colors=INK, linewidths=0.8,
               linestyles=[(0, (1, 1.5))])
ct = ax.contour(EE, UU, RR, levels=[TARGET * 100], colors=INK, linewidths=1.8)
ax.clabel(ct, fmt={TARGET * 100: 'planned 40.5%'}, fontsize=7.5, inline=True, manual=[(68, 69)])
for x_ in (53, 57):
    ax.vlines(x_, 0, 100, color=INK, lw=0.6, ls=(0, (2, 2)))
ax.text(55, 107.5, 'adult efficacy*', ha='center', va='bottom', fontsize=7.2, color=INK)
SCEN_LINES = [('Observed', u_hat), ('All flagged reviewed', r_hat * a_hat),
              ('All recommendations accepted', d_hat * r_hat), ('Both repaired', r_hat),
              ('Oracle', 1.0)]
for name, uu in SCEN_LINES:
    ax.axhline(uu * 100, color=INK, lw=0.8, ls=(0, (4, 2)))
    lab = f'{name} ({uu:.1%})'.replace('(100.0%)', '(100%)')
    ax.text(25.8, uu * 100 + 1.2, lab, fontsize=7.2, color=INK, va='bottom',
            bbox=dict(fc='white', ec='none', alpha=0.72, pad=0.8))
    e_need = TARGET / (f_hat * uu)
    if e_need <= 1:
        ax.plot(e_need * 100, uu * 100, 'o', ms=5.5, mfc='white', mec=INK, mew=1.1, zorder=5)
        ax.text(e_need * 100 + (1.3 if uu < 1 else 0), uu * 100 + 1.4, f'e = {e_need:.0%}', fontsize=7.4,
                color=INK, va='bottom', ha='left' if uu < 1 else 'center', weight='bold',
                bbox=dict(fc='white', ec='none', alpha=0.8, pad=0.8))
ax.set_xlim(25, 100); ax.set_ylim(0, 114)
ax.set_xticks([30, 40, 50, 60, 70, 80, 90, 100]); ax.set_yticks([0, 20, 40, 60, 80, 100])
ax.set_xlabel('Assumed risk reduction from prophylaxis, e (%)', fontsize=8.5)
ax.set_ylabel('Uptake among flagged\nhospitalizations, u (%)', fontsize=8.5)
ax.tick_params(labelsize=7.5)
for s in ax.spines.values():
    s.set_color(GRAY); s.set_linewidth(0.6)
cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02, ticks=[0, 20, 40, 60, 80])
cb.set_label('Maximum relative reduction in HA-VTE (%)', fontsize=8)
cb.ax.tick_params(labelsize=7.5); cb.outline.set_linewidth(0.5)
fig.savefig(os.path.join(FIG_DIR, 'figureS1.png'), bbox_inches='tight', pad_inches=0.03, facecolor='white')
plt.close(fig)
say(f'wrote figures/figureS1.png (dotted curves at the 95% UI limits of f: {pct(f_lo)} and {pct(f_hi)})')
say('wrote results/table2_fix_one_step.csv, results/tableS2_by_effectiveness.csv, results/numbers.txt')

with open(os.path.join(RES_DIR, 'numbers.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(_lines) + '\n')
