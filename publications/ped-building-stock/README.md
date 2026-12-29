# PED building stock paper

**Status** · V7 configurations and five stock states integrated from [b8721bb](https://github.com/simonschaluppe/peq-higrube/commit/b8721bb). The factorial, allocation, flow and operating experiments still use earlier inputs. See the [editorial plan](#editorial-plan) before release.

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

Keep the existing manual runs and scripts in place. The model author maintains the stock and flow calculations. The paper uses saved outputs. Run notebook 03 in this paper directory only when refreshing the figures. Quarto renders the saved figures without running the stock model.

### Which version produced each result?

For the current manuscript, keep the following comparisons separate.

| Paper result | Floor areas | Simulation library |
|---|---|---|
| Configurations, reference, four pathways and geometry contributions | Five saved V7 stocks | V7 |
| 144 variants, crossed controls, cohort and operating comparisons | Archived V4.2 stocks | V4 |
| Updated annual balance and PV allocation sensitivities | V4 stock weights, varied as specified in each sensitivity | V6 |
| Paired profile comparison | Fixed V7 main weights for the stock effect | V7 minus V5 |
| Historical flow reconstruction | Explicitly labelled V4 and V5 tables | No V7 flow rates inferred |

For a new manual run, record the base stock and the simulation library next to the result. The same scenario name can refer to different runs. See §7 for the three reused names.

### Example of manuscript integration

```markdown
The annual electricity and primary energy balances are compared in
@fig-energy-balances-by-archetype.

![Annual energy balances by building archetype.](results/figures/energy_balances_by_archetype.png){#fig-energy-balances-by-archetype}
```

Replace the matching TODO block when the result is available and retain its existing identifier. Paths resolve from `manuscript.qmd`. Use a native Markdown table for short reviewed summaries, and retain the CSV as the numerical source.

## 4. Result handoff register

### Active data and notebook entry points

The active pair is **`Bestand_2024_v7red`** and **`Transition_2040_v7_HighDH`**. [Stock inputs](scripts/stock_inputs.py) pins the matching library and the three suffixed V7 alternatives. Read the five saved runs directly for annual results. Model notebooks remain the source of the runs.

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
| 2.5–2.6 and supplementary mapping | Stock notebook 01, saved V7 reference workbook and effective allocations | [Mapping](results/tables/stock_mapping_v7.csv), notebook 02 §15. The coefficients and area totals match V5. Reconstruction rates remain historical. | V7 weights |
| 2.6 and national benchmarks | First two charts in [Nationales Zielszenario 2040](../../Kapitel/03-zielszenario.qmd#stromerzeugung-und-strombedarf). Source data are [generation](../../Daten/sektorenmodell/stromerzeugung_2040.csv) and [demand](../../Daten/sektorenmodell/strombedarf_2040.csv), both in PJ/a of electricity in 2040 for Transition and the 2023 and 2025 WEM/WAM releases. | [National chart](results/figures/electricity_generation_and_demand_2040.svg) generated in paper notebook 03 §1. The stacks preserve the reported components. Diamonds retain the published totals, and the lower panel retains the source sign for net trade. | Draft |
| 3.1, @fig-energy-demand-and-pv, @fig-heating-plausibility | [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §§2–7 on the full V7 Parquet (43,200 configurations, equal weight, no stock weighting). Fields `UED_heating`, `EUI_el_total − EUIev_el` (electricity excluding mobility, as in 2.4; `EUIev_el` is 0 in V4) and `PV_total` in kWh/(m² NFA·a); envelope groups unrefurbished, 10, 20 and 30 cm (WD1–WD3); ten supply presets with GSHP free cooling separated by cooling system. Main effects (eta²) per factor. Heating-demand comparison (moved from Gebaeudepool_Analyse §8): unrefurbished classes against `data/referenz/heizwaermebedarf_referenz.csv` (draft NGRP May 2025, Table 53; AEA TABULA/EPISCOPE 2014, Tables 2–5), WD1–WD3 against `data/referenz/oib_rl6_hwb_anforderungen.csv`: OIB RL 6, September 2025 edition, Sections 4.4.1–4.4.2 [@oib2025rl6]; major renovation 14 × (1 + 2.8/ℓc) and 20 × (1 + 2.5/ℓc), new construction 9 × (1 + 3.0/ℓc), 8 × (1 + 3.0/ℓc) from 2030 and 13 × (1 + 3.0/ℓc); line values per geometry calculated by the authors with ℓc = conditioned gross volume / thermal envelope area (12.12.2026); reference area conditioned GFA, so the model is converted to GFA with NFA/GFA = 0.8. §7 back-calculates ℓc from each line as a consistency check (0.97–3.8 m). Logic in `modell/gebaeudepool.py`, tests in `tests/test_gebaeudepool.py`. | §11 exports `results/figures/energy_demand_and_pv.png/.svg` with `results/tables/energy_demand_and_pv_summary.csv` (n, median, 5th/95th percentile, min, max per indicator and envelope, supply, PV coverage, geometry) and `results/tables/energy_performance_drivers_summary.csv` (eta²); and `results/figures/heating_demand_plausibility_linear.png/.svg` with `results/tables/heating_demand_plausibility_summary.csv` (60 existing and 30 improved cases with OIB references). Read the V7 exports directly. | V7 |
| 3.2, @fig-energy-balances-by-archetype | [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §8 on the full V7 Parquet (equal weight). `strom_saldo` = `PV_total − (EUI_el_total − EUIev_el)`, `pe_saldo` = `PEI_saldo_project` (conventional PE balance, 2.4.2); criterion met for a strictly positive unrounded balance; four joint categories. NFA-weighted stock shares remain in 3.3 (Analysis §§3, 5 and 11, `typenflaechen.parquet`, `peq_beitrag.csv`). | §11 exports `results/figures/energy_balances_by_archetype.png/.svg` and `results/tables/energy_balances_by_archetype_summary.csv` (counts and shares of the four categories, share per criterion and median, 5th and 95th percentile of both balances, overall and per factor level). Read the V7 exports directly. | V7 |
| 3.2, @tbl-paired-effects, @fig-positive-energy-determinants | [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §9. Matched pairs differ in one factor only; all other factors (geometry, envelope preset, supply preset, PV coverage, operating mode, climate, thermal mass) are held constant. “Unrefurbished → 10 cm” pairs each of the six unrefurbished presets with WD1; heat-supply changes use gas as reference, plus air-to-water → ground-source heat pump. Minimum PV coverage per combination of the other factors (10,800), with a monotonicity check. Battery storage is not varied in V4 (`Batt_is_used` false throughout). | §11 exports `results/figures/positive_energy_determinants.png/.svg` with `results/tables/positive_energy_determinants_summary.csv` (pairs, median and 5th/95th percentile of both balance changes, shares gaining or losing each criterion; source of @tbl-paired-effects), `results/tables/positive_energy_shares_summary.csv` (heatmap values) and `results/tables/pv_minimum_coverage_summary.csv`. Read the V7 exports directly. | V7 |
| 3.3–3.4 and 4.3–4.4 | Stock notebooks 01 and 04, five V7 distributions and annual indicators. Publication notebook 03 §§1–2 and 6. | [Totals and state IDs](results/tables/stock_v7.csv), [geometry](results/tables/electricity_by_geometry.csv), [heating](results/tables/space_heat_changes.csv), [fixed-weight changes](results/tables/profile_effects_v5_v7.csv) | V7, paired diagnostic V7 minus V5 |
| 2.7 and 3.4 | Analysis §§3–4, 7–9 and 11. §2.7 takes the published 2040 benchmarks in PJ/a from `fundstellen.csv`. `szenarienvergleich.csv` gives the same references in TWh/a and the saved building-demand substitution. The separate allocation with private motorised transport is recorded in `strombilanz_national.csv` in PJ/a. Use `szenariosummen.csv` (including `PEI_saldo_project_kWh_a`), `energietraeger_vergleich.csv` and `anwendungen_vergleich.csv` for the stock results. | Review `results/figures/stock_energy_balances.png` with matched annual boundaries and the conventional PE series. The scenario comparison chart uses the contextual PE metric. Confirm the building-only national PV split, align the building-sector demand definitions across the 2040 projections, including ambient heat, district heating and biomass, and identify any comparable national PE benchmark. | Draft |
| 3.5 | V4 operating pairs and wind imports (§7) | Four participation levels, eligible NFA and annual sector imports | Archived |
| 3.6 | Notebook 02 (§8) | Matrix, projections, user demand and allocation checks | V4/V6 |

## 5. Editing and rendering

### Rebuild the paper graphics

Run [03_paper_figures.ipynb](notebooks/03_paper_figures.ipynb) in order from this folder or `notebooks/`. It renders the paper figures and additional diagnostic plots from saved inputs. This is separate from the stock model's flow reconstruction notebook 03. Use Python with pandas, NumPy, Matplotlib (3.10.6 tested), PyArrow and Jupyter. The paired operating comparison reads the archived V4 library. The final section displays existing V7 exports and compares V5 and V7 using the two Parquet files. No model notebook or new simulation is required. Render the paper after inspecting the plots.

| Notebook section | Source and exports |
|---|---|
| 1 | [Framework](scripts/modelling_framework.py) uses V7 control totals. [National electricity](scripts/paper_figures.py) reads `Daten/sektorenmodell/stromerzeugung_2040.csv` and `strombedarf_2040.csv`, checks PV and demand against the projections, and preserves published totals and net trade separately from rounded components. |
| 2–3 | [Paper figures](scripts/paper_figures.py) renders V7 pathways, geometry and space heating in §2. Section 3 uses archived V4 inputs for cohorts and operation. |
| 4 | The matrix and matched contrasts use the electricity ledger and paired changes. [Benchmarks](scripts/benchmarks.py) plots national comparisons and PV sites from notebook 02 exports. |
| 5 | `balance_curves` combines V6 rows from `user_electricity_area.csv` and `geometry_margins.csv`. It checks both endpoints and each zero crossing against `geometry_priority.csv`. [Chart data](results/tables/balance_curves_v6.csv) contain minimum, median and maximum surplus area shares (%) at each annual balance in TWh. Setting 0.0 means original V6 loads. Transition means user loads adjusted to 30 TWh/year of total demand. |
| 6 | Display the four configuration panels from the model author's exports. [Stock analysis](scripts/stock_sensitivities.py) compares V5 and V7 at fixed V7 target weights. |

[Figure style](scripts/figure_style.py) centralises typography, palette, grid and deterministic SVG export. In demand–PV comparisons blue indicates electricity demand and teal indicates rooftop PV. In the allocation comparisons blue, teal and orange indicate low-rise, uniform and tall-building priority. The curve plot also uses line patterns and marker shapes. Preserve the archived V4 and V5 tables until a matched replacement is available.

### Figure selection for review

Seven main figures accompany one scenario guide (@tbl-design-guide). In manuscript order these cover the model, heating demand against published references (conditioned GFA), surplus shares, weighted geometry contributions, pathway totals and surplus shares, annual balance and national PV sites. Keep the two criteria separate. The heatmaps include all ten geometries. Only eight receive stock weights. Geometry allocation at equal module area and the national scatterplot remain in the supplement.

Panels A and B compare national projections with V7 demand and rooftop generation. Panel C uses the same four V7 pathways for both surplus criteria. The separate 40-case cohort comparison remains V4.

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

### Archived 2040 stock sensitivities

The [four-pathway table](results/tables/stock_sensitivities_2040.csv) and [matrix status](results/tables/matrix_status.csv) identify the archived V4 states. The three names `Paper_2040_Effizienz`, `Paper_2040_Fernwaerme` and `Paper_2040_Elektrifizierung` now refer to the V5 base in `config/szenarien.xlsx`. Rerunning these rows with the current settings will not reproduce the archived V4 comparison.

Publication notebook 03 §§1–2 reads `Kennwerte.csv` and `Verteilung.csv` for the five V7 runs. [Stock analysis](scripts/stock_sensitivities.py) joins the untrimmed Archetype key to scenario_name, reconciles demand and PV, and sums signed annual intensities weighted by NFA. Compute shares before netting. No flow reconstruction or model rerun is needed.

### Reproducing the heat-pump operating comparison

Run `python scripts/heavy_newbuild_hp_flex.py` from the paper folder after reconstructing the main 2024–2040 pair in notebook 03. The script joins positive heavy heat-pump rows in the pair’s `Neubau.csv` to the operating pairs of the configured Parquet. The [archived V4 comparison](results/tables/heavy_newbuild_hp_flex_v4.csv) supports §3.5. A fresh run writes `heavy_newbuild_hp_flex.csv` for the configured pair. Confirm the pair and signal before regenerating the figures.

### Scenario comparison figures in §§3.3–3.4

Run notebook 03 §§1–2 or `python scripts/stock_sensitivities.py` followed by `python scripts/stock_scenario_figures.py` for the [V7 pathway figure](results/figures/stock_energy_balances.svg). The flow chart remains archived V4.
`python scripts/heat_pump_flex_figure.py` generates the archived aggregate diagnostic from `heavy_newbuild_hp_flex.csv` by subtracting the unrounded 0% reference for each end use.

### Wind-signal imports, geometry contributions and crossed efficiency cases

Run `python scripts/wind_grid_and_geometry.py` after the reference flow reconstruction. The wind tables give kWh/(m² NFA·year) by operating type and GWh/year for the full stock; percentage columns use annual grid imports as denominator. The separate stock_sensitivities export sums positive and negative area-weighted balances separately. Run `python scripts/crossed_stock_cases.py` for the two mixed area/envelope cases with notebook 04’s model, or use `--export-only` for saved results. Its V7 CSV retains the feasibility status of every cell.

### Reproducing the PV and housing heat-supply sensitivity

After both V7 reconstructions are available, run `python scripts/pv_heat_sensitivity.py` from the paper folder. The script reads the main and efficiency reconstructions from notebook 03 or their compact grouped cohort exports in `results/tables/pv_heat_cohorts_v7_*.csv.gz`. It reproduces both original energy balances and exports achieved cohort shares and 40 geometry-based conditional cases (16 main, four retrofit controls, plus their efficiency counterparts). The moderate other-stock retrofit assumption is 20%. For a spatial extension, obtain a settlement-class and heat-network-access crosswalk that can distinguish urban from rural detached houses.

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

Notebook 02 §15 reads the saved V7 reference workbook, verifies its recorded hash and compares input and fitted allocations. The [mapping](results/tables/stock_mapping_v7.csv) covers 700 geometry, 81 envelope and 810 heating shares. All match the earlier V5 coefficients.

### Integration review at the V5/V7 handover

The main V7 stock has the same weights as V5. The 161.1 million m² assigned to NiWo_3G use a school profile across six statistical uses. Its electricity change of −5.16 TWh/year exceeds the net stock change of −2.49 TWh/year. Review this proxy before interpreting the national demand gap. Do not equate the effect of replacing the library with an isolated change in appliances.

The V7 library has 9,026 configurations meeting both annual criteria. All 660 meeting both at 30% roof coverage are single-storey. The V5 flexible heating band varies between +2 and +4 K. V7 uses +2 K. The exported signal is Wind AT 2020, ID 10.


<a id="editorial-plan"></a>

## 9. Editorial plan and author decisions

This register supersedes earlier revision lists. Sections 4, 7 and 8 document provenance and execution. Local TODOs identify where replacement data enter the manuscript. Update this register when a dependency is resolved. Work in Quarto on main.

### Decisions retained from the published draft

1. **Register and scope — consolidated.** Keep the three questions in §1 identical to the introduction. The operating comparison reports annual demand changes and signal-attributed imports. Other signals, heating-only controls, recovery, coincident peaks and independent metered validation are outside this revision.
2. **Sources and assumptions — checked against available inputs.** Remaining evidence and decisions are listed below.
3. **Questions and interpretation — aligned.** Use §1 to check the abstract and conclusions after numerical sign-off. Separate unweighted configurations, weighted NFA, installed capacity and module area. Annual equality describes the tested allocation path. Annual load scaling cannot establish a new hourly self-consumption result.
4. **Literature comparison — integrated, author check open.** See the [comparison notes](literaturrecherche-introduction.md). Check scope, year, geography, weighting, PV definition and primary energy factors before adding any numerical comparison. Keep rebound specific to the end use studied.
5. **Methods and supplement — revised.** The design guide in §2.6 identifies the six comparison families and denominators. The supplement distinguishes conditional shares from national targets and documents the V5 transition rules. Keep the V4 renovation cohort separate.
6. **Results and discussion — revised.** Section 3.4 covers the pathways and §3.6 the matrix, projections and allocation. Discussion §§4.4–4.6 separate heat, PV and operation. The V4 to V6 main-case demand difference combines several changes. Its residual cannot be allocated to a single end use.
7. **Figures and length — reviewed.** The seven main figures include the heating comparison and annual balance curves. Matched matrix contrasts are supplementary. Weather, mapping, the V4 flow chart, the full matrix and detailed user-load sensitivities are supplementary. The local review includes working notes. Recheck against the 10,500-word target and 12,000-word ceiling after separating the supplement. Revisit all legends and alternative text after V7.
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

### V7 integration in submission order

The current priority is one internally consistent manuscript. Keep the title, three research questions and annual scope. Use the existing manual runs and publication notebooks. No additional testing framework or parallel workflow is planned.

**Handover at b8721bb.** The V7 library has 43,200 unique names matching V5. Five saved distributions join to it. The 2024 and main 2040 weights reproduce V5 to numerical precision. The three other distributions differ from the locally available unsuffixed runs. Use the explicit V7 IDs. The 144 local matrix distributions retain the older design. Main-path flow graphics are available, but the numerical V7 flow directories were absent at review.

| Priority | Work and source | Manuscript decision |
|---|---|---|
| 1. Inputs integrated | V7 runs and simulation file pinned in `stock_inputs.py`. Notebook 02 §15 and notebook 03 §§1–2, 6 use these inputs. | Legacy matrix and operating comparisons retain their own inputs. |
| 2. Configurations integrated | §§2.2–2.4, 3.1–3.2 and 4.1–4.2, paired effects, profiles and heating checks updated. V5/V7 panels in supplement. | Confirm active ventilation and cooling settings, workbook revision, factors and the representativeness of the school profile with the authors. |
| 3. Stock totals integrated | §§3.3–3.4, 4.3–4.4 and 4.7, pathway and geometry plots, supplementary stock and PE tables updated. | All four pathways have electricity surpluses. Keep the remaining controls and flow rates versioned until step 5. |
| 4. Core sensitivity | Reproduce the 144 combinations with a documented V7 basis via the existing model workflow. Keep the 48 matched sets distinct from the four pathways. Use paper notebook 02 to refresh demand, national projections, PV site residuals, user loads, interpolation, geometry and equal-capacity results. | Update §3.6, §4.5, balance curves and site plot. Check that each set brackets zero. Distinguish fixed equipped NFA from fixed capacity. Report direct PV use only for simulated loads. If only old weights are available, label the exercise explicitly as reweighting. |
| 5. Flow-dependent results | Obtain numerical reconstructions through the existing model workflow for reported measures, including main and efficiency cohorts. Confirm renovation definition, area-only and envelope-only controls, 40 cohort cases and eligible flexible pairs. Verify signal, temperature bands and import denominators. | Update §§2.5–2.6, 3.4–3.5, 4.6 and supplementary flow and operating tables. If inputs remain unavailable, discuss dropping unsupported secondary contrasts before submission. Never reuse V4 rates or eligible areas as V7 values. |
| 6. Final review | Refresh derived plots in notebook 03 without overwriting the colleague’s V7 exports with legacy data. Reconcile figures, captions, alt text, equations and linked tables. Review the evidence register, references, British English and 12,000-word limit. | Finish abstract and conclusions last. Resolve TODOs, declarations, AI disclosure, data rights and archival revision with the authors. Render standalone HTML and the publication profile before release. |

### Teaching reuse after numerical sign-off

Use the five tracked stock distributions and the V7 library as the starting point. Add a short worked example to the existing README and notebook 02. Reproduce the main balance, then vary one assumption and explain the effects on TWh, positive NFA and the accounting boundary. Start with heating mix at fixed PV, then compare height priorities at fixed capacity. Keep student outputs separate from paper exports. Document which later exercises need local model runs, especially the 144 distributions and numerical flows. A fresh checkout should support the first exercise without Excel, a full simulation or changes to the model notebooks.
