# Hospital Readmissions & Quality Performance (CMS FY2026)

**Which hospitals and conditions drive Medicare readmission penalties, and do higher-rated hospitals readmit fewer patients?**

Medicare reduces payments to hospitals with too many 30-day readmissions. I used public CMS data on 2,804 U.S. hospitals to show where the problem is concentrated.

**[View the interactive Tableau dashboard](https://public.tableau.com/app/profile/asma.jahan/viz/HospitalReadmissionsQualityPerformanceCMSFY2026/ReadmissionsDashboard)**

## Key findings

- **Heart failure and pneumonia account for about 77% of excess readmissions** (about 9,400 of 12,200).
- **83% of hospitals** have more readmissions than expected in at least one of six conditions.
- **Higher-rated hospitals do better.** The average excess readmission ratio falls from 1.045 at 1-star hospitals to 0.964 at 5-star hospitals.
- **Patient experience follows the same pattern.** 44% of hospitals with 5-star patient survey ratings are at risk, compared with 97% of those with 1 star.

![Excess readmissions by condition](images/excess_readmissions_by_condition.png)

![Average excess readmission ratio by star rating](images/err_by_star_rating.png)

*The excess readmission ratio (ERR) is a hospital's predicted readmission rate divided by its expected rate, adjusted for patient mix. Above 1.0 means more readmissions than expected.*

## What I would recommend to a hospital

1. Start with heart failure and pneumonia, where most excess readmissions occur.
2. At hospitals with an ERR above 1.05, review discharge planning and early follow-up visits for those patients.
3. Track patient experience scores alongside readmissions, since the two move together.

## Tools and skills

**Python (pandas)** for cleaning and joining data · **SQL** for analysis · **Tableau** for the dashboard · data quality checks · CMS quality measures (HRRP, HCAHPS, star ratings)

## Data

All data is public and contains no patient information.

| CMS dataset | ID | Rows | Save as |
|---|---|---|---|
| FY 2026 Hospital Readmissions Reduction Program | `9n3s-kdb3` | 18,330 | `hrrp.csv` |
| Hospital General Information | `xubh-q36u` | 5,435 | `general.csv` |
| Patient Survey (HCAHPS) - Hospital | `dgck-syfz` | 512,209 | `hcahps.csv` |

Readmissions cover discharges from July 2021 to June 2024.

## Limitations

- 36% of hospital-condition rows have no reportable ratio, mostly because of low case counts. I kept them as missing and did not estimate them.
- Excess readmissions are my estimate: (predicted rate - expected rate) × discharges, where CMS reports a discharge count.
- The 12,200 total adds up every condition with more readmissions than expected. Query 2 shows 9,477 because it first offsets good and poor results within each hospital.
- These are associations, not proof of cause. CMS star ratings also include readmission measures, so some of that link is built in.

## What's in this repository

| Folder | Contents |
|---|---|
| `python/` | `clean_and_build.py` cleans and joins the raw files. `run_analysis.py` runs the SQL queries. |
| `sql/` | Eight analysis queries and their results |
| `tableau_data/` | Three clean tables used in the dashboard |
| `images/` | Charts shown above |

## How to run it

```
pip install -r requirements.txt
python python/run_analysis.py
```

This runs the SQL on the clean tables already in the repository. To rebuild those tables, search each dataset ID at [data.cms.gov/provider-data](https://data.cms.gov/provider-data/), download the CSV files into a `raw` folder using the names above, then run:

```
python python/clean_and_build.py raw tableau_data
```

CMS updates these files, so newer downloads may give slightly different numbers.

---

**Asma Jahan**, Health Data & Business Analyst · [LinkedIn](https://www.linkedin.com/in/asma-jahan-unc/) · [Tableau](https://public.tableau.com/app/profile/asma.jahan/vizzes) · asma.jm646@gmail.com
