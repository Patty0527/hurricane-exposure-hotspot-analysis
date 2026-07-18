I built an end-to-end catastrophe risk analytics project to keep my CAT modeling skills sharp: a Geospatial Catastrophe Risk and Exposure Hotspot Analysis for a synthetic commercial property portfolio exposed to hurricane peril.

The pipeline covers the full workflow used in CAT modeling and reinsurance analytics roles:

→ Synthetic exposure data generation (1,200 properties across 15 Gulf/Atlantic coastal hubs)
→ AAL (Average Annual Loss) estimation from hazard, vulnerability, and construction/occupancy inputs
→ Grid-based exposure hotspot identification (0.25° lat/lon aggregation)
→ Monte Carlo simulation to build an exceedance probability (EP) curve and PML at standard return periods
→ A Power BI-ready Excel workbook with live DAX-style formulas and a full DAX measures guide for dashboarding

Some findings that tracked with real-world patterns even on synthetic data: exposure and loss concentrated heavily around Florida, Texas, and Louisiana, and the 100-year PML came out to roughly 3.9x the portfolio's average annual loss — a good illustration of why tail risk (reinsurance attachment points, cat bonds) matters even for a book with a modest average loss rate.

Full code, notebook, and workbook are on GitHub: [link]

Built using Python (pandas, numpy, matplotlib), Jupyter, and Excel/Power BI (DAX).

#CatastropheModeling #Reinsurance #RiskAnalytics #DataAnalytics #Python #PowerBI
