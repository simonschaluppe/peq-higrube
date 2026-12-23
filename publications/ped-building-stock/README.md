# PED building stock paper

**Status:** Quarto manuscript on main. V5 configuration library and reference pair, V4 comparisons with partial V5 updates, V6 fixed-weight sensitivities. V7 pending. [Editorial plan](#editorial-plan).

**Working title:** Annual Energy Surpluses in Austria’s Building Stock and Their Implications for Positive Energy Districts

**Target:** Frontiers research topic [Enabling Positive Energy District and Climate-Neutral Cities: Data, Governance and Flexibility](https://www.frontiersin.org/research-topics/80823/enabling-positive-energy-district-and-climate-neutral-cities-data-governance-and-flexibility). The topic lists Original Research among its article types. Apply the current [author guidelines](https://www.frontiersin.org/guidelines/author-guidelines) and [AI disclosure policy](https://www.frontiersin.org/guidelines/policies-and-publication-ethics) at submission.

**Working manuscript:** `manuscript.qmd` and the files in `sections/`. See [AGENTS.md](AGENTS.md). The original DOCX is archival only.

## 1. Scientific concept

1. Which combinations of building geometry, envelope standard, heat supply and PV deployment achieve a positive annual electricity balance, and which achieve a positive annual primary energy balance?
2. What share of net floor area meets each criterion? When annual rooftop generation equals building electricity demand, how does the share with an electricity surplus depend on user demand and the allocation of PV by building height?
3. How do construction, renovation, heat supply and rooftop PV uptake affect annual sector balances, and how do building demand and rooftop generation compare with Austrian projections for 2040?

Transition 2040 is the central benchmark. The model excludes mobility and life-cycle impacts. A positive unrounded annual balance is required for each criterion. Use the [attainment table](results/tables/annual_balance_attainment.csv) to distinguish configuration counts from represented NFA. The operating comparison is supplementary. The study does not delineate districts, simulate exchange between neighbours or quantify shifted load.

| Question | Results and interpretation | Limit for the conclusion |
|---|---|---|
| 1 | §§3.1–3.2 and 4.1–4.2, joint attainment by geometry and coverage | Equal configuration weights describe the library. |
| 2 | §§3.3, 3.6 and 4.3–4.5, weighted shares and annual equality | A conditional share of NFA along each allocation path. No universal PED quota. |
| 3 | §§3.3–3.4, 3.6 and 4.4–4.7, matched contrasts and national scenarios | Report the demand gap and residual PV by projection. No metered validation. |

## 2. Lightweight publication structure

The [book home page](../../index.qmd#publikationen) links to the working manuscript under **Publikationen**. Both the internal and publication profiles render the same QMD source as a book chapter. This folder also supports a standalone manuscript preview. The paper shares the repository's bibliography and the existing model exports.

```text
references.bib                         # shared with the book
Berechnungen/gebaeudesektormodell/      # notebooks, model package, data and results
publications/ped-building-stock/
  AGENTS.md
  README.md
  Paper_A_PED_Building_Stock_Manuscript.docx  # original manuscript for reference
  _quarto.yml
  manuscript.qmd                      # metadata, abstract, chapter includes, declarations
  sections/
    _introduction.qmd
    _methods.qmd
    _results.qmd
    _matrix_results.qmd
    _discussion.qmd
    _conclusions.qmd
    _supplement.qmd
  notebooks/
  scripts/
  inputs/
  results/
  _preview/                            # local HTML preview, ignored by Git
```

Keep research outputs in place. Render from saved figures and tables. Track unresolved analytical dependencies in the editorial plan.

## 3. Everyday workflow and handoff

### Responsibility for model runs and paper outputs

| Task | Authoritative location |
|---|---|
| Define the stock, change its weights, allocate technologies or operating modes, reconstruct flows, run and validate a scenario | [Gebaeudesektor_konsolidiert](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/) with its configuration, model modules, notebooks and run outputs |
| Compare saved states, calculate paired differences, interpolate annual balance points, compare national projections, prepare publication tables and graphics | This paper directory. Use [notebook 02](notebooks/02_national_comparison.ipynb) for comparisons and [notebook 03](notebooks/03_paper_figures.ipynb) for figures. Keep reusable functions in [scripts](scripts/). |
| Report methods, results and interpretation | Quarto sections, including the supplement, and the handoff register below |

A new assignment of floor area to configurations constitutes a stock variant, even when only one paper uses it. A calculation on fixed stocks, such as a demand adjustment or interpolation between saved allocations, can stay in the paper. Document the fixed quantities. If an analysis changes the allocation itself, the model owns that step. Keep diagnostic plots with the model and the final visual design here.

### Handoff and version checks

1. Agree on the question and inputs. Coordinate changes to the shared model with its author. The author can continue working entirely in Jupyter.
2. Save each run under a version-specific ID. Record the base stock, library, allocation assumptions, state ID, units and model revision. Preserve older outputs when rerunning with a new library.
3. Before combining results, check the run log, the state ID in the indicator export, the floor-area allocation and the matching flow reconstruction. Record any deliberate cross-version comparison, including the V6 calculation on fixed V4 weights.
4. Read the verified outputs from the paper notebooks. Write paper tables to `results/tables/` and final plots to `results/figures/`. Use descriptive filenames, English labels and explicit units. Update the register and check the rendered manuscript against the source values.

**Existing overlap.** The V4 matrix runner and crossed cases currently call the shared model from this directory. The cohort, flexibility and geometry tests also contain allocation logic here. For the next model revision, move the scenario definitions and allocation steps to the model in consultation with its author. Keep the archived V4 reproduction path available until matched results have been checked. Existing model notebook exports to the paper remain supported. Run notebook 03 after those exports to restore the paper styling. No model run is part of the Quarto build.

**Version conflict to check before a rerun.** The archived results for `Paper_2040_Effizienz`, `Paper_2040_Fernwaerme` and `Paper_2040_Elektrifizierung` use V4. The scenario register at revision `3e44f0f` assigns these same names to the V5 base stock. Use the archived state IDs in [the pathway table](results/tables/stock_sensitivities_2040.csv) and [the matrix status table](results/tables/matrix_status.csv) for reproduction. A matching scenario name alone is insufficient.

### Example of manuscript integration

```markdown
The annual electricity and primary energy balances are compared in
@fig-energy-balances-by-archetype.

![Annual energy balances by building archetype.](results/figures/energy_balances_by_archetype.png){#fig-energy-balances-by-archetype}
```

Replace the matching TODO block when the result is available and retain its existing identifier. Paths resolve from `manuscript.qmd`. Use a native Markdown table for short reviewed summaries, and retain the CSV as the numerical source.

## 4. Result handoff register

### Active data and notebook entry points

The active stock pair is **`Bestand_2024_v5red`** and **`Transition_2040_v5_HighDH`**. V5 is the simulation version; both states retain the V4.2 stock weights and target distributions. The paper scripts take the pair from `scripts/stock_inputs.py` and the Parquet path from the model's `config/projekt.json`. The configured [V5 Parquet](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/data/simulation/scenarios_v5.parquet) has 43,200 rows with distinct `scenario_name` values and reports `tool_version=1.13.1_dev` and `input_version_number=9`. The two stock snapshots and their inputs are kept under the [scenario results](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/results/szenarien/). The [provenance JSON](../../Berechnungen/gebaeudesektormodell/outputs/konsolidierung/herkunft.json) and [file manifest](../../Berechnungen/gebaeudesektormodell/outputs/konsolidierung/quellen.csv) record the current hashes and state IDs. The historical simulation log has a weaker path and size record. See [METHODENSTAND.md](../../Berechnungen/gebaeudesektormodell/METHODENSTAND.md).

| Notebook | Manuscript use |
|---|---|
| [Gebaeudesektormodell_Analyse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektormodell_Analyse.ipynb) (**Analysis** below) | Primary source for the active pair. §§1–6 link scenario weights, simulation indicators and control totals. §§7–9 cover national comparisons and energy carriers, §10 stock flows, §11 criterion-specific contributions, §12 provenance and §13 the supplementary stock-mapping figure. |
| [Internes_Kalibrierungsdashboard.ipynb](../../Berechnungen/gebaeudesektormodell/Internes_Kalibrierungsdashboard.ipynb) | Internal visual check for §§3.3–3.4. “Nationaler Vergleich und Beiträge” reads the saved results. “Separate GFZ-Zielbewertung” is a contextual sensitivity to keep outside the core PED criterion. |
| [00_Start.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/00_Start.ipynb) and [01_Szenario.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/01_Szenario.ipynb) | §§2.1–2.6. “Projektprüfung”, “Eingaben”, “Zustand bilden und Bilanzkontrollen”, “Eigenschaften und Energie” and “Gespeichertes Ergebnis laden” document the configuration, stock formation and validation workflow. |
| [02_Szenarienvergleich.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/02_Szenarienvergleich.ipynb) | §§2.6, 3.3–3.4. “Vergleichbarkeit je Kennwert”, “Referenzvergleich” and “Paarvergleich” document multi-state comparison. Its saved `V4_Vergleich` selector includes historical variants. Use the Analysis exports for the active pair and verify boundaries before selecting any sensitivity case. |
| [03_Flaechenstroeme.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/03_Flaechenstroeme.ipynb) | §§2.6, 3.3 and 4.3. “Flüsse laden oder rekonstruieren”, “Flüsse, Matrizen und Sankey” and “Maßnahmenraten und Maßnahmenkombinationen” document a feasible transition between fixed states. Rates use initial NFA over 16 years. |
| [04_Szenariolauf.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/04_Szenariolauf.ipynb) | §2.6. The saved batch reads the scenario table in `config/szenarien.xlsx` and records the active Transition state and checks. The saved settings for 03 and 04 can start calculations. The paper uses their saved results. |
| [allokation.ipynb](../../Berechnungen/sektorenmodell/allokation.ipynb) | §§2.7 and 3.4. “Quellbilanz vor Allokation” and “Modellannahmen” distinguish the UBA source balance from the allocation case, which includes private motorised transport. Use the source benchmarks and the building-only boundary for the core comparison. |

### Existing outputs and publication exports

In the table, `outputs/konsolidierung/` is the [current research export directory](../../Berechnungen/gebaeudesektormodell/outputs/konsolidierung/). New filenames under `results/` are publication handoff paths relative to this README. **Draft** indicates a saved source or partly supported result. **Archived** identifies earlier results retained for comparison. All results require author review.

| Paper section | Existing result and source | Publication handoff | Status |
|---|---|---|---|
| 2.1–2.3 and supplementary presets | Analysis §§1–3, 12; [Gebaeudepool_Analyse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Analyse.ipynb) §§2–8 (weather and PV series from `data/simulation/ka_PEQ_Nachweistool_DEV.xlsb`, sheets `Wetter` and `PV-Import`; dataset summaries from the V4 Parquet; the heating-demand comparison moved to [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §§6–7, see 3.1); 00 “Projektprüfung”; 01 “Eingaben”. V4 Parquet and [typology catalogue](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/data/referenz/typologien_43200.csv) cover geometry, quality, heat supply, PV, flex, weather and mass. | `results/figures/modelling_framework.svg` (Fig. 1) shows the three scales and their links; it is a schematic generated by `scripts/modelling_framework.py` from `stock_mapping_summary.csv`. Supplementary weather inputs include `results/figures/simulation_weather_pv.png` and `.svg` with source data `results/tables/simulation_weather_pv_summary.csv` (annual weather indicators for Innsbruck 2020 and Wien 2020, Meteonorm 8; PV profile `Dach Ost-West 15° (Wien, 1130 kWh/kWp)`, 5.0 m²/kWp), exported by Gebaeudepool_Analyse §8 (formerly §9). §2.3 keeps only the method of the heating-demand comparison; results and figure are in 3.1. Export `results/tables/archetypes.csv` with areas, storeys and use shares, plus `results/tables/scenario_matrix.csv` with factor levels, units, exclusions and eligible counts. Confirm demand algorithms, validation and the simulation's PEXL commit. | Draft |
| 2.4 | Analysis §§3–5, 11. Annual building electricity demand is `EUI_el_total − EUIev_el`, annual PV is `PV_total`, and the positive electricity criterion is `Stromsaldo > 0` with saldo defined as PV minus demand. The conventional annual primary energy balance is `PEI_saldo_project`. Values are specific to NFA before scaling. The existing contextual target criterion uses `PEI_balance ≥ 0`. | Verified against the PEXL 1.13.1_dev schema and all 43,200 V4 output rows: import components, PV feed-in credit, zero mobility terms and strict positive threshold (§2.4.2). The district-heat ratios reported there are effective annual values. | Draft |
| 2.5–2.6 and supplementary mapping | Analysis §§1–4, 9–10 and 12; 01 “Zustand bilden und Bilanzkontrollen”; 03 §§1–8; 04 scenario table. The stock input table draws on each active state's `laufprotokoll.json` for floor area and heat-supply targets, `flaechenmix.csv` for envelope and PV shares, `Kennwerte.csv` for the flexibility mix, `anwendungen_vergleich.csv` for user electricity intensity and `massnahmenraten.csv` for the reconstructed rates. Weights use NGF/NFA, with BGF/GFA = 1.25 × NFA in the delivered stock. | The stock input table records the saved values. V5 PV capacity and module area are reported. See the derivation in §8 and `results/figures/stock_mapping.png` for the reference mapping. | Draft |
| 2.6 and national benchmarks | First two charts in [Nationales Zielszenario 2040](../../Kapitel/03-zielszenario.qmd#stromerzeugung-und-strombedarf). Source data are [generation](../../Daten/sektorenmodell/stromerzeugung_2040.csv) and [demand](../../Daten/sektorenmodell/strombedarf_2040.csv), both in PJ/a of electricity in 2040 for Transition and the 2023 and 2025 WEM/WAM releases. | [National chart](results/figures/electricity_generation_and_demand_2040.svg) generated in paper notebook 03 §1. The stacks preserve the reported components. Diamonds retain the published totals, and the lower panel retains the source sign for net trade. | Draft |
| 3.1, @fig-energy-demand-and-pv, @fig-heating-plausibility | [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §§2–7 on the full V5 Parquet (43,200 configurations, equal weight, no stock weighting). Fields `UED_heating`, `EUI_el_total − EUIev_el` (electricity excluding mobility, as in 2.4; `EUIev_el` is 0 in V4) and `PV_total` in kWh/(m² NFA·a); envelope groups unrefurbished, 10, 20 and 30 cm (WD1–WD3); ten supply presets with GSHP free cooling separated by cooling system. Main effects (eta²) per factor. Heating-demand comparison (moved from Gebaeudepool_Analyse §8): unrefurbished classes against `data/referenz/heizwaermebedarf_referenz.csv` (draft NGRP May 2025, Table 53; AEA TABULA/EPISCOPE 2014, Tables 2–5), WD1–WD3 against `data/referenz/oib_rl6_hwb_anforderungen.csv`: OIB RL 6, September 2025 edition, Sections 4.4.1–4.4.2 [@oib2025rl6]; major renovation 14 × (1 + 2.8/ℓc) and 20 × (1 + 2.5/ℓc), new construction 9 × (1 + 3.0/ℓc), 8 × (1 + 3.0/ℓc) from 2030 and 13 × (1 + 3.0/ℓc); line values per geometry calculated by the authors with ℓc = conditioned gross volume / thermal envelope area (12.12.2026); reference area conditioned GFA, so the model is converted to GFA with NFA/GFA = 0.8. §7 back-calculates ℓc from each line as a consistency check (0.97–3.8 m). Logic in `modell/gebaeudepool.py`, tests in `tests/test_gebaeudepool.py`. | §11 exports `results/figures/energy_demand_and_pv.png/.svg` with `results/tables/energy_demand_and_pv_summary.csv` (n, median, 5th/95th percentile, min, max per indicator and envelope, supply, PV coverage, geometry) and `results/tables/energy_performance_drivers_summary.csv` (eta²); and `results/figures/heating_demand_plausibility.png/.svg` with `results/tables/heating_demand_plausibility_summary.csv` (previous 60 rows unchanged, plus 30 WD rows and OIB columns). Check the archived CSVs against the final run. | Draft |
| 3.2, @fig-energy-balances-by-archetype | [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §8 on the full V5 Parquet (equal weight). `strom_saldo` = `PV_total − (EUI_el_total − EUIev_el)`, `pe_saldo` = `PEI_saldo_project` (conventional PE balance, 2.4.2); criterion met for a strictly positive unrounded balance; four joint categories. NFA-weighted stock shares remain in 3.3 (Analysis §§3, 5 and 11, `typenflaechen.parquet`, `peq_beitrag.csv`). | §11 exports `results/figures/energy_balances_by_archetype.png/.svg` and `results/tables/energy_balances_by_archetype_summary.csv` (counts and shares of the four categories, share per criterion and median, 5th and 95th percentile of both balances, overall and per factor level). Check the archived CSVs against the final run. | Draft |
| 3.2, @tbl-paired-effects, @fig-positive-energy-determinants | [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §9. Matched pairs differ in one factor only; all other factors (geometry, envelope preset, supply preset, PV coverage, operating mode, climate, thermal mass) are held constant. “Unrefurbished → 10 cm” pairs each of the six unrefurbished presets with WD1; heat-supply changes use gas as reference, plus air-to-water → ground-source heat pump. Minimum PV coverage per combination of the other factors (10,800), with a monotonicity check. Battery storage is not varied in V4 (`Batt_is_used` false throughout). | §11 exports `results/figures/positive_energy_determinants.png/.svg` with `results/tables/positive_energy_determinants_summary.csv` (pairs, median and 5th/95th percentile of both balance changes, shares gaining or losing each criterion; source of @tbl-paired-effects), `results/tables/positive_energy_shares_summary.csv` (heatmap values) and `results/tables/pv_minimum_coverage_summary.csv`. Check the archived CSVs against the final run. | Draft |
| 3.3 and supplementary flows | Analysis §§2, 9–11 and 03 §§6–8. `flaechenmix.csv` covers the active pair in m² NFA, `energietraeger_vergleich.csv` gives demand by carrier, and `massnahmenraten.csv` gives reconstruction-based rates. | See `results/figures/stock_transformation.png` for the two states. | Draft |
| 2.7 and 3.4 | Analysis §§3–4, 7–9 and 11. §2.7 takes the published 2040 benchmarks in PJ/a from `fundstellen.csv`. `szenarienvergleich.csv` gives the same references in TWh/a and the saved building-demand substitution. The separate allocation with private motorised transport is recorded in `strombilanz_national.csv` in PJ/a. Use `szenariosummen.csv` (including `PEI_saldo_project_kWh_a`), `energietraeger_vergleich.csv` and `anwendungen_vergleich.csv` for the stock results. | Review `results/figures/stock_energy_balances.png` with matched annual boundaries and the conventional PE series. The scenario comparison chart uses the contextual PE metric. Confirm the building-only national PV split, align the building-sector demand definitions across the 2040 projections, including ambient heat, district heating and biomass, and identify any comparable national PE benchmark. | Draft |
| 3.5 | V4 operating pairs and wind imports (§7) | Four participation levels, eligible NFA and annual sector imports | Archived |
| 3.6 | Notebook 02 (§8) | Matrix, projections, user demand and allocation checks | V4/V6 |

## 5. Editing and rendering

### Rebuild the paper graphics

Run [03_paper_figures.ipynb](notebooks/03_paper_figures.ipynb) in order from this folder or `notebooks/`. It renders the paper figures and additional diagnostic plots from saved inputs. This is separate from the stock model's flow reconstruction notebook 03. Use Python with pandas, NumPy, Matplotlib (3.10.6 tested), PyArrow and Jupyter. The paired operating comparison reads the archived V4 library. The final section reads the V5 library, model module and geometry file. No model notebook or new simulation is required. Render the paper after inspecting the plots.

| Notebook section | Source and exports |
|---|---|
| 1 | [Framework](scripts/modelling_framework.py) uses V5 control totals. [National electricity](scripts/paper_figures.py) reads `Daten/sektorenmodell/stromerzeugung_2040.csv` and `strombedarf_2040.csv`, checks PV and demand against the projections, and preserves published totals and net trade separately from rounded components. |
| 2–3 | [Paper figures](scripts/paper_figures.py) plots archived pathway, geometry, PV cohort, heat and import tables. Use the V4 participation table with the V4 results. The original calculation scripts call these same plotting functions. |
| 4 | The matrix and matched contrasts use the electricity ledger and paired changes. [Benchmarks](scripts/benchmarks.py) plots national comparisons and PV sites from notebook 02 exports. |
| 5 | `balance_curves` combines V6 rows from `user_electricity_area.csv` and `geometry_margins.csv`. It checks both endpoints and each zero crossing against `geometry_priority.csv`. [Chart data](results/tables/balance_curves_v6.csv) contain minimum, median and maximum surplus area shares (%) at each annual balance in TWh. Setting 0.0 means original V6 loads. Transition means user loads adjusted to 30 TWh/year of total demand. |
| 6 | Reuse the stock model's four V5 figure functions on `scenarios_v5.parquet`, the archived heating table and `archetypes_all.obj`. Run this section after upstream figure exports to restore the paper layout. Weather and the stock mapping remain the two original supplementary exports. |

[Figure style](scripts/figure_style.py) centralises typography, palette, grid and deterministic SVG export. In demand–PV comparisons blue indicates electricity demand and teal indicates rooftop PV. In the allocation comparisons blue, teal and orange indicate low-rise, uniform and tall-building priority. The curve plot also uses line patterns and marker shapes. Preserve the archived V4 and V5 tables until a matched replacement is available.

### Figure selection for review

Seven main figures accompany one scenario guide (@tbl-design-guide). In manuscript order these cover the model, heating demand against published references (conditioned GFA), surplus shares, weighted geometry contributions, pathway totals and cohort sensitivities, annual balance and national PV sites. Keep the two criteria separate. The heatmaps include all ten geometries. Only eight receive stock weights. Geometry allocation at equal module area and the national scatterplot remain in the supplement.

The pathway chart combines V4 totals with the 20 main-stock rows of [pv_heat_sensitivity.csv](results/tables/pv_heat_sensitivity.csv). Panel C gives absolute balances. Rebuild both inputs together before changing library. The former space-heating panel is retained only as a numerical comparison in the text.

The supplementary [paired changes](results/tables/flex_pair_changes_v4.csv) and [scatterplot](results/figures/flex_pair_changes_v4.svg) come from notebook 03, operating comparison, via `paper_figures.paired_flexibility`. Match the 137 positive-area keys in `wind_grid_types.csv` to both modes in `scenarios_v4.parquet`. Columns EUIh_el and EUIc_el are flexible minus conventional in kWh/(m² NFA·year). Check weighted totals against `heavy_newbuild_hp_flex_v4.csv` at each participation level. Rebuild the eligible keys and both reference sources together for V7.

The scope of a possible GHG comparison remains open. No emissions results are inferred from the energy balances.

### Preview

Render HTML locally after editing. Publish to GitHub Pages only on explicit request.

From the repository root, preview the book's publication profile to check the home-page entry.

```bash
quarto preview --profile publikation --to html --no-execute
```

For a standalone HTML preview, run from this directory.

```bash
quarto render manuscript.qmd --to html
quarto preview manuscript.qmd --to html
```

The standalone preview is [`_preview/manuscript.html`](_preview/manuscript.html). Edit the QMD sources. Rendering uses the saved results with computation disabled. Cite verified references from the [shared bibliography](../../references.bib) with Pandoc citation keys.

The GitHub origin is public. Review unpublished manuscript content, simulation inputs and licences before any external sharing. The preview directory is local and Git-ignored. For the AI disclosure record, Codex converted the supplied manuscript, established the Quarto project and drafted the notebook-to-manuscript register from existing files. Perplexity Computer (11.12.2026) added Analysis §13, exported the stock-mapping figure and tables and drafted the §2.5 stock-mapping text. It also added the model notebook `analysen/Gebaeudepool_Analyse.ipynb` with the module `modell/gebaeudepool.py`, exported Fig. 2, drafted the §2.3 simulation text, updated §2.2 and Table 2, and redrew Fig. 1 with `scripts/modelling_framework.py`. It further drafted the §2.6 scenario framework text, the stock-balance and measure-rate equations and Table 5 from the flow-reconstruction configuration. It also drafted the §2.6 comparison with the national Transition projection from author-supplied keywords and the §2.3 revisions, and added the heating-demand plausibility check (Gebaeudepool_Analyse §8, `gebaeudepool.hwb_*`, reference table and tests) with its §2.3 method paragraph. On 12.12.2026 it added [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) with the 3.1 indicators, the main-effect analysis, the OIB RL 6 comparison of WD1–WD3 and the reference table `oib_rl6_hwb_anforderungen.csv` from author-supplied values, moved the heating-demand comparison out of Gebaeudepool_Analyse, drafted the 3.1 text and moved the comparison results from §2.3 to 3.1. It then updated the OIB table to the author-recalculated lines with the formulas from OIB RL 6 (September 2025), added the bibliography entry `oib2025rl6`, extended the notebook with the 3.2 balance categories and matched comparisons and minimum PV coverage, and drafted the merged §3.2 text, @tbl-paired-effects and both figures. Codex assisted with the comparison module, figure notebook, allocation curves, figure styling, source checks, research questions and manuscript revisions. The authors are responsible for reviewing the paper's citations, claims and interpretation.

## 6. Reproducibility / FAIR at submission

Development remains within the existing research repository. At submission or publication, fix a reproducible research snapshot and prepare a DOI-backed archive (for example Zenodo), subject to approval and licensing. A DOI is not a substitute for reproducibility.

Record: exact repository revision and PEXL version, Parquet dataset versions and stable references or checksums, scenario assumptions and stock weights, notebook execution order and software versions, source-to-output mapping, and the generated publication figures/tables. Document access conditions, licences and data dictionary/units. If large or restricted data cannot be archived, provide durable references, access procedures and clearly describe what cannot be reproduced without them. Aim to reproduce figures and tables from the archived simulation inputs; describe the upstream simulation process and its own dependencies separately. Preserve the final manuscript source and relevant references. Archive only the approved publication snapshot, not unrelated private project material.

## 7. Reproducing the scenario comparisons

The archived comparison CSVs use V4. Some pathway quantities in the supplement already use V5. Do not fill missing V5 primary energy cells from V4. Current scripts read version-specific settings from the model and `scripts/stock_inputs.py`. Check the scenario IDs, library and output paths before rebuilding. Keep archived outputs separate.

### Reproducing the 2040 stock sensitivities

The input rows in the consolidated model's `config/szenarien.xlsx` are `Paper_2040_Effizienz`, `Paper_2040_Fernwaerme` and `Paper_2040_Elektrifizierung`. Select these three IDs in notebook `04_Szenariolauf.ipynb` and use full energy evaluation (`MODUS = "Voll"`, `AUSFUEHREN = True`, `ERSETZEN = False` for fresh outputs). Notebook 03 supplies the reference reconstruction for `Bestand_2024_v4_2red__Transition_2040_v4_2_HighDH`. The efficiency inputs take floor areas and envelope shares from `Transition_2040_v4_1_redBGF_SanMax_HighDH` and use the archived V4.2 base and reference PV and heat supply shares. The heating cases vary only the heat supply targets. These assumptions are analyst-defined sensitivities.

Run `python scripts/stock_sensitivities.py` from the paper directory after the reconstructions. The [comparison table](results/tables/stock_sensitivities_2040.csv) links each stock to its state ID. Sources are the scenario register, saved scenario indicators and weights, reconstructed measure areas, and the matching primary energy indicator. Construction, demolition and changes in existing buildings cover 2024–2040. Annual energy quantities describe the 2040 stock.

### Reproducing the heat-pump operating comparison

Run `python scripts/heavy_newbuild_hp_flex.py` from the paper folder after reconstructing the main 2024–2040 pair in notebook 03. The script joins positive heavy heat-pump rows in the pair’s `Neubau.csv` to the operating pairs of the configured Parquet. The [archived V4 comparison](results/tables/heavy_newbuild_hp_flex_v4.csv) supports §3.5. A fresh run writes `heavy_newbuild_hp_flex.csv` for the configured pair. Confirm the pair and signal before regenerating the figures.

### Scenario comparison figures in §§3.3–3.4

Run `python scripts/stock_scenario_figures.py` from the paper folder to regenerate the SVG and PNG exports. The [energy comparison](results/figures/stock_energy_balances.svg) uses the national rows of the analysis notebook’s `outputs/konsolidierung/szenarienvergleich.csv` and the [four stock cases](results/tables/stock_sensitivities_2040.csv). National PV includes ground-mounted installations and is omitted from the building PV panel. The [area comparison](results/figures/stock_transformation.svg) uses the same stock-case export, drawing on the 2024–2040 construction inputs and reconstructed measure areas from notebook 03. Both figures retain the main Transition case as the model reference.
`python scripts/heat_pump_flex_figure.py` generates the archived aggregate diagnostic from `heavy_newbuild_hp_flex.csv` by subtracting the unrounded 0% reference for each end use.

### Wind-signal imports, geometry contributions and crossed efficiency cases

Run `python scripts/wind_grid_and_geometry.py` after the reference flow reconstruction. The wind tables give kWh/(m² NFA·year) by operating type and GWh/year for the full stock; percentage columns use annual grid imports as denominator. The geometry export sums positive and negative area-weighted balances separately. Run `python scripts/crossed_stock_cases.py` for the two mixed area/envelope cases with notebook 04’s model, or use `--export-only` for saved results. Its CSV retains the feasibility status of every cell.

### Reproducing the PV and housing heat-supply sensitivity

Before each new analysis fetch and pull the current upstream branch, inspect new colleague commits and report new results immediately. Run `python scripts/pv_heat_sensitivity.py` from the paper folder. The script reads the main and efficiency reconstructions from notebook 03 or their compact grouped cohort exports in `results/tables/pv_heat_cohorts_*.csv.gz`. It reproduces both original energy balances and exports achieved cohort shares and 40 geometry-based conditional cases (16 main, four retrofit controls, plus their efficiency counterparts). The moderate other-stock retrofit assumption is 20%. For a spatial extension, obtain a settlement-class and heat-network-access crosswalk that can distinguish urban from rural detached houses.

### National parameter study and electricity comparisons

The four named pathways remain the main narrative cases. The matrix supplies controlled national sensitivity tests. The cohort PV/heat cases and heavy new-build flexibility cases answer distributional and operational questions within the main pathways. Repeated reference cases remain identifiable in the comparison ledger.

| Review output | Source and calculation |
|---|---|
| `results/tables/matrix_inputs.csv` | Supplied 2040 matrix, all 144 rows in notebook 04 input format. The six codes after T2040 identify target area, demolition, untreated share, insulation split, heat supply and PV deployment. |
| `scripts/matrix_runs.py`, `results/tables/matrix_status.csv` | Notebook 04 scenario runner, one state and reconstruction per row. Detailed local artefacts are under the consolidated model's results directory. Each row retains the engine status and state identifier. |
| `scripts/matrix_report.py`, `results/tables/electricity_ledger.csv`, `matrix_paired_contrasts.csv` | Gross building demand excluding mobility, annual rooftop output and their signed difference, plus paired contrasts holding five matrix factors fixed. Flexible operation adds the matched V4 change in electricity to the Transition sector total. |
| `results/tables/electricity_benchmarks.csv` | Every case paired with the five top-down cases in `outputs/konsolidierung/szenarienvergleich.csv`. Includes both projection values and signed differences in TWh/year. |
| `matrix_balances.svg`, `matrix_contrasts.svg` | Generated by the reporting script from saved outcomes. The text in `sections/_matrix_results.qmd` is maintained editorially. |

The saved matrix uses V4. For a full rebuild use a matching library, stock states, pathway tables and flexibility export before running `python scripts/matrix_runs.py` and `python scripts/matrix_report.py`. Do not reuse the V4 run cache for a new library. For analysis of saved results, start with the notebook in §8. Quarto uses the saved figures and tables.

- Section 3.4 space-heating text and source table: `scripts/space_heat_changes.py` reads the four notebook 04 stock exports (`Kennwerte.csv`, overall annual space-heating final energy and its electricity component). Period and boundary are common to all four cases.


## 8. Annual national comparison

Run [02_national_comparison](notebooks/02_national_comparison.ipynb) from top to bottom with Python, pandas, NumPy, Matplotlib and openpyxl. The notebook calls [benchmarks.py](scripts/benchmarks.py). It reads the saved ledger and annual V4 exports without running the stock model. Then run `quarto render manuscript.qmd --to html`. Recheck numbers in the Quarto source after changing any input. The report script no longer overwrites manuscript text.

| Notebook section | Output under results/ | Review check |
|---|---|---|
| 1 | tables/matrix_end_uses.csv | Five end uses sum to gross electricity for every matrix case. |
| 2 | tables/national_comparison.csv, tables/national_screen.csv | 194 labelled cases × 5 references. Only 144 factorial cases enter screen counts. The 21 core rows are included. Count conditions separately and jointly. |
| 3–4 | tables/pv_site_balance.csv.gz | 970 pairs × 6 site assumptions from [inputs](inputs/pv_sites.csv). Check both directions of the balance and retain negative residuals. |
| 5 | figures/electricity_pathways.svg, figures/pv_site_balance.svg | Matrix plus named pathways, then matched NGRP/A020/U06/S55/V1 cases. |

**Units and signs.** All energy fields in TWh/year. Fractions use 0–1. Model minus projection for demand and final energy. Final energy is available for the matrix, four pathways and two contrasts. Missing values are intentional. The alternative columns test WEM 2025 Table 19 and Transition Table 10. National substitution changes demand only. In the site export, positive gap means unmet generation. The plotted Δ has the opposite sign (output minus projection). Ground margin is assumed minus required open-land generation. S1–S3 omit unlabelled floating additions and existing non-building PV. The inverse calculation is stored in each row, not counted as another scenario. Site MWp and hectares use one Austrian landfill installation.

**Evidence still needed.** Recover the unrounded FHTW worksheet and surviving non-building share of 2023 PV. Obtain a public reference or clearance for the statement. Check household/service end-use coverage and ambient heat before interpreting final energy differences as savings. Check assumed PV capacity and roof area against the building potential. The site cases are independent of the national projections.

### Review calculations after the V4 checkpoint

Use notebook 02 §§6–9 with the archived V4 inputs. These are exploratory checks. They do not update the simulation, the national projections or the manuscript. A local checkout needs the 144 saved matrix distributions, the four pathway distributions and the two precision retries where applicable. These large working files are outside the paper export. Fetch the commit cca55ea from the project repository for the V5/V6 comparison. The first five sections work independently of these additional inputs.

| Notebook section | Output under results/tables/ | Interpretation |
|---|---|---|
| 6 | stock_geometry_audit.csv, stock_surplus.csv | V4 configuration intensities weighted by each saved distribution. Area and positive are million m² NFA. Surplus and deficit are non-negative annual magnitudes in TWh. Compare residential and non-residential proxies to REP-0880 Tables 11–12 with caution. |
| 7 | cohort_screen.csv | Existing 40 allocations. Four heat settings share each roof outcome. The UBA comparator includes façades. A range check does not pair scenarios or establish feasibility. |
| 8 | annual_balance_threshold.csv | P15 to P00 and P30 to P00, 48 matched pairs each. The interpolated shares depend on the allocations and relative PV coverage mix. They are neither minimum building counts nor hourly exchange estimates. |
| 9 | fixed_stock_versions.csv, ../figures/annual_balance_threshold.svg | Main V4 weights applied separately to three libraries. The figure uses V4 only. |

Use the same 43,200 configuration keys after stripping whitespace. Check V4 electricity, PV and balance against the published ledger and verify the user-load components before comparing versions. V6 uses the identical floor-area weights as a sensitivity. It does not represent a new stock reconstruction. Use the final agreed library and regenerated stock exports for submission.

### Version and interpretation notes for the review

Notebook §8 also exports `fixed_stock_v6.csv` and `fixed_stock_v6_threshold.csv`. Section 10 exports `profile_changes_v5_v6.csv` with counts of changed configuration fields by geometry. The audit uses the repository snapshot [cca55ea](https://github.com/simonschaluppe/peq-higrube/commit/cca55ea). V6 first appeared in 1814bf9. At the inspected revision the stock configuration selects V5, the pool analysis uses V6 and the pool results notebook prepares V7. V7 outputs were unavailable. Do not equate configuration versions with new floor-area cohorts.

All 43,200 V6 records select EAW-2025 instead of Deklaration. The upstream methods and Gebaeudepool_Ergebnisse §7b associate EAW-2025 with ÖNORM B 8110-5:2025-10-15. V6 records 20 °C heating and 26 °C cooling set points. Review changed hull labels, cooling settings and DHW alongside user loads before attributing differences. Residential user electricity includes lighting within the household allowance (author clarification). No separate lighting increment applies. The V6 residential total is 28.5 kWh/(m² NFA·year), equivalent to 22.8 kWh/(m² GFA·year) at NFA/GFA = 0.8.

The profiles contain no autonomous improvement in appliance efficiency through 2045 (author clarification). The paper compares stocks in 2024 and 2040. Holding use-specific intensities fixed isolates stock changes under standard use. More intensive use or increased equipment ownership could offset part of future savings. The model does not quantify rebound or assume that it cancels all efficiency gains. See [IEA 4E, 2016, p. 22](https://www.iea-4e.org/wp-content/uploads/2020/12/4E_2016_S_L_Report_Final.pdf#page=22) for context.

### User electricity sensitivity

Notebook 02 §11 uses the imports cell and the saved stock_surplus.csv and fixed_stock_v6.csv exports. Run those two code cells for a standalone check, or run the full notebook after changing the stock inputs. The output [user_electricity_sensitivity.csv](results/tables/user_electricity_sensitivity.csv) covers two libraries × (144 matrix cases + four named pathways) × five net reductions. All comparisons retain V4 weights. Required percentages are relative to the complete user-load indicator. Positive gaps denote demand above Transition. Balance denotes roof output minus demand. This annual test omits thermal feedback. The paper reports the V6 comparison separately from the V4 results. AI assistance included drafting and checking this sensitivity.

### User electricity and annual balance thresholds

Notebook 02 §12 calls `user_balance_thresholds` in the same module. Run the imports, §11 and §12 with the saved distributions and version snapshots described above. [Reclassified stock rows](results/tables/user_electricity_area.csv) retain all four named pathways and all 144 matrix allocations. [Crossings](results/tables/user_electricity_threshold.csv) and [figure](results/figures/user_electricity_threshold.svg) use 48 matched matrix triplets per library. Each triplet fixes the five non-PV factors. Interpolate the two adjacent PV allocations bracketing annual balance. The outer pair supplies an independent interpolation check. Original PV allocation means the zero-reduction crossing for each triplet. Reclassified and reallocated changes are in percentage points of total net floor area. PV-equipped area refers to floor area assigned to PV configurations. The Transition demand test applies a separate reduction per triplet to achieve 30 TWh/year. It imposes no national PV allocation. These are exploratory annual results with fixed thermal loads.

### Geometry sensitivity

Run notebook 02 §13 with the import cell, the same saved allocations as §12 and its exported thresholds. [Strategy results](results/tables/geometry_priority.csv) cover 48 stock sets, six demand conditions, two libraries and nine priority rules. The eight geometry columns report the percentage of each geometry’s NFA equipped at balance. The fixed-area balance is a separate calculation with the uniform equipped share held constant. [Marginal output](results/tables/geometry_margins.csv) is per additional square metre of NFA in configurations with PV. [Figure](results/figures/geometry_priority.svg) uses the V6 30 TWh case. Priority tests change only the mixture of the 25% and 55% endpoint allocations within each geometry. They preserve all non-PV configuration totals but do not constrain installed capacity, cost or retrofit feasibility. The minimum and maximum are conditional linear bounds.

### Physical PV check

Notebook 02 §14 uses the imports, the §13 export, the V4 endpoint distributions and V4/V6 simulation fields. [Physical totals](results/tables/geometry_capacity.csv) derive GWp and km² from PV_kWp and PV_module_area divided by the simulated NFA_total, then weighted by stock NFA. Each set holds both quantities constant across nine strategies. The common profile gives 1,128.318 kWh/kWp before the 0.9 factor and 1,015.4865 kWh/kWp in the stock outputs. All systems use 5 m²/kWp. Module area is distinct from site area.

Annual surpluses and deficits are sums of signed configuration balances separated by sign. Only the original noFlex profiles support direct consumption and exports. The corresponding fields are blank for adjusted loads. Paired differences are computed before taking medians. Equal annual generation here follows from a shared PV profile. It does not imply equal real-world yields across locations or a change in aggregate hourly residual load at fixed generation and demand.


### Reference mapping audit

Notebook 02 §15 calls `benchmarks.stock_mapping` on the saved V5 reference directory. It verifies the workbook SHA-256 against `laufprotokoll.json`, joins input and effective distributions and checks sums and excluded cells. [Mapping export](results/tables/stock_mapping_v5.csv) includes 700 geometry, 81 envelope and 810 supply coefficients. Each share is conditional on both keys. The fitted weights come from `wirksame_konfiguration`, not generic defaults. For V7 change the snapshot, inspect the dimensions and use a separate output filename.

### Integration review at the V5/V7 handover

The current text combines V5 configuration and main stock results with archived V4 comparisons and V6 fixed-weight checks. Some V5 pathway updates already appear in the supplement and figure descriptions. For example, the V4 CSV gives −0.0742 TWh for electrification, while the V5 table reports −0.08 TWh. Keep version labels until the common rebuild. The V7 comparison is pending. Its two figure blocks are retained in a comment in the supplement until exported. Refresh the analysis inputs, configuration IDs, operating cases, notebook and narrative together for a new baseline. For the V4 flow plot the renovation definition at 7681696 counts 203.6 million m² in the main case. V5 includes partial and further renovation (294.9 million m²). Check both `config/flaechenstroeme/massnahmen.json` and `uebergaenge.json` before rebuilding the cohorts. The merged report script selects the archived V4 operating table for the archived matrix.

V5 stock capacity totals use the two saved `Verteilung.csv` files for Bestand_2024_v5red and Transition_2040_v5_HighDH from cca55ea. Join Archetype to scenario_name in scenarios_v5.parquet and weight PV_kWp and PV_module_area by NGF_m2/NFA_total. The V5 library gives 8,509 positive configurations under both criteria, including 659 at 30% coverage and 4,536 at 90%. The joint criterion is strict. The 30% group includes 618 single-storey configurations.


<a id="editorial-plan"></a>

## 9. Editorial plan and author decisions

This register supersedes earlier revision lists. Sections 4, 7 and 8 document provenance and execution. Local TODOs identify where replacement data enter the manuscript. Update this register when a dependency is resolved. Work in Quarto on main.

### Before V7

1. **Register and scope — consolidated.** Keep the three questions in §1 identical to the introduction. The operating comparison reports annual demand changes and signal-attributed imports. Other signals, heating-only controls, recovery, coincident peaks and independent metered validation are outside this revision.
2. **Sources and assumptions — checked against available inputs.** Remaining evidence and decisions are listed below.
3. **Questions and interpretation — aligned.** Use §1 to check the abstract and conclusions after numerical sign-off. Separate unweighted configurations, weighted NFA, installed capacity and module area. Annual equality describes the tested allocation path. Annual load scaling cannot establish a new hourly self-consumption result.
4. **Literature comparison — integrated, author check open.** See the [comparison notes](literaturrecherche-introduction.md). Check scope, year, geography, weighting, PV definition and primary energy factors before adding any numerical comparison. Keep rebound specific to the end use studied.
5. **Methods and supplement — revised.** The design guide in §2.6 identifies the six comparison families and denominators. The supplement distinguishes conditional shares from national targets and documents the V5 transition rules. Keep the V4 renovation cohort separate.
6. **Results and discussion — revised.** Section 3.4 covers the pathways and §3.6 the matrix, projections and allocation. Discussion §§4.4–4.6 separate heat, PV and operation. The V4 to V6 main-case demand difference combines several changes. Its residual cannot be allocated to a single end use.
7. **Figures and length — reviewed.** The 13 main figure blocks include the annual balance curves and matched contrasts. Weather, mapping, the V4 flow chart, the full matrix and detailed user-load sensitivities are supplementary. The local review includes working notes. Recheck against the 10,500-word target and 12,000-word ceiling after separating the supplement. Revisit all legends and alternative text after V7.
8. **Prepare the data handover.** Define separate input, cache and output paths per version. Record the library hash, state IDs, configuration keys, archived tool revision and signal ID. For every main claim record the output, filter, denominator and unit. Keep V4, V5 and V6 results identifiable until the complete replacement passes review.

### Evidence register for work package 2

| Source and check | Decision or open item |
|---|---|
| STATcube, `statistik_Statistik_Austria_2024.xlsx` under `Bestand_2024_v5red/eingaben`, sheet `Datenblatt 0`, F/H/J rows 11–640 | Verified 2024 NFA for AT1–AT3, 1,890 cells, 1,679 positive, 889,872,558 m². Exclude 2022 and building counts. The reference date is 31 October 2024. Obtain the actual extraction date separately. |
| AEA, `aea2025energiewelt`, slide 17 | Six shares match the 2022 heating system mix. Applying these to 2024 NFA including non-residential uses is a proxy. Review with the model authors. |
| `krista2025waermewende`, p. 10 | Economic potential for 2050 heat demand depends on connection rates. Document why the authors chose 45/30/25% of 2040 NFA for district heat, heat pumps and biomass. No demand-to-area conversion demonstrated. |
| NGRP, TABULA and OIB RL 6 | May draft Tables 41 and 53 support the major-renovation assumption and heating defaults. The worship estimate is also in the May draft. TABULA Tables 2–5 cover housing. Verify the source pages for the annual activity inputs against the December draft before citing that edition for the rates. The workbook arithmetic is documented separately. |
| PEXL and mapping | BauSIM 2024 supports the framework and controller. Mapping checked in §8. Confirm the archived tool build, profile inputs, conversion coefficients and dispatch with the model authors. Confirm the heavy-construction proxy and the scenario rationale. |
| Demand and occupancy | Meteonorm 8.0 manual, Berger and Kernöcker §§3.1–3.2, Majcen et al. and Statistics Austria Tables 8.4–8.5 cited. The German sample is sourced to Loga and Stein’s BBSR project presentation. Do not extrapolate a correction factor. |
| National projections and PV sites | Checked the five demand, generation and final energy rows against REP-0880, REP-0882 and REP-0995. Retain the 300/301 and 53/51 PJ discrepancies. Household and service coverage, ambient heat and self-use remain comparability limits. Confirm access to the FHTW source. Leave unlabelled floating PV and unallocated existing capacity unresolved without source data. |

### After V7

9. **Rebuild and reconcile.** Run the configuration notebook §7b with matched V5/V7 keys. Report paired medians, 5th–95th percentiles and class changes as joint effects. Check heating references and both profile figures. Rebuild the stock pair, flows, consolidation and all families in item 5. Check NFA conservation, strict positive balances, mobility exclusion, energy identities, primary energy factors and wind signal. Refresh §3.5 and both supplementary tables with eligible area and sector-import denominators. Replace all three missing primary energy values together. Recheck §3.6 including user demand, interpolation range, geometry, equal kWp, module area, yield and direct consumption. Flag unbracketed equality points. Update all linked text, figures, captions and alternative text.
10. **Final scientific and language review.** Reconcile each answer with its table. Review British English, equations, rounding, bibliography, links and word count. Write abstract and conclusions last. Remove resolved placeholders. Obtain author approval for affiliations, contributions, funding, acknowledgements, interests, AI disclosure and access conditions. Reproduce the final outputs from a clean checkout and record the archival revision under §6.
