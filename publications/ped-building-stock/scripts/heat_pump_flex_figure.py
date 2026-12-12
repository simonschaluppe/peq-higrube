"""Plot annual end-use electricity changes from the V4 participation table."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

paper = Path(__file__).resolve().parents[1]
cases = pd.read_csv(paper / "results/tables/heavy_newbuild_hp_flex_v4.csv").set_index("participation_pct")
assert cases.index.is_unique and set(cases.index) == {0, 10, 20, 50}
cases = cases.sort_index()
change = cases.subtract(cases.loc[0])
metrics = ["EUIh_el_GWh_a", "EUIc_el_GWh_a"]
np.testing.assert_allclose(change[metrics].sum(axis=1), change.EUI_el_total_GWh_a, atol=1e-8)

plt.rcParams["svg.fonttype"] = "none"
fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
y = np.arange(len(cases))
for metric, offset, colour, label in zip(metrics, [-.19, .19], ["#AD610C", "#275779"], ["Heating", "Cooling"]):
    values = change[metric]
    bars = ax.barh(y + offset, values, height=.30, color=colour, label=label)
    ax.bar_label(bars, labels=[f"+{v:.1f}" if v else "0.0" for v in values], padding=5, fontsize=10)
ax.set_yticks(y, ["0% (reference)", "10%", "20%", "50%"])
ax.invert_yaxis()
ax.set(xlim=(0, 24), xlabel="Change in annual electricity demand (GWh/year)",
       ylabel="Eligible floor area participating")
ax.set_xticks([0,5,10,15,20])
ax.grid(axis="x", color="#dde3e5")
ax.set_axisbelow(True)
ax.spines[["top","right","left"]].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.legend(frameon=False, loc="upper right", ncol=2)
for ext in ("svg","png"):
    fig.savefig(paper / f"results/figures/heat_pump_flex_electricity_change.{ext}", dpi=220)
plt.close(fig)
