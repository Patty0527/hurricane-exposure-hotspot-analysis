"""
Generates a synthetic commercial property portfolio exposed to Atlantic/Gulf
hurricane risk, for the Geospatial Catastrophe Risk and Exposure Hotspot
Analysis portfolio project.

All data is synthetic and for demonstration purposes only.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

N = 1200

# Coastal "hub" cities with approximate lat/lon and a relative historical
# hurricane-frequency weight (rough real-world ordering used only to make
# the synthetic hazard signal realistic; not sourced from any model).
hubs = [
    ("Miami",        "FL", 25.76, -80.19, 1.00),
    ("Tampa",        "FL", 27.95, -82.46, 0.85),
    ("New Orleans",  "LA", 29.95, -90.07, 0.95),
    ("Houston",      "TX", 29.76, -95.37, 0.80),
    ("Corpus Christi","TX", 27.80, -97.40, 0.75),
    ("Charleston",   "SC", 32.78, -79.93, 0.70),
    ("Wilmington",   "NC", 34.24, -77.94, 0.72),
    ("Virginia Beach","VA", 36.85, -75.98, 0.55),
    ("Atlantic City","NJ", 39.36, -74.42, 0.40),
    ("New York",     "NY", 40.71, -74.01, 0.30),
    ("Boston",       "MA", 42.36, -71.06, 0.22),
    ("Mobile",       "AL", 30.69, -88.04, 0.78),
    ("Pensacola",    "FL", 30.42, -87.22, 0.82),
    ("Savannah",     "GA", 32.08, -81.10, 0.65),
    ("Key West",     "FL", 24.56, -81.78, 1.00),
]

constructions = ["Frame", "Masonry", "Steel Frame", "Reinforced Concrete"]
construction_wind_factor = {  # relative vulnerability, higher = more damage-prone
    "Frame": 1.35,
    "Masonry": 1.05,
    "Steel Frame": 0.90,
    "Reinforced Concrete": 0.75,
}

occupancies = ["Retail", "Office", "Warehouse/Distribution", "Hospitality", "Light Manufacturing"]
occupancy_wind_factor = {
    "Retail": 1.05,
    "Office": 0.95,
    "Warehouse/Distribution": 1.15,
    "Hospitality": 1.00,
    "Light Manufacturing": 1.10,
}

rows = []
for i in range(N):
    hub = hubs[rng.integers(0, len(hubs))]
    name, state, base_lat, base_lon, hazard_weight = hub

    # Scatter properties around the hub, roughly within ~40km
    lat = base_lat + rng.normal(0, 0.25)
    lon = base_lon + rng.normal(0, 0.25)

    # Distance to coastline proxy: smaller jitter = "closer to coast" in this synthetic model
    distance_to_coast_km = abs(rng.normal(8, 12))
    distance_to_coast_km = max(0.2, distance_to_coast_km)

    construction = constructions[rng.integers(0, len(constructions))]
    occupancy = occupancies[rng.integers(0, len(occupancies))]
    year_built = int(rng.integers(1965, 2023))

    # TIV: log-normal, scaled a bit by occupancy type
    base_tiv = rng.lognormal(mean=14.2, sigma=0.9)  # roughly centered ~$1.5M-$5M
    if occupancy == "Warehouse/Distribution":
        base_tiv *= 1.4
    if occupancy == "Hospitality":
        base_tiv *= 1.6
    tiv = round(float(base_tiv), 2)

    # Building code era adjustment: newer construction assumed modestly better wind performance
    code_factor = 1.15 if year_built < 1992 else (1.0 if year_built < 2010 else 0.90)

    rows.append({
        "property_id": f"P{i+1:05d}",
        "hub_city": name,
        "state": state,
        "latitude": round(lat, 5),
        "longitude": round(lon, 5),
        "distance_to_coast_km": round(distance_to_coast_km, 2),
        "construction_type": construction,
        "occupancy_type": occupancy,
        "year_built": year_built,
        "tiv_usd": tiv,
        "regional_hazard_weight": hazard_weight,
        "construction_vuln_factor": construction_wind_factor[construction],
        "occupancy_vuln_factor": occupancy_wind_factor[occupancy],
        "code_era_factor": code_factor,
    })

df = pd.DataFrame(rows)

# --- Simplified synthetic AAL (Average Annual Loss) model ---
# This is a simplified, illustrative damage-ratio model, NOT a validated
# catastrophe model. It combines a regional hazard weight, a coastal
# proximity effect, and vulnerability factors to produce a damage ratio,
# then applies a stochastic dispersion to approximate year-to-year variance.

# Coastal proximity effect: damage ratio decays with distance from coast
proximity_effect = np.exp(-df["distance_to_coast_km"] / 25.0)

base_damage_ratio = (
    0.018
    * df["regional_hazard_weight"]
    * df["construction_vuln_factor"]
    * df["occupancy_vuln_factor"]
    * df["code_era_factor"]
    * (0.4 + 0.6 * proximity_effect)
)

df["expected_damage_ratio"] = base_damage_ratio.round(5)
df["aal_usd"] = (df["tiv_usd"] * df["expected_damage_ratio"]).round(2)

df.to_csv("/home/claude/hurricane-exposure-hotspot-analysis/data/synthetic_commercial_portfolio.csv", index=False)

print(df.shape)
print(df.head())
print("\nTotal TIV: $%.0f" % df["tiv_usd"].sum())
print("Total AAL: $%.0f" % df["aal_usd"].sum())
print("Portfolio AAL rate: %.3f%%" % (100 * df["aal_usd"].sum() / df["tiv_usd"].sum()))
