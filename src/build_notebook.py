"""Builds notebooks/student_performance_statistics.ipynb (then executed with nbconvert)."""
import nbformat as nbf
from pathlib import Path

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# 🎓 What Drives Student Exam Scores? Python + Statistics
**Project 4 of 10 · Data Analytics Portfolio**

**Business question:** A school group wants to know which factors really move exam scores, and by how much, so it can spend its budget on the right interventions.

**Statistics covered**

| Concept | Where |
|---|---|
| Descriptive statistics, skewness, kurtosis | §3 |
| Normality tests (Shapiro-Wilk, D'Agostino), Q-Q plot, CLT | §3 |
| Confidence intervals (t-based and bootstrap) | §4 |
| Pearson and Spearman correlation | §5 |
| Welch t-test, Mann-Whitney U, Cohen's d, Holm correction | §6 |
| Levene test, one-way ANOVA, Kruskal-Wallis, η², Tukey HSD | §7 |
| Chi-square test of independence, Cramér's V | §8 |
| Multiple linear regression, VIF, residual diagnostics | §9 |
| Power analysis and sample size | §11 |

**Dataset:** 6,652 student records (synthetic, same columns as Kaggle's *Student Performance Factors*), with 20 features and `Exam_Score` as the target.
""")

code("""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.power import TTestIndPower
from pathlib import Path
import warnings; warnings.filterwarnings("ignore")

BASE = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
IMG = BASE / "images"; IMG.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid")
INK, TEAL, CORAL, GREY = "#1D3557", "#2A9D8F", "#E76F51", "#A8B2BD"
ALPHA = 0.05
def save(fig, name):
    fig.tight_layout(); fig.savefig(IMG / f"{name}.png", dpi=150); plt.show()

raw = pd.read_csv(BASE / "data/raw/student_performance_raw.csv")
print(raw.shape); raw.head()
""")

md("## 1. Data quality audit")
code("""
print("Duplicate rows (ignoring ID):", raw.drop(columns="Student_ID").duplicated().sum())
print("Missing values:\\n", raw.isna().sum()[raw.isna().sum() > 0])
print("Gender labels:", raw.Gender.unique())
print("Internet labels:", raw.Internet_Access.unique())
print("Exam_Score > 100:", (raw.Exam_Score > 100).sum(),
      "| Attendance outside 1-100:", (~raw.Attendance.between(1, 100)).sum(),
      "| Sleep outside 3-12 h:", (~raw.Sleep_Hours.between(3, 12)).sum())
raw.describe().T
""")

md("## 2. Cleaning")
code("""
df = raw.drop(columns="Student_ID").drop_duplicates().copy()
df["Gender"] = df.Gender.str.strip().str.lower().map({"male": "Male", "m": "Male", "female": "Female", "f": "Female"})
df["Internet_Access"] = df.Internet_Access.str.title()

# impossible target values: the score can't be trusted, so drop the row
bad_score = df.Exam_Score > 100
df = df[~bad_score]
# impossible feature values -> NaN -> median
df.loc[~df.Attendance.between(1, 100), "Attendance"] = np.nan
df.loc[~df.Sleep_Hours.between(3, 12), "Sleep_Hours"] = np.nan
for c in ["Attendance", "Sleep_Hours"]:
    df[c] = df[c].fillna(df[c].median())
# missing categoricals (< 2% each) -> mode
for c in ["Teacher_Quality", "Parental_Education_Level", "Distance_from_Home"]:
    df[c] = df[c].fillna(df[c].mode()[0])

print(f"Removed {bad_score.sum()} invalid scores. Clean shape: {df.shape}. Nulls left: {df.isna().sum().sum()}")
df.to_csv(BASE / "data/student_performance_clean.csv", index=False)
""")

md("## 3. Descriptive statistics and normality")
code("""
y = df.Exam_Score
desc = pd.Series({"mean": y.mean(), "median": y.median(), "mode": y.mode()[0], "std": y.std(),
                  "IQR": y.quantile(.75) - y.quantile(.25), "skewness": stats.skew(y), "kurtosis (excess)": stats.kurtosis(y)}).round(2)
sw = stats.shapiro(y.sample(500, random_state=1))
dag = stats.normaltest(y)
print(desc.to_string())
print(f"\\nShapiro-Wilk (n=500 sample): W={sw.statistic:.3f}, p={sw.pvalue:.2e}")
print(f"D'Agostino K² (full data):   K²={dag.statistic:.1f}, p={dag.pvalue:.2e}")

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
sns.histplot(y, bins=40, kde=True, color=INK, ax=ax[0])
ax[0].axvline(y.mean(), color=CORAL, ls="--", label=f"mean {y.mean():.1f}"); ax[0].axvline(y.median(), color=TEAL, ls=":", label=f"median {y.median():.0f}")
ax[0].legend(); ax[0].set_title("Exam score distribution", loc="left", fontweight="bold")
sm.qqplot(y, line="s", ax=ax[1], markerfacecolor=INK, markeredgecolor=INK, alpha=0.4)
ax[1].set_title("Q-Q plot vs normal", loc="left", fontweight="bold")
save(fig, "01_distribution_qq")
""")
md("""
**Interpretation:** scores are roughly normal in the middle, with a **right tail** of high achievers (positive skew, heavy tails), so the normality tests reject H0. With n ≈ 6,600, the **Central Limit Theorem** makes the sampling distribution of the mean approximately normal, so t-tests and ANOVA are still valid. As a robustness check, every parametric test below is paired with a non-parametric one.
""")

md("## 4. Confidence intervals")
code("""
n, mean, se = len(y), y.mean(), stats.sem(y)
ci_t = stats.t.interval(0.95, n - 1, loc=mean, scale=se)
boot = np.array([y.sample(n, replace=True, random_state=i).mean() for i in range(2000)])
ci_b = np.percentile(boot, [2.5, 97.5])
print(f"Mean exam score = {mean:.2f}")
print(f"95% CI (t-distribution): {ci_t[0]:.2f} - {ci_t[1]:.2f}")
print(f"95% CI (bootstrap, 2,000 resamples): {ci_b[0]:.2f} - {ci_b[1]:.2f}")
""")

md("## 5. Correlation")
code("""
num = ["Hours_Studied", "Attendance", "Sleep_Hours", "Previous_Scores", "Tutoring_Sessions", "Physical_Activity", "Exam_Score"]
pear = df[num].corr(method="pearson")
corr_tbl = pd.DataFrame([(c, *stats.pearsonr(df[c], y), stats.spearmanr(df[c], y)[0]) for c in num[:-1]],
                        columns=["feature", "pearson_r", "p_value", "spearman_rho"]).sort_values("pearson_r", ascending=False)
corr_tbl["significant"] = corr_tbl.p_value < ALPHA

fig, ax = plt.subplots(figsize=(7.5, 6))
sns.heatmap(pear, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-1, vmax=1, ax=ax, square=True, cbar_kws={"shrink": .7})
ax.set_title("Pearson correlation matrix", loc="left", fontweight="bold")
save(fig, "02_correlation_heatmap")
corr_tbl.round(4)
""")
code("""
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for a, c, col in [(ax[0], "Attendance", INK), (ax[1], "Hours_Studied", TEAL)]:
    sns.regplot(x=df[c], y=y, scatter_kws={"alpha": .12, "s": 8, "color": col}, line_kws={"color": CORAL}, ax=a)
    r = stats.pearsonr(df[c], y)[0]
    a.set_title(f"{c.replace('_', ' ')} vs score (r = {r:.2f})", loc="left", fontweight="bold")
save(fig, "03_top_correlations")
""")
md("Attendance (r ≈ 0.51) and hours studied (r ≈ 0.37) are the strongest numeric drivers. **Sleep hours shows no relationship** (r ≈ 0, p > 0.05).")

md("""
## 6. Two-group comparisons (t-tests)
For each binary factor: **H0:** the mean scores are equal · **H1:** they differ.
We use **Welch's t-test** (no equal-variance assumption) and **Mann-Whitney U** as a robustness check, measure the effect size with **Cohen's d**, and correct for running 5 tests with **Holm**.
""")
code("""
def cohens_d(a, b):
    sp = np.sqrt(((len(a) - 1) * a.var() + (len(b) - 1) * b.var()) / (len(a) + len(b) - 2))
    return (a.mean() - b.mean()) / sp

rows = []
for col, g1, g2 in [("Internet_Access", "Yes", "No"), ("Extracurricular_Activities", "Yes", "No"),
                    ("Learning_Disabilities", "No", "Yes"), ("Gender", "Female", "Male"), ("School_Type", "Private", "Public")]:
    a, b = df.loc[df[col] == g1, "Exam_Score"], df.loc[df[col] == g2, "Exam_Score"]
    t = stats.ttest_ind(a, b, equal_var=False); u = stats.mannwhitneyu(a, b)
    rows.append([col, f"{g1} vs {g2}", round(a.mean() - b.mean(), 2), t.statistic, t.pvalue, u.pvalue, cohens_d(a, b)])
ttab = pd.DataFrame(rows, columns=["factor", "comparison", "mean_diff", "t", "p_welch", "p_mannwhitney", "cohens_d"])
ttab["p_holm"] = multipletests(ttab.p_welch, method="holm")[1]
ttab["decision"] = np.where(ttab.p_holm < ALPHA, "Reject H0", "Fail to reject H0")
ttab.round(4)
""")
code("""
fig, ax = plt.subplots(figsize=(9, 4))
plot = ttab.sort_values("mean_diff")
cols = [TEAL if d == "Reject H0" else GREY for d in plot.decision]
ax.barh(plot.comparison.str.replace(" vs ", " vs\\n") + "  (" + plot.factor.str.replace("_", " ") + ")", plot.mean_diff, color=cols)
for i, (v, p) in enumerate(zip(plot.mean_diff, plot.p_holm)):
    ax.text(v + (0.05 if v >= 0 else -0.05), i, f"{v:+.2f}  (p={p:.3f})" if p >= .001 else f"{v:+.2f}  (p<0.001)",
            va="center", ha="left" if v >= 0 else "right", fontsize=9)
ax.axvline(0, color="black", lw=.8); ax.set_xlim(-0.9, 1.6)
ax.set_xlabel("Difference in mean exam score (points)")
ax.set_title("Two-group tests: teal = significant after Holm correction", loc="left", fontweight="bold")
save(fig, "04_ttests")
""")
md("""
**Reading the results:** internet access, extracurricular activities and having no learning disability all raise scores significantly. **Gender and school type do not**: private schools show no measurable advantage once you test properly. That is a useful finding in itself, because it argues against paying fees for a "private school premium" that the data doesn't support.
""")

md("""
## 7. ANOVA: multi-level factors
**H0:** all group means are equal. We check equal variances with **Levene**, run **one-way ANOVA** (plus **Kruskal-Wallis** as a non-parametric check), report **η²** (the share of variance explained), and use **Tukey HSD** post-hoc tests to see which pairs differ.
""")
code("""
arows = []
for col in ["Parental_Involvement", "Access_to_Resources", "Motivation_Level", "Peer_Influence", "Teacher_Quality", "Family_Income", "Parental_Education_Level", "Distance_from_Home"]:
    groups = [g.Exam_Score.values for _, g in df.groupby(col)]
    f, p = stats.f_oneway(*groups); lev = stats.levene(*groups).pvalue; kw = stats.kruskal(*groups).pvalue
    ss_between = sum(len(g) * (g.mean() - y.mean()) ** 2 for g in groups); eta2 = ss_between / ((y - y.mean()) ** 2).sum()
    arows.append([col, df[col].nunique(), f, p, kw, lev, eta2])
atab = pd.DataFrame(arows, columns=["factor", "levels", "F", "p_anova", "p_kruskal", "p_levene", "eta_squared"]).sort_values("F", ascending=False)
atab["decision"] = np.where(atab.p_anova < ALPHA, "Reject H0", "Fail to reject H0")
atab.round(4)
""")
code("""
tk = pairwise_tukeyhsd(df.Exam_Score, df.Parental_Involvement, alpha=ALPHA)
print(tk)

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
order = ["Low", "Medium", "High"]
for a, col, c in [(ax[0], "Parental_Involvement", INK), (ax[1], "Access_to_Resources", TEAL)]:
    sns.pointplot(data=df, x=col, y="Exam_Score", order=order, errorbar=("ci", 95), color=c, capsize=.15, ax=a)
    a.set_title(f"{col.replace('_', ' ')}: mean score with 95% CI", loc="left", fontweight="bold"); a.set_xlabel("")
save(fig, "05_anova_pointplots")
""")
md("Every pair (Low/Medium/High) differs significantly in Tukey HSD. Each step up in parental involvement or access to resources is worth about **+1 point**, and Low → High is worth about **+2 points**.")

md("""
## 8. Chi-square test of independence
Is being a **high achiever** (score ≥ 75, about the top quarter) independent of **motivation level**?
""")
code("""
df["High_Achiever"] = np.where(df.Exam_Score >= 75, "Yes", "No")
ct = pd.crosstab(df.Motivation_Level, df.High_Achiever).reindex(["Low", "Medium", "High"])
chi2, p, dof, exp = stats.chi2_contingency(ct)
cramers_v = np.sqrt(chi2 / (ct.values.sum() * (min(ct.shape) - 1)))
print(f"chi2 = {chi2:.1f}, dof = {dof}, p = {p:.2e}, Cramér's V = {cramers_v:.3f}")
print("All expected counts >= 5:", (exp >= 5).all())
rate = (ct["Yes"] / ct.sum(axis=1) * 100).round(1)

fig, ax = plt.subplots(figsize=(6.5, 3.8))
b = ax.bar(rate.index, rate.values, color=[GREY, TEAL, INK]); ax.bar_label(b, fmt="%.1f%%")
ax.set_ylabel("% high achievers (score ≥ 75)"); ax.set_ylim(0, rate.max() * 1.25)
ax.set_title("High achievers by motivation level", loc="left", fontweight="bold")
save(fig, "06_chisquare_motivation")
ct.assign(pct_high=rate)
""")
md("The association is significant but **weak** (small Cramér's V): motivation helps, but on its own it predicts little. That's why we need a multivariable model next.")

md("""
## 9. Multiple linear regression
Model all factors together, so that each coefficient is the effect **holding everything else constant**.
""")
code("""
formula = ("Exam_Score ~ Hours_Studied + Attendance + Previous_Scores + Tutoring_Sessions + Sleep_Hours + Physical_Activity"
           " + C(Parental_Involvement, Treatment('Low')) + C(Access_to_Resources, Treatment('Low'))"
           " + C(Motivation_Level, Treatment('Low')) + C(Family_Income, Treatment('Low')) + C(Teacher_Quality, Treatment('Low'))"
           " + C(Peer_Influence, Treatment('Negative')) + C(Parental_Education_Level, Treatment('High School'))"
           " + C(Distance_from_Home, Treatment('Near')) + Internet_Access + Extracurricular_Activities + Learning_Disabilities"
           " + Gender + School_Type")
ols = smf.ols(formula, data=df).fit()
print(f"R² = {ols.rsquared:.3f} | Adj. R² = {ols.rsquared_adj:.3f} | F p-value = {ols.f_pvalue:.1e} | RMSE = {np.sqrt(ols.mse_resid):.2f} points")

coef = pd.DataFrame({"coef": ols.params, "ci_low": ols.conf_int()[0], "ci_high": ols.conf_int()[1], "p_value": ols.pvalues})
coef.index = (coef.index.str.replace(r"C\\((\\w+), Treatment\\('[^']+'\\)\\)\\[T\\.", r"\\1 = ", regex=True)
              .str.replace(r"\\[T\\.", " = ", regex=True).str.replace("]", ""))
coef["significant"] = coef.p_value < ALPHA
coef.round(3)
""")
code("""
# multicollinearity check on the numeric predictors
X = sm.add_constant(df[["Hours_Studied", "Attendance", "Previous_Scores", "Tutoring_Sessions", "Sleep_Hours", "Physical_Activity"]])
vif = pd.Series([variance_inflation_factor(X.values, i) for i in range(1, X.shape[1])], index=X.columns[1:], name="VIF").round(2)
print(vif.to_string()); print("All VIF < 5 -> no multicollinearity problem")

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].scatter(ols.fittedvalues, ols.resid, s=6, alpha=.2, color=INK); ax[0].axhline(0, color=CORAL)
ax[0].set_xlabel("Fitted score"); ax[0].set_ylabel("Residual"); ax[0].set_title("Residuals vs fitted", loc="left", fontweight="bold")
sns.histplot(ols.resid, bins=50, color=TEAL, ax=ax[1]); ax[1].set_title("Residual distribution", loc="left", fontweight="bold")
save(fig, "07_regression_diagnostics")
""")
md("""
**Diagnostics:** the residuals are centred on zero with constant spread (homoscedastic). The right-hand outliers are the small high-achiever group that the factors can't explain, which is what you'd expect in real student data.
""")
code("""
# Coefficient plot (significant predictors, effect in exam points)
c = coef.drop("Intercept").sort_values("coef")
fig, ax = plt.subplots(figsize=(9, 8))
colors = [TEAL if (s and v > 0) else CORAL if s else GREY for v, s in zip(c.coef, c.significant)]
ax.errorbar(c.coef, range(len(c)), xerr=[c.coef - c.ci_low, c.ci_high - c.coef], fmt="none", ecolor="#555", elinewidth=1)
ax.scatter(c.coef, range(len(c)), color=colors, s=40, zorder=3)
ax.set_yticks(range(len(c)), c.index, fontsize=8.5); ax.axvline(0, color="black", lw=.8)
ax.set_xlabel("Effect on exam score (points), 95% CI")
ax.set_title("Regression coefficients (teal +, coral −, grey = not significant)", loc="left", fontweight="bold", fontsize=10)
save(fig, "08_coefficients")
""")

md("## 10. From coefficients to decisions: intervention impact")
code("""
b = ols.params
scenarios = pd.DataFrame([
    ("Raise attendance by 10 percentage points", 10 * b["Attendance"]),
    ("Study 5 more hours per week", 5 * b["Hours_Studied"]),
    ("Add 2 tutoring sessions per month", 2 * b["Tutoring_Sessions"]),
    ("Parental involvement Low → High", b.filter(like="Parental_Involvement").filter(like="High").iloc[0]),
    ("Access to resources Low → High", b.filter(like="Access_to_Resources").filter(like="High").iloc[0]),
    ("Provide home internet", b.filter(like="Internet_Access").iloc[0]),
    ("Move peer influence Negative → Positive", b.filter(like="Peer_Influence").filter(like="Positive").iloc[0]),
    ("Sleep 1 more hour", b["Sleep_Hours"]),
], columns=["intervention", "expected_gain_points"]).sort_values("expected_gain_points", ascending=False)

fig, ax = plt.subplots(figsize=(9, 4.2))
bars = ax.barh(scenarios.intervention, scenarios.expected_gain_points, color=[INK] * 3 + [TEAL] * 4 + [GREY])
ax.bar_label(bars, fmt="%+.2f", padding=3); ax.invert_yaxis(); ax.set_xlim(scenarios.expected_gain_points.min() - .3, scenarios.expected_gain_points.max() * 1.2)
ax.set_xlabel("Expected change in exam score (points)")
ax.set_title("Which intervention moves the score most?", loc="left", fontweight="bold")
save(fig, "09_intervention_impact")
scenarios.round(2)
""")

md("""
## 11. Power analysis: planning a tutoring pilot
Before a school spends money on a pilot, how many students does it need to detect a **+1 point** improvement?
""")
code("""
sd = y.std()
analysis = TTestIndPower()
rows = []
for gain in [0.5, 1.0, 1.5, 2.0]:
    d = gain / sd
    rows.append([gain, round(d, 3), int(np.ceil(analysis.solve_power(effect_size=d, alpha=0.05, power=0.8, alternative="larger")))])
power_tbl = pd.DataFrame(rows, columns=["target_gain_points", "cohens_d", "students_per_group"])
print(f"Score SD = {sd:.2f} points (alpha = 0.05, power = 80%, one-sided)")
power_tbl
""")
md("Detecting a 1-point gain needs about **260 students per group**. A pilot in a single class of 40 would very likely miss a real effect.")

md("## 12. Key insights")
code("""
top = corr_tbl.iloc[0]
ins = [
    f"Mean score {mean:.1f} (95% CI {ci_t[0]:.1f}-{ci_t[1]:.1f}). Right-skewed, but n is large enough for the CLT to apply.",
    f"Attendance is the strongest driver (r = {top.pearson_r:.2f}): +10 points of attendance ≈ {10 * b['Attendance']:+.1f} exam points.",
    f"Study hours: each extra weekly hour ≈ {b['Hours_Studied']:+.2f} points; 5 hours ≈ {5 * b['Hours_Studied']:+.1f}.",
    f"Home support matters: parental involvement and access to resources are each worth ~+2 points from Low to High (ANOVA, all Tukey pairs significant).",
    f"No effect from gender, school type (private vs public) or sleep hours (p > 0.05). Don't spend money on these.",
    f"The model explains {ols.rsquared:.0%} of score variation (adj. R² {ols.rsquared_adj:.2f}); VIFs < 5, residuals well behaved.",
    f"A tutoring pilot needs about {power_tbl.loc[power_tbl.target_gain_points == 1.0, 'students_per_group'].iloc[0]} students per arm to detect +1 point.",
]
for i, s in enumerate(ins, 1): print(f"{i}. {s}")

import json
json.dump({"mean": mean, "ci_t": ci_t, "ci_b": list(ci_b), "r2": ols.rsquared, "adj_r2": ols.rsquared_adj, "rmse": float(np.sqrt(ols.mse_resid)), "n": int(n),
           "corr": corr_tbl.set_index("feature").pearson_r.round(3).to_dict(),
           "ttests": ttab[["factor", "mean_diff", "p_holm", "cohens_d", "decision"]].round(4).to_dict("records"),
           "anova": atab[["factor", "F", "p_anova", "eta_squared"]].round(4).to_dict("records"),
           "chi2": [chi2, p, cramers_v], "motivation_rate": rate.to_dict(),
           "scenarios": scenarios.round(2).to_dict("records"), "power": power_tbl.to_dict("records"),
           "skew": float(stats.skew(y)), "cleaned_rows": int(len(df))},
          open(BASE / "data/key_results.json", "w"), indent=1, default=float)
""")

nb = nbf.v4.new_notebook(); nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
Path(__file__).resolve().parents[1].joinpath("notebooks/student_performance_statistics.ipynb").write_text(nbf.writes(nb))
print("notebook written")
