"""
generate_data.py
Synthetic student-performance dataset (6,607 students), modelled on the column
layout of the Kaggle "Student Performance Factors" dataset.

Why synthetic: Kaggle downloads were not reachable from the build environment.
Effects are built in with known sizes, so the statistical tests in the notebook
have a "ground truth" to recover. Some factors (gender, school type) have NO
real effect on purpose, so the tests also show a correct "fail to reject H0".

The raw file includes realistic data-quality issues: missing categorical values,
inconsistent labels, impossible values (score > 100, attendance > 100, negative
sleep) and duplicate rows.

Run:  python src/generate_data.py   -> data/raw/student_performance_raw.csv
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(2024)
N = 6607
OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "student_performance_raw.csv"

def cat(levels, p):
    return rng.choice(levels, N, p=p)

df = pd.DataFrame({
    "Hours_Studied": np.clip(np.round(rng.normal(20, 6, N)), 1, 44).astype(int),
    "Attendance": np.clip(np.round(rng.uniform(60, 100, N)), 60, 100).astype(int),
    "Parental_Involvement": cat(["Low", "Medium", "High"], [0.20, 0.51, 0.29]),
    "Access_to_Resources": cat(["Low", "Medium", "High"], [0.20, 0.50, 0.30]),
    "Extracurricular_Activities": cat(["Yes", "No"], [0.60, 0.40]),
    "Sleep_Hours": np.clip(np.round(rng.normal(7, 1.5, N)), 4, 10).astype(int),
    "Previous_Scores": np.clip(np.round(rng.uniform(50, 100, N)), 50, 100).astype(int),
    "Motivation_Level": cat(["Low", "Medium", "High"], [0.29, 0.51, 0.20]),
    "Internet_Access": cat(["Yes", "No"], [0.92, 0.08]),
    "Tutoring_Sessions": np.clip(rng.poisson(1.5, N), 0, 8),
    "Family_Income": cat(["Low", "Medium", "High"], [0.40, 0.40, 0.20]),
    "Teacher_Quality": cat(["Low", "Medium", "High"], [0.10, 0.60, 0.30]),
    "School_Type": cat(["Public", "Private"], [0.70, 0.30]),
    "Peer_Influence": cat(["Negative", "Neutral", "Positive"], [0.21, 0.39, 0.40]),
    "Physical_Activity": np.clip(rng.poisson(3, N), 0, 6),
    "Learning_Disabilities": cat(["Yes", "No"], [0.11, 0.89]),
    "Parental_Education_Level": cat(["High School", "College", "Postgraduate"], [0.49, 0.31, 0.20]),
    "Distance_from_Home": cat(["Near", "Moderate", "Far"], [0.59, 0.31, 0.10]),
    "Gender": cat(["Male", "Female"], [0.58, 0.42]),
})

lvl = {"Low": 0, "Medium": 1, "High": 2}
# true data-generating process (points on the exam)
score = (
    40.0
    + 0.29 * df.Hours_Studied
    + 0.20 * df.Attendance
    + 0.05 * df.Previous_Scores
    + 0.50 * df.Tutoring_Sessions
    + 1.00 * df.Parental_Involvement.map(lvl)
    + 1.00 * df.Access_to_Resources.map(lvl)
    + 0.55 * df.Motivation_Level.map(lvl)
    + 0.50 * df.Family_Income.map(lvl)
    + 0.50 * df.Teacher_Quality.map(lvl)
    + 1.00 * (df.Internet_Access == "Yes")
    + 0.55 * (df.Extracurricular_Activities == "Yes")
    + df.Peer_Influence.map({"Negative": -1.0, "Neutral": 0.0, "Positive": 0.5})
    - 0.85 * (df.Learning_Disabilities == "Yes")
    + df.Parental_Education_Level.map({"High School": 0, "College": 0.5, "Postgraduate": 1.0})
    + df.Distance_from_Home.map({"Near": 0.5, "Moderate": 0, "Far": -0.5})
    + 0.15 * df.Physical_Activity
    + 0.0 * (df.Gender == "Female")           # no gender effect
    + 0.0 * (df.School_Type == "Private")     # no school-type effect
    + 0.0 * df.Sleep_Hours                    # no sleep effect in this cohort
    + rng.normal(0, 2.1, N)
)
# a small group of high achievers (skews the distribution, like the Kaggle data)
boost = rng.random(N) < 0.015
score = score + boost * rng.uniform(5, 30, N)
df["Exam_Score"] = np.clip(np.round(score), 55, 100).astype(int)

# ---------------- inject data-quality issues ----------------
for col, rate in [("Teacher_Quality", 0.012), ("Parental_Education_Level", 0.014), ("Distance_from_Home", 0.010)]:
    df.loc[rng.random(N) < rate, col] = np.nan
m = rng.random(N) < 0.03
df.loc[m, "Gender"] = df.loc[m, "Gender"].map({"Male": rng.choice(["male", "M"]), "Female": rng.choice(["female", "F"])})
m = rng.random(N) < 0.02
df.loc[m, "Internet_Access"] = df.loc[m, "Internet_Access"].str.upper()
df.loc[rng.choice(N, 3, replace=False), "Exam_Score"] = [101, 104, 110]       # impossible scores
df.loc[rng.choice(N, 4, replace=False), "Attendance"] = [105, 120, 0, 102]     # out-of-range attendance
df.loc[rng.choice(N, 2, replace=False), "Sleep_Hours"] = [-1, 24]              # data-entry errors
df = pd.concat([df, df.sample(45, random_state=3)], ignore_index=True)
df = df.sample(frac=1, random_state=9).reset_index(drop=True)
df.insert(0, "Student_ID", [f"S{i:05d}" for i in range(1, len(df) + 1)])

OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)
print(f"wrote {len(df):,} rows -> {OUT}")
