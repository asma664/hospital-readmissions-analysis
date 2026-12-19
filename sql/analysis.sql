-- Hospital Readmissions & Quality Performance (CMS FY2026 HRRP)
-- Author: Asma Jahan
-- Tables: rc = readmissions_by_hospital_condition.csv, hs = hospital_summary.csv, ss = state_summary.csv
-- ERR (Excess Readmission Ratio) = predicted / expected readmission rate. ERR > 1 => more readmissions
-- than expected for that hospital's patient mix; CMS reduces Medicare payments for ERR > 1.

-- Q1. Data quality: how many hospital-condition rows have a usable ERR?
SELECT COUNT(*) AS total_rows,
       SUM(CASE WHEN ERR IS NOT NULL THEN 1 ELSE 0 END) AS rows_with_err,
       ROUND(100.0 * SUM(CASE WHEN ERR IS NULL THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_missing
FROM rc;

-- Q2. Headline KPIs
SELECT COUNT(*) AS hospitals,
       ROUND(100.0 * SUM(CASE WHEN "Conditions Worse Than Expected" > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_at_risk,
       ROUND(AVG("Avg ERR"), 4) AS national_avg_err,
       ROUND(SUM(CASE WHEN "Excess Readmissions (est.)" > 0 THEN "Excess Readmissions (est.)" ELSE 0 END)) AS excess_readmissions_at_worse_hospitals
FROM hs;

-- Q3. Which conditions drive excess readmissions?
SELECT Condition,
       COUNT(ERR) AS hospitals_measured,
       ROUND(AVG(ERR), 4) AS avg_err,
       ROUND(100.0 * AVG(CASE WHEN ERR > 1 THEN 1.0 ELSE 0 END), 1) AS pct_worse_than_expected,
       ROUND(AVG("Predicted Rate %"), 2) AS avg_predicted_rate_pct,
       ROUND(SUM(CASE WHEN "Excess Readmissions (est.)" > 0 THEN "Excess Readmissions (est.)" ELSE 0 END)) AS excess_readmissions
FROM rc WHERE ERR IS NOT NULL
GROUP BY Condition ORDER BY excess_readmissions DESC;

-- Q4. Does overall CMS star rating line up with readmission performance?
SELECT "CMS Star Rating" AS stars, COUNT(*) AS hospitals,
       ROUND(AVG("Avg ERR"), 4) AS avg_err,
       ROUND(100.0 * AVG(CASE WHEN "Conditions Worse Than Expected" > 0 THEN 1.0 ELSE 0 END), 1) AS pct_at_risk
FROM hs WHERE "CMS Star Rating" IS NOT NULL
GROUP BY stars ORDER BY stars;

-- Q5. Patient experience (HCAHPS summary stars) vs readmissions
SELECT "Patient Experience Stars" AS pt_exp_stars, COUNT(*) AS hospitals,
       ROUND(AVG("Avg ERR"), 4) AS avg_err,
       ROUND(100.0 * AVG(CASE WHEN "Conditions Worse Than Expected" > 0 THEN 1.0 ELSE 0 END), 1) AS pct_at_risk
FROM hs WHERE "Patient Experience Stars" IS NOT NULL
GROUP BY pt_exp_stars ORDER BY pt_exp_stars;

-- Q6. Ownership type
SELECT "Ownership Group", COUNT(*) AS hospitals, ROUND(AVG("Avg ERR"), 4) AS avg_err,
       ROUND(AVG("CMS Star Rating"), 2) AS avg_stars
FROM hs GROUP BY "Ownership Group" ORDER BY avg_err DESC;

-- Q7. States with the highest share of at-risk hospitals (min 20 hospitals)
SELECT State, Region, Hospitals, ROUND("% Hospitals At Risk", 1) AS pct_at_risk, ROUND("Avg ERR", 4) AS avg_err
FROM ss WHERE Hospitals >= 20 ORDER BY pct_at_risk DESC LIMIT 10;

-- Q8. North Carolina snapshot (home market)
SELECT "Facility Name", "City/Town", "CMS Star Rating", ROUND("Avg ERR", 4) AS avg_err,
       "Conditions Worse Than Expected" AS conditions_worse, ROUND("Excess Readmissions (est.)", 1) AS excess_readmissions
FROM hs WHERE State = 'NC' ORDER BY excess_readmissions DESC LIMIT 10;
