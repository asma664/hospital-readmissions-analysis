"""
Hospital Readmissions & Quality Performance (CMS FY2026 HRRP)
Author: Asma Jahan

Cleans and joins three public CMS Provider Data files into Tableau-ready tables:
  1. FY 2026 Hospital Readmissions Reduction Program (HRRP)   - dataset 9n3s-kdb3
  2. Hospital General Information                             - dataset xubh-q36u
  3. Patient Survey (HCAHPS) - Hospital                       - dataset dgck-syfz
Source: https://data.cms.gov/provider-data/

Usage:  python clean_and_build.py <folder with raw csvs> <output folder>
"""
import sys, os
import numpy as np
import pandas as pd

RAW, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

CONDITION = {
    "READM-30-AMI-HRRP": "Heart Attack (AMI)",
    "READM-30-HF-HRRP": "Heart Failure",
    "READM-30-PN-HRRP": "Pneumonia",
    "READM-30-COPD-HRRP": "COPD",
    "READM-30-CABG-HRRP": "CABG Surgery",
    "READM-30-HIP-KNEE-HRRP": "Hip/Knee Replacement",
}
REGION = {  # US Census regions
    **dict.fromkeys("CT ME MA NH RI VT NJ NY PA".split(), "Northeast"),
    **dict.fromkeys("IL IN MI OH WI IA KS MN MO NE ND SD".split(), "Midwest"),
    **dict.fromkeys("DE DC FL GA MD NC SC VA WV AL KY MS TN AR LA OK TX".split(), "South"),
    **dict.fromkeys("AZ CO ID MT NV NM UT WY AK CA HI OR WA".split(), "West"),
}

def num(s):
    """CMS uses text like 'Not Available' / 'Too Few to Report' -> NaN."""
    return pd.to_numeric(s, errors="coerce")

# ---------- 1. Readmissions (one row per hospital x condition) ----------
h = pd.read_csv(f"{RAW}/hrrp.csv", dtype=str)
h["Condition"] = h["Measure Name"].map(CONDITION)
for c in ["Number of Discharges", "Excess Readmission Ratio", "Predicted Readmission Rate",
          "Expected Readmission Rate", "Number of Readmissions"]:
    h[c] = num(h[c])
h = h.rename(columns={"Excess Readmission Ratio": "ERR",
                      "Predicted Readmission Rate": "Predicted Rate %",
                      "Expected Readmission Rate": "Expected Rate %"})
h["Has ERR"] = h["ERR"].notna()
h["Worse Than Expected"] = np.where(h["Has ERR"], h["ERR"] > 1, np.nan)
h["ERR Band"] = pd.cut(h["ERR"], [0, 0.95, 1.0, 1.05, 1.10, 9],
                       labels=["<0.95 (much better)", "0.95-1.00 (better)", "1.00-1.05 (slightly worse)",
                               "1.05-1.10 (worse)", ">1.10 (much worse)"])
h["Excess Readmissions (est.)"] = np.where(
    h["Has ERR"] & h["Number of Discharges"].notna(),
    (h["Predicted Rate %"] - h["Expected Rate %"]) / 100 * h["Number of Discharges"], np.nan)

# ---------- 2. Hospital attributes ----------
g = pd.read_csv(f"{RAW}/general.csv", dtype=str)
g = g[["Facility ID", "Facility Name", "City/Town", "State", "ZIP Code", "County/Parish",
       "Hospital Type", "Hospital Ownership", "Emergency Services", "Hospital overall rating"]]
g["CMS Star Rating"] = num(g["Hospital overall rating"])
g = g.drop(columns="Hospital overall rating")
g["Ownership Group"] = np.select(
    [g["Hospital Ownership"].str.startswith("Voluntary"),
     g["Hospital Ownership"].str.startswith("Government"),
     g["Hospital Ownership"].str.contains("Proprietary", na=False)],
    ["Non-profit", "Government", "For-profit"], "Other")

# ---------- 3. Patient experience (HCAHPS summary star) ----------
p = pd.read_csv(f"{RAW}/hcahps.csv", dtype=str,
                usecols=["Facility ID", "HCAHPS Measure ID", "Patient Survey Star Rating",
                         "Number of Completed Surveys"])
p = p[p["HCAHPS Measure ID"] == "H_STAR_RATING"]
p = p.assign(**{"Patient Experience Stars": num(p["Patient Survey Star Rating"]),
                "Completed Surveys": num(p["Number of Completed Surveys"])})
p = p[["Facility ID", "Patient Experience Stars", "Completed Surveys"]]

# ---------- Join ----------
long = (h.drop(columns=["Facility Name", "State"])
          .merge(g, on="Facility ID", how="left")
          .merge(p, on="Facility ID", how="left"))
long["Region"] = long["State"].map(REGION).fillna("Territory/Other")
long = long[["Facility ID", "Facility Name", "City/Town", "State", "Region", "ZIP Code", "County/Parish",
             "Hospital Type", "Hospital Ownership", "Ownership Group", "Emergency Services",
             "CMS Star Rating", "Patient Experience Stars", "Completed Surveys",
             "Condition", "Measure Name", "Number of Discharges", "Number of Readmissions",
             "ERR", "ERR Band", "Has ERR", "Worse Than Expected", "Predicted Rate %", "Expected Rate %",
             "Excess Readmissions (est.)", "Footnote", "Start Date", "End Date"]]
long.to_csv(f"{OUT}/readmissions_by_hospital_condition.csv", index=False)

# ---------- Hospital-level summary ----------
valid = long[long["Has ERR"]]
hs = valid.groupby("Facility ID").agg(
    **{"Conditions Measured": ("ERR", "size"),
       "Conditions Worse Than Expected": ("Worse Than Expected", "sum"),
       "Avg ERR": ("ERR", "mean"),
       "Max ERR": ("ERR", "max"),
       "Total Discharges": ("Number of Discharges", "sum"),
       "Excess Readmissions (est.)": ("Excess Readmissions (est.)", "sum")}).reset_index()
hs["Penalty Risk"] = np.where(hs["Conditions Worse Than Expected"] > 0, "At risk (ERR>1 in 1+ condition)", "No excess")
hs = g.merge(hs, on="Facility ID", how="inner").merge(p, on="Facility ID", how="left")
hs["Region"] = hs["State"].map(REGION).fillna("Territory/Other")
hs.to_csv(f"{OUT}/hospital_summary.csv", index=False)

# ---------- State summary ----------
ss = hs.groupby(["State", "Region"]).agg(
    **{"Hospitals": ("Facility ID", "size"),
       "Avg ERR": ("Avg ERR", "mean"),
       "% Hospitals At Risk": ("Penalty Risk", lambda s: (s != "No excess").mean() * 100),
       "Avg CMS Star Rating": ("CMS Star Rating", "mean"),
       "Excess Readmissions (est.)": ("Excess Readmissions (est.)", "sum")}).reset_index().round(3)
ss.to_csv(f"{OUT}/state_summary.csv", index=False)

print("rows long:", len(long), "| hospitals:", len(hs), "| states:", len(ss))
