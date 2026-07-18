"""
Core analysis for the Geospatial Catastrophe Risk and Exposure Hotspot
Analysis project: grid-based exposure hotspots, state-level AAL summary,
and a simplified simulated exceedance probability (EP) curve / PML.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)

df = pd.read_csv("/home/claude/hurricane-exposure-hotspot-analysis/data/synthetic_commercial_portfolio.csv")

# --- 1. Grid-based hotspot analysis ---
# Bin properties into 0.25-degree lat/lon grid cells and aggregate TIV/AAL.
grid_size = 0.25
df["grid_lat"] = (df["latitude"] // grid_size) * grid_size
df["grid_lon"] = (df["longitude"] // grid_size) * grid_size

hotspots = (
    df.groupby(["grid_lat", "grid_lon"])
    .agg(
        property_count=("property_id", "count"),
        total_tiv=("tiv_usd", "sum"),
        total_aal=("aal_usd", "sum"),
        dominant_hub=("hub_city", lambda x: x.mode().iloc[0]),
        state=("state", lambda x: x.mode().iloc[0]),
    )
    .reset_index()
    .sort_values("total_aal", ascending=False)
)
hotspots["aal_rate_pct"] = (100 * hotspots["total_aal"] / hotspots["total_tiv"]).round(3)
hotspots.to_csv("/home/claude/hurricane-exposure-hotspot-analysis/data/grid_hotspots.csv", index=False)

top10 = hotspots.head(10)
print("=== Top 10 Exposure Hotspot Grid Cells (by AAL) ===")
print(top10[["dominant_hub", "state", "property_count", "total_tiv", "total_aal", "aal_rate_pct"]].to_string(index=False))

# --- 2. State-level summary ---
state_summary = (
    df.groupby("state")
    .agg(
        property_count=("property_id", "count"),
        total_tiv=("tiv_usd", "sum"),
        total_aal=("aal_usd", "sum"),
    )
    .reset_index()
    .sort_values("total_aal", ascending=False)
)
state_summary["aal_rate_pct"] = (100 * state_summary["total_aal"] / state_summary["total_tiv"]).round(3)
state_summary.to_csv("/home/claude/hurricane-exposure-hotspot-analysis/data/state_summary.csv", index=False)
print("\n=== State-Level Summary ===")
print(state_summary.to_string(index=False))

# --- 3. Simplified simulated EP curve / PML ---
# Monte Carlo: for each of 50,000 simulated years, sample a portfolio-wide
# "event severity" multiplier (lognormal, representing a landfall event's
# intensity) applied on top of each property's expected damage ratio, summed
# across the portfolio, to build a distribution of annual losses.
n_sim = 50000
event_severity = rng.lognormal(mean=0, sigma=0.65, size=n_sim)  # multiplier around 1.0
# Bernoulli "event occurs this year" gate per property cluster (simplified: portfolio-wide)
event_occurs = rng.random(n_sim) < 0.55  # ~0.55 probability of at least a landfall-influencing season

base_aal = df["aal_usd"].sum()
simulated_losses = np.where(event_occurs, base_aal * event_severity, base_aal * 0.05 * rng.random(n_sim))

losses_sorted = np.sort(simulated_losses)[::-1]
n = len(losses_sorted)
exceedance_prob = np.arange(1, n + 1) / n
return_period = 1 / exceedance_prob

def pml_at_return_period(rp_years):
    idx = (np.abs(return_period - rp_years)).argmin()
    return losses_sorted[idx]

pml_table = pd.DataFrame({
    "return_period_years": [10, 25, 50, 100, 250, 500],
    "pml_usd": [pml_at_return_period(rp) for rp in [10, 25, 50, 100, 250, 500]],
})
pml_table.to_csv("/home/claude/hurricane-exposure-hotspot-analysis/data/pml_table.csv", index=False)
print("\n=== Simulated PML by Return Period ===")
print(pml_table.to_string(index=False))

# --- Charts ---
plt.rcParams["font.family"] = "DejaVu Sans"

# Chart 1: Exposure map (scatter, colored by AAL rate)
fig, ax = plt.subplots(figsize=(9, 7))
sc = ax.scatter(df["longitude"], df["latitude"], c=df["expected_damage_ratio"] * 100,
                 cmap="YlOrRd", s=18, alpha=0.8, edgecolors="none")
cbar = plt.colorbar(sc, ax=ax)
cbar.set_label("Expected Damage Ratio (%)")
ax.set_title("Commercial Property Portfolio — Hurricane Exposure Hotspots")
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
plt.tight_layout()
plt.savefig("/home/claude/hurricane-exposure-hotspot-analysis/images/exposure_hotspot_map.png", dpi=150)
plt.close()

# Chart 2: State-level AAL bar chart
fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(state_summary["state"], state_summary["total_aal"] / 1e6, color="#c0392b")
ax.set_title("Average Annual Loss (AAL) by State")
ax.set_ylabel("AAL ($M)")
ax.set_xlabel("State")
plt.tight_layout()
plt.savefig("/home/claude/hurricane-exposure-hotspot-analysis/images/aal_by_state.png", dpi=150)
plt.close()

# Chart 3: EP curve
fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(return_period[:5000], losses_sorted[:5000] / 1e6, color="#2c3e50")
ax.set_xscale("log")
ax.set_title("Simulated Exceedance Probability (EP) Curve")
ax.set_xlabel("Return Period (years, log scale)")
ax.set_ylabel("Loss ($M)")
ax.grid(True, which="both", alpha=0.3)
plt.tight_layout()
plt.savefig("/home/claude/hurricane-exposure-hotspot-analysis/images/ep_curve.png", dpi=150)
plt.close()

print("\nCharts saved to images/")
