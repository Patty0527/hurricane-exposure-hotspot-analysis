# Geospatial Catastrophe Risk and Exposure Hotspot Analysis
## Table of Contents
- [Why this project](#why-this-project)
- [What's in this repository](#whats-in-this-repository)
- [The synthetic portfolio](#the-synthetic-portfolio)
- [Methodology](#methodology)
- [Key results](#key-results)
- [Power BI-ready workbook](#power-bi-ready-workbook)
- [Tools used](#tools-used)
- [Limitations](#limitations)
### Hurricane Peril | Synthetic Commercial Property Portfolio

An end-to-end catastrophe risk analytics project demonstrating the core workflow used in
CAT modeling and reinsurance analytics roles — from raw exposure data to AAL (Average Annual
Loss), exceedance probability (EP) curves, PML (Probable Maximum Loss), and geospatial
exposure hotspot identification.

> **Data disclosure:** all property records in this project are synthetically generated for
> demonstration purposes. No real client, policy, proprietary model, or licensed hazard/
> vulnerability data is used anywhere in this repository.

---

## Why this project

Catastrophe modeling roles require fluency across three things at once: exposure data
management, the mechanics of hazard/vulnerability-driven loss estimation, and translating
model output into business-facing reporting (Power BI dashboards, underwriting summaries,
reinsurance submissions). This project builds a small but complete version of that pipeline
end to end, using transparent, auditable logic in place of a licensed commercial model
(RMS RiskLink, etc.), so every number in the output can be traced back to its formula.

## What's in this repository

```
hurricane-exposure-hotspot-analysis/
├── data/
│   ├── generate_data.py                  # synthetic portfolio generator
│   ├── analysis.py                       # hotspot grid, PML/EP curve, charts
│   ├── synthetic_commercial_portfolio.csv
│   ├── grid_hotspots.csv
│   ├── state_summary.csv
│   └── pml_table.csv
├── notebooks/
│   └── hurricane_exposure_hotspot_analysis.ipynb
├── images/
│   ├── exposure_hotspot_map.png
│   ├── aal_by_state.png
│   └── ep_curve.png
├── Hurricane_Exposure_PowerBI_Workbook.xlsx  # Power BI-ready workbook + DAX guide
└── README.md
```

## The synthetic portfolio

1,200 commercial properties scattered around 15 hurricane-exposed coastal hubs from Texas to
Massachusetts, each carrying:

- **TIV** (Total Insured Value)
- **Construction type** and **occupancy type** — used as vulnerability proxies
- **Distance to coastline** — proxy for wind hazard intensity
- **Year built** — proxy for building-code era
- A **regional hazard weight** reflecting relative historical hurricane frequency by region

## Methodology

**AAL (Average Annual Loss):** each property's expected damage ratio is modeled as
`base_rate × regional_hazard_weight × construction_vulnerability × occupancy_vulnerability × code_era_factor × coastal_proximity_effect`,
then multiplied by TIV. This is a deliberately transparent, simplified vulnerability model —
not a validated industry CAT model — built to demonstrate the *mechanics* of how AAL is
derived from exposure and vulnerability inputs.

**Exposure hotspots:** properties are aggregated into a 0.25° latitude/longitude grid to
identify concentrations of TIV and AAL, a simplified analogue to grid/zone-based accumulation
tools used in exposure management.

**EP curve / PML:** a 50,000-year Monte Carlo simulation builds a portfolio-level annual loss
distribution, from which the exceedance probability curve and PML at standard return periods
(10/25/50/100/250/500-year) are derived.

## Key results

| Metric | Value |
|---|---|
| Total TIV | ~$3.13B |
| Total AAL | ~$34.1M |
| Portfolio AAL rate | ~1.09% |
| 100-year PML | ~$131.6M |
| 100-yr PML / AAL multiple | ~3.9x |

**Exposure concentrates heavily in Florida, Texas, and Louisiana** — the highest-AAL grid
cells cluster around Miami, Pensacola, Tampa, Charleston, and New Orleans, consistent with
known Gulf/South Atlantic hurricane exposure patterns.

![Exposure hotspot map](images/exposure_hotspot_map.png)

![AAL by state](images/aal_by_state.png)

![EP curve](images/ep_curve.png)

## Power BI-ready workbook

`Hurricane_Exposure_PowerBI_Workbook.xlsx` contains:
- **Properties** — the full fact table, ready to import as a Power BI data model source
- **State Summary** and **Top Hotspots** — live formulas (SUMIFS/COUNTIFS) against the
  Properties sheet, so totals recalculate if the underlying data changes
- **PML Summary** — simulation output, clearly flagged as such (not formula-derived)
- **DAX Guide** — ready-to-paste DAX measures (Total AAL, AAL Rate %, top-decile exposure
  share, etc.) plus suggested visuals for a Power BI dashboard build

## Tools used

Python (pandas, numpy, matplotlib), Jupyter, Excel/Power BI (DAX), Git/GitHub.

## Limitations

This is a simplified, illustrative model built for portfolio demonstration:
- Vulnerability factors and hazard weights are synthetic approximations, not calibrated to
  any licensed vulnerability curve or hazard model.
- The EP curve uses a simplified Monte Carlo approach rather than a full stochastic event set
  and financial module, as used in commercial platforms like RMS RiskLink.
- Intended to demonstrate methodology and workflow, not to represent an underwriting-grade
  model.

## About

Built by Prathyusha Uppuluri — risk analytics and catastrophe modeling professional with
experience across insurance, reinsurance, and credit risk (Chubb, Allianz Technology,
Berkadia, Gallagher, Acuity Knowledge Partners).
