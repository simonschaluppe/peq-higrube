# Austrian building archetype catalogue · V7

The catalogue contains annual values for 43,200 building configurations simulated hourly with PEXL 1.13.1_dev, input version 9. Unzip the package, then run `python read_catalogue.py` with Python 3.9 or later. No additional libraries or model runs are required. Alternatively, open the CSV files as UTF-8 with commas as separators and decimal points. Import the code columns as text to preserve year ranges.

## What to join

Each row of `configurations.csv` is one model configuration. Each column after the key in `weights_m2.csv` is an alternative distribution of stock net floor area (NFA) in m². Match on `scenario_name`. This is the complete pipe-delimited key in the original simulation export and the field `Archetype` in the stock files, with spaces removed. Zero means no area assigned. Reference refers to 2024. Main, Efficiency, District heating and Electrification are alternative 2040 outcomes. Use one weight column at a time.

| Key component | Values |
|---|---|
| geometry | EFH = detached, RH = terraced, MFH = multi-family, GWB = apartment block, NiWo = non-residential. The digit gives the storey count. NiWo_1G uses a retail proxy, NiWo_2G office, NiWo_3G school. |
| envelope | vor1919 and five later age bands through 1990–99, plus Neu_10cm, Neu_20cm and Neu_30cm. Each package includes associated services. |
| heat_supply | WP_Sole ground-source, WP_Sole_fc ground-source with free cooling, WP_Wasser groundwater, WP_Luft air-source, FW_Wien Vienna district heat, FW_erneu renewable district heat, Bio biomass, Erdgas gas, Oel oil, Elektro direct electric. |
| roof_pv | PV0, PV30, PV70 and PV90 specify module area as 0, 30, 70 or 90% of the modelled roof area. The historical field name is retained. |
| control | noFlex conventional, Flex flexible. |
| weather | Wien or Innsbruck. The PV yield profile is common to both. |
| thermal_mass | Leicht, mittel, schwer indicate effective capacities of 60, 124 and 204 Wh/(m² K). |

**Sizing and uptake.** PV70 on a 100 m² reference roof means 70 m² of modules at 5 m²/kWp, or 14 kWp. The common Vienna east–west profile (15° tilt) gives 1,015.49 kWh per kWp per year. The ratio expresses system size relative to building geometry. Actual available roof area and façade yields require site-specific evidence. Uptake counts the full NFA of buildings with PV, regardless of PV size.

## Annual quantities

All energy intensities below are in kWh per m² of NFA per year, on the indicated energy basis.

| Field | Interpretation |
|---|---|
| model_nfa_m2 | NFA of the simulated building in m² (NFA_total). Use the separate stock weights for aggregation. |
| space_heat | Useful energy for space heating (UED_heating). |
| electricity, roof_generation | Gross electricity demand excluding mobility (EUI_el_total minus EUIev_el), and annual on-site PV generation under the reference profile (PV_total). |
| electricity_balance | On-site PV generation less electricity demand, including on-site use on both sides. |
| primary_raw | Original PEI_saldo_project, in primary energy units. |
| district_dhw | Final energy from district heat for domestic hot water. |
| primary_balance | For FW_erneu, primary_raw minus (1.72 − 0.33) × district_dhw. The other rows retain primary_raw. This field already includes the paper correction. |
| electricity_positive, primary_positive | One if the respective balance is strictly positive, otherwise zero. Exact equality is treated as balance. |

## From one building type to a stock

Select `MFH_4G|Neu_20cm|WP_Luft|PV90|noFlex|Wien|mittel`. The electricity balance is +8.26115 kWh/(m²·year). The Main pathway assigns 196,094.82 m² to this configuration. Its contribution is +1.620 GWh/year. Sum all signed contributions and divide kWh by 1,000,000,000 to obtain TWh. To calculate a surplus share, sum the area where the relevant flag is one and divide by all assigned area in the same population. Use the same filter in both sums when comparing a single type.

Classify individual configurations before aggregating. Classifying whole geometries by their area-weighted mean balance instead assigns every square metre of a geometry to the same category, even if some configurations have deficits. This changes the estimated surplus share while preserving the total balance.

`areas_by_type.csv` reports assigned area, number of occupied keys and within-type surplus percentages for both indicators. Blank percentages indicate zero assigned area. `stock_totals.csv` provides the five published stock checks. Main gives +5.776 TWh of electricity and −40.655 TWh of primary energy per year. The corresponding surplus shares are 43.22% and 29.71% of total NFA.

## Scope and provenance

The [archived model](https://github.com/simonschaluppe/peq-higrube/tree/9668473707682c058aabd07e2970ef62bea3b58e/Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert) provides data/simulation/scenarios_v7.parquet and results/szenarien/<scenario>/Verteilung.csv. The scenario column of stock_totals.csv identifies each source folder. The paper's notebook 03 §7 prepares this extract. The separate V4.2 sensitivity weights are outside this five-stock package. The annual data allow new weights on existing configurations. Different hourly profiles or physical systems require new simulations. The annual balance alone cannot establish hourly self-sufficiency, grid feasibility or district compliance. Source and third-party licence conditions continue to apply.
