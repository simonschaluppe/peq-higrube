# PED building stock paper

## Submission candidate · 31 December 2026

**From individual buildings to national energy targets — A reusable building archetype catalogue for Austria’s energy transition to 2040** is the current title. The three research questions concern configuration-level electricity and primary energy surpluses, their distribution across the 2024 stock and four 2040 stock scenarios, and the comparison of building demand and on-site generation with national projections. Aggregation, detached-house mapping and PV allocation are sensitivity tests that inform the discussion of district applications. This entry supersedes the earlier framing and figure numbering in the editorial history. The scientific inputs remain at [9668473](https://github.com/simonschaluppe/peq-higrube/tree/9668473707682c058aabd07e2970ef62bea3b58e). This is the data and analysis revision, distinct from the manuscript and journal layout revision. No additional hourly or transition simulations are part of the submission export.

The current revision connects the two national benchmarks to building performance requirements and district targets. Section 2.6 distinguishes the V7 energy intensities from V7 and V4.2 area weights. The four 2040 stock scenarios and the factorial sensitivity analysis are separate designs. The latter combines 48 stock profiles with three levels of PV uptake to give 144 sensitivity cases. Table 3 summarises the comparisons. The revised methods introduce area assignment before aggregation and define gross and net contributions. Section 2.6 distinguishes the PV comparisons at original demand, fixed capacity and fixed equipped NFA. Demand is counted once per stock profile. The terminology is consistent across the manuscript, supplement and figures. AI assistance covered literature screening, manuscript editing, terminology and checks of existing results. No model assumptions or stock weights changed.

### Reusing the catalogue

[Download the V7 package](https://raw.githubusercontent.com/simonschaluppe/peq-higrube/8395413857c2cd59bb4a2e762ff2c915535ab7ee/publications/ped-building-stock/results/tables/PED-catalogue-v7.zip) or open the [data dictionary](inputs/catalogue-guide.md). Unzip and run `python read_catalogue.py`. This reproduces the four-storey example, area-weighted electricity and primary energy balances, both surplus shares and the within-archetype share for MFH_4G. The [release script](scripts/catalogue_release.py) reads V7 scenarios and the five Verteilung tables. It checks all 43,200 keys and the five archived stock totals before writing the CSV package and [area table](results/tables/catalogue_area_v7.csv). Use `primary_balance` directly. The raw DHW factor correction changes 41 classifications, already accounted for in the paper.

The supplement groups the evidence for the three questions into five parts. A (S1–S7) defines the catalogue and inputs. B (S8–S12) links the 2024 weights to four 2040 stock scenarios. C (S13–S17) reports the stock results and operating assumptions. D (S18–S21) covers the 144 sensitivity cases and 48 stock profiles. E (S22–S25) compares national projections and PV potential. Section numbers below the current entry belong to the historical revisions.

### Reproducing the annual contrasts

The [figure and diagnostics snapshot](https://github.com/simonschaluppe/peq-higrube/tree/8395413857c2cd59bb4a2e762ff2c915535ab7ee/publications/ped-building-stock) retains the original catalogue CSV files, stock areas, heat mixes and annual simulation results. Only the guide inside the archive changed. Use the setup cell and §9 of [notebook 02](notebooks/02_national_comparison.ipynb) with the archived tables and [annual_diagnostics.py](scripts/annual_diagnostics.py). No workbook simulation, stock transition or new technology scenario is required.

| Output | Source | Use |
|---|---|---|
| stock_geometry_audit.csv | Notebook 02 §3, benchmarks.stock_diagnostics | Annual demand and on-site PV generation by archetype in the 2024 reference stock and four 2040 stock scenarios. |
| classification_order.csv | PED-catalogue-v7.zip | S15. Classify each configuration or the weighted mean of each occupied geometry. Check all five annual totals. |
| pv30_yield.csv | detached_mapping.csv | S19. Apply a common annual yield factor at fixed demand for each mapping. |
| surplus_denominators.csv | geometry_priority.csv | S21. Count positive NFA relative to total and equipped NFA for low-rise and tall-first priority. |
| pv_size_limits.csv | matrix_nfa.parquet, scenarios_v7.parquet, detached_mapping.csv | S21. Keep the 30 TWh load adjustment and compare size mixes and uptake bounds. Empty contrasts indicate infeasibility. |
| stock_pv_targets.csv | Notebook 02 §10, PED-catalogue-v7.zip, benchmarks._priority_mix | S21. Four V7 stock scenarios at original demand. Three priorities for 100% and 90% annual building electricity coverage. Equipped and surplus shares refer to total NFA. Each nG uptake uses NFA at that storey count, with net electricity in TWh/year. |
| electricity_reference.csv | Notebook 02 §10, PED-catalogue-v7.zip, [Energiebilanz 2024](https://energie.gv.at/verbrauch/wie-ist-der-stromverbrauch) | §4.3. Residential and non-residential uses compared with households and services. Sector consumption is derived from reported shares of 62.70 TWh. No calibration. |
| S3 geometry table | scenarios_v7.parquet and oib_rl6_hwb_anforderungen.csv | Compare the V7 volume and envelope with the length implied by the rounded renovation line. A descriptive check only. |

For the supplementary matrix and balance curves in notebook 03 §§4–5 use the saved electricity ledger, paired contrasts, balance_curves_v7.csv and geometry_priority.csv. For the other revised plots use §§3 and 7. Check the submission render separately from the interactive web version. The four symbols in Table 2 are decorative and excluded from the figure count.

### Scope statement for the submission portal

> How can cities tell which buildings contribute to an annual energy surplus when national projections report only totals? Studies of individual buildings describe what particular designs can achieve. National projections estimate how much energy the whole sector will need. Connecting these scales requires knowing how much floor area each design represents.
>
> We link hourly simulations of 43,200 building configurations to the Austrian building stock. Planners can substitute local floor areas and recalculate annual electricity and primary energy balances without rerunning the simulations.
>
> The order of calculation matters. In Main, our central 2040 stock scenario, configurations with an annual electricity surplus account for 43.2% of net floor area. Averaging the balances within each archetype before classifying it raises that estimate to 77.1%, even though the stock electricity balance stays the same.
>
> This finding addresses the Research Topic’s focus on data quality and repeatable district assessments. It shows which information planners need to retain when combining building records. It also connects Positive Energy District targets to the Sustainable Energy Systems section’s interest in how local energy production and consumption add up across a country.

### Reading and rebuilding the paper

1. Start with the seven configuration attributes in §2.2 and S1. S2 documents the engineering geometries, S9 the conditional area mappings and S19 the detached-house comparison. Section S8 follows a real occupied key through the area join and primary energy correction. The dimensions are author-designed approximations to STATcube classes. The choice of EFH_2G reflects a heating-demand concern and a hypothesis about usable attics. The census extract supplies no separate area for terraced houses. RH_2G remains available in the simulation catalogue and carries zero weight in the 2024 reference stock and all four 2040 stock scenarios.
2. Keep the saved analytical outputs for the submission. For a print-figure refresh run the setup of [notebook 03](notebooks/03_paper_figures.ipynb) and §7. This calls [catalogue_figures.py](scripts/catalogue_figures.py), which calls [catalogue_comparison.py](scripts/catalogue_comparison.py), [catalogue_views.py](scripts/catalogue_views.py), the release script and the existing plot functions. The table below lists the archived inputs. The [type panels](scripts/catalogue_types.py) combine geometry icons and V5/V7 summaries for Figure 3 and read both archived parquet files for the supplementary medians. The [transition comparison](scripts/transition_views.py) and [operating comparisons](scripts/supplement_views.py) use the saved annual results. Do not refresh simulations, weights or other notebooks to change prose. The new SVGs are tracked. High-resolution raster figures are written to the ignored preview folder.
3. Run `quarto render manuscript.qmd --to html` here for the combined web review. Run `python scripts/submission.py --review` after this render to create `_preview/submission/Review.html` with embedded images and data links pinned to the catalogue release. After preparing the print figures, run `python scripts/submission_files.py` here to update the individual files in [submission](submission/). This builds both Word files and 24 TIFFs in `_preview/submission/`, generates PDF reading copies and portal text, and copies the files into their respective folders. No submission ZIP is required. Use Python with python-docx, lxml and Pillow, Pandoc with citeproc, Typst and Node.js with sharp. If needed, set `PED_PANDOC`, `PED_TYPST` and `PED_NODE` to the executable paths and `PED_MODULES` to the node_modules directory containing sharp. The Word manuscript ends with native tables and figure captions. The website keeps its inline layout and combined numbering.
4. For GitHub Pages render the public book from the repository root with `quarto render --profile publikation --no-execute`. Then run `python scripts/submission.py --pages` here before publishing. This checks the copied images against the source and adds the content digest to both inline and enlarged figure URLs. It prevents browsers from reusing earlier diagrams when the filename stays the same. The same step keeps the complete bibliography on the manuscript page and directs all citations to its local entries.

The Word exporter resolves the two texts together and then selects only the works cited in each document. This preserves identical year suffixes in separate reference lists and on the combined page. Both exports use the [local style](inputs/frontiers.csl), adapted from the [Frontiers CSL](https://github.com/citation-style-language/styles/blob/master/frontiers.csl) by Sebastian Karcher and contributors (2024-02-20, CC BY-SA 3.0). The adaptation adjusts conference punctuation and retains report numbers. The 31 December checks used the report title pages for author credits, the BMIMI publication record for report 23b/2025 and the printed proceedings pagination for Tosatto et al. (pp. 2734–2741).
5. Check the final journal proof for equations, labels and table breaks. The paper and the supplement have independent bibliographies. In the upload files Figure S and Table S labels follow display order within the supplement. Section S numbers are section identifiers. The first page counts narrative words including in-text references but excludes headings, equations, tables, figure captions, abstract, declarations and bibliography.

The ten main figures follow display order below. Notebook 03 §7 prepares the print set from existing outputs. The two earlier heating plots had the same V7 values for all 90 geometry–envelope combinations. The retained plot adds the matched V5 series. Figure 2 combines the former use and envelope diagrams. Figure 8 places the national benchmarks and model pathways together. The supplement has 14 further figures. S18 summarises the seven matched comparisons from matrix_paired_contrasts.csv (notebook 03 §4, matrix_report.paired_changes) as a table alongside the ranges for the 144 variants.

| Print figure under results/figures | Frozen input or source | Interpretation |
|---|---|---|
| catalogue_workflow.svg | stock_v7.csv, matrix_inputs.csv | Parallel stock scenarios and sensitivity analysis. The figure checks the three uptake levels for all 48 profiles. Reference counts use Bestand_2024_v7red. |
| catalogue_stock_path.svg | V7 reference Herkunftskohorten.csv, reference and Main Verteilung.csv, interventions_v7_main.csv | Adjacent flows from use through geometry to envelope in 2024 and 2040. New construction and demolition are the residuals against surviving NFA. Each stage is checked against weights. |
| heating_demand_plausibility_linear_v5_v7.svg | Gebaeudepool_Ergebnisse.ipynb §§6–7b, 11, heating_demand_plausibility_v5_v7_summary.csv | 43,200 matched keys. Heating per conditioned GFA with independent NGRP, TABULA and OIB references. |
| catalogue_roofs.svg | scenarios_v7.parquet via benchmarks.configuration_rates | 30 configurations, 10 geometries, PV30, PV70 and PV90 relative to modelled roof area, Vienna, 20 cm, air-source heat pump, conventional control, medium mass. Annual electricity per NFA. |
| catalogue_distributions.svg | V7 catalogue, catalogue_area_v7.csv, notebook 03 §7 | Ten groups of 4,320 configurations. Full-range histograms, medians and positive counts as percentages. Separate area shares within each geometry for the five stocks. A dash denotes zero area. |
| catalogue_changes.svg | positive_energy_determinants_summary.csv | Median changes within matched pairs, 16 contrasts on annual electricity and primary energy per NFA. |
| catalogue_geometry.svg | electricity_by_geometry.csv | Gross deficits, surpluses, net contributions and NFA shares in 2024 and Main. Eight geometries have positive NFA. |
| catalogue_scenarios.svg | Daten/sektorenmodell/stromerzeugung_2040.csv and strombedarf_2040.csv, benchmarks.national, stock_v7.csv | Five national projections including all PV sites and four V7 pathways with on-site PV. Panel B uses a common scale for electricity and PV, with dashed lines at the Transition benchmarks for all three indicators. Transport remains in the national totals in A. Generation, demand, building final energy, annual balances and surplus NFA. |
| catalogue_transition.svg | national_comparison.csv, pv_site_balance.csv.gz | Four labelled pathway markers and 144 stock variants in A. In B, 48 stocks × 3 uptake levels × 3 partial additions. Check 24 identical totals per area, uptake and addition. Delta is counted generation less 149/3.6 TWh/year. |
| catalogue_mapping.svg | detached_mapping.csv, notebook 02 §8 | Original loads and universal PV30 in A. Adjusted 30 TWh/year and height priorities in B. Order by heating mix, NFA, 20/30 cm split, original share and demolition. Each row represents one stock profile. The highlighted example uses T2040_NGRP_A020_U06_S55_V1 from S18 in both panels. Compare the two mappings within each row. |
| Supplement · energy_balances_by_archetype.svg | PED-catalogue-v7.zip | Identical scales on both axes. Panel counts retain the 714 points below the common primary energy limit of −600. |
| Supplement · flex_pair_changes_v7.svg and wind_grid_imports.svg | flex_pair_changes_v7.csv, wind_grid_types.csv and wind_grid_sector.csv | 155 matched pairs. Ordinary least squares with equal weight per configuration, fitted by heat pump type within each package over each group’s observed range. S16 also tabulates the two pooled package fits. Eligibility area sets marker area. Leave each geometry out in turn. Pooled RMSE in percentage points is 3.36 for lines by package, 4.34 for a shared line, 3.75 for lines by supply and 3.56 for quadratics by package. |
| Supplement · cohort_comparison.svg | pv_heat_sensitivity.csv | Pair Main and Efficiency for 20 combinations of housing heat supply and cohort PV allocation in S17. |
| Supplement · site_potentials.svg | inputs/pv_sites.csv, national_comparison.csv | Six independent cases of total potential in S25. The separate table lists all 18 sums using reported additions. |
| Supplement · catalogue_pairs.svg | `catalogue_release.catalogue()` | Individual annual balances and surplus frequencies across the 43,200 unweighted V7 configurations, grouped by geometry and PV size, then heat supply and envelope. |
| Supplement · stock_transformation.svg | measures_v7.csv, interventions_v7_main.csv | Scenario totals, changes in heating systems and joint interventions on the surviving area in Main. |
| Supplement · user_electricity_threshold.svg | user_electricity_threshold.csv, notebook 03 §§5 and 7 | 48 stock profiles. Surplus and equipped NFA shares with original and rebalanced PV at five user load reductions. |


### Plot conventions

[PEXL reporting metadata](https://github.com/simonschaluppe/peexcel/blob/99ca19aeaa58e11b2dd6c8406da86a6e20a09482/data/schemas/1.13.1_dev/CHART_metadata.csv) informs [figure_style.py](scripts/figure_style.py). Local PV uses #5FB564, user loads #7E1141, building services #F34673, district heat #A22110, natural gas #227888 and biomass #245826. The electricity total uses the user-load colour when that total stands alone. Aggregated fossil generation and other national sectors have their own legend. Shades of green indicate roof coverage. Brick red and blue bands identify residential and non-residential geometry with intensity by storey count. V1 and V2 identify heat mixes. Marker shapes identify stock area in Figures 9B and 10. Type labels come from GEOMETRIES in paper_figures.py. The 10, 20 and 30 cm packages use #9EAE50, #48A37D and #00796E. In S16 ordinary imports use Grid_to_min purple (#950F53). Flexible load uses PEI_sub_flex lime (#E6F283). Minimum load combines this lime with purple hatching. The two signal colours are paper-specific variants. Reporting defaults for VRGrid_to_min and VRGrid_to_flex are #FAF2BF and #FFFFFF. Charts use DejaVu Sans with sans-serif fallbacks or embedded glyph outlines.

Notebook 03 §7 reapplies the print styles to the archived climate and PV panels from Gebaeudepool_Analyse §4 and Gebaeudepool_Ergebnisse, the two cohort views from notebook 03 §3 (pv_heat_sensitivity and pv_cohort_shares) and the site comparison (pv_site_balance.csv.gz). The paper uses the vector files. The original model PNGs remain archival outputs.

### Author decisions and remaining checks

Simon Schneider confirmed the byline, contact, contribution split, absence of funding or competing interests and permission to reference the existing public annual simulation results and stock weights. The unposted dissertation was removed from the paper citations. The energy comparison with solar requirements is qualitative. No statutory national installation level, density target or new load estimate is inferred. Before submission confirm the tool/version disclosure with the co-authors, including the entry in [943d186](https://github.com/simonschaluppe/peq-higrube/commit/943d18673cc3adfa6198f3e89c411e23c10f2721) concerning Perplexity Computer, and obtain final approval of interpretation and files. Codex assisted with the catalogue-centred revision, print plots, source mapping, render checks and journal export. Checks for this revision covered the matched heating series, area reconciliation, scenario totals and export consistency. Independent validation of the model remains outside this editorial revision.

**Status** · V7 configurations and five stock states integrated from [b8721bb](https://github.com/simonschaluppe/peq-higrube/commit/b8721bb). The flow, cohort and operating comparisons use V7. The 144 variants and four area and envelope controls use V4.2 floor-area allocations with V7 intensities. See the [editorial plan](#editorial-plan) before release.

**Working title:** Annual Energy Surpluses in Austria’s Building Stock and Their Implications for Positive Energy Districts

**Target:** Frontiers research topic [Enabling Positive Energy District and Climate-Neutral Cities: Data, Governance and Flexibility](https://www.frontiersin.org/research-topics/80823/enabling-positive-energy-district-and-climate-neutral-cities-data-governance-and-flexibility). The topic lists Original Research among its article types. Apply the current [author guidelines](https://www.frontiersin.org/guidelines/author-guidelines) and [AI disclosure policy](https://www.frontiersin.org/guidelines/policies-and-publication-ethics) at submission.

**Working manuscript:** `manuscript.qmd` and the files in `sections/`. See [AGENTS.md](AGENTS.md). The original DOCX is archival only.

## 1. Scientific concept

1. How do construction, renovation, heat supply and PV deployment affect annual building demand and rooftop generation relative to Austrian projections for 2040? How much PV generation remains for buildings under alternative assumptions about other sites?
2. Which combinations of geometry, envelope standard, heat supply and PV coverage achieve an annual electricity or primary energy surplus, and what share of net floor area meets each criterion?
3. When rooftop generation equals annual building electricity demand, how do user demand and the allocation of PV by building height affect the share of floor area with an electricity surplus?

Transition 2040 is the central benchmark. The model excludes mobility and life-cycle impacts. A positive unrounded annual balance is required for each criterion. Use the [V7 stock totals](results/tables/stock_v7.csv) and [configuration summary](results/tables/positive_energy_shares_summary.csv) to distinguish configuration counts from represented NFA. The operating comparison is supplementary. The study does not delineate districts, simulate exchange between neighbours or quantify shifted load.

| Question | Results and interpretation | Limit for the conclusion |
|---|---|---|
| 1 | §§3.3–3.4, 3.6 and 4.4. Pathways, projection differences and residual PV. | Different accounting boundaries preclude metered validation. |
| 2 | §§3.1–3.4 and 4.3. Configuration contrasts and criterion-specific NFA. | Library counts carry equal weight. Only mapped cases contribute to the stock. |
| 3 | §§3.5, 4.1–4.2 and 4.5. Demand, equal capacity and alternative mapping. | Conditional shares at annual equality. No universal PED quota. |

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
| Configurations, reference, four stock scenarios and geometry contributions | V7 reference stock and four scenarios | V7 |
| Area and envelope controls | Four archived V4.2 allocations | V7 |
| 144 variants, annual balance and PV allocation | Verified V4.2 allocations | V7, with one V5 load stress test |
| Paired profile comparison | Fixed V7 main weights for the stock effect | V7 minus V5 |
| Reconstruction, cohort and operating comparisons | Four V7 target stocks and V7 reference | V7 |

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
| 2.4 | Electricity balance = `PV_total − (EUI_el_total − EUIev_el)`. Primary energy starts from `PEI_saldo_project`. | Apply the district heat correction in §9 before testing strict positivity and weighting NFA. | V7, paper factors |
| 2.5–2.6 and supplementary mapping | Stock notebook 01, saved V7 reference workbook and effective allocations | [Mapping](results/tables/stock_mapping_v7.csv), notebook 02 §7. The coefficients and area totals match V5. V7 reconstruction in §7. | V7 weights |
| 2.6 and national benchmarks | First two charts in [Nationales Zielszenario 2040](../../Kapitel/03-zielszenario.qmd#stromerzeugung-und-strombedarf). Source data are [generation](../../Daten/sektorenmodell/stromerzeugung_2040.csv) and [demand](../../Daten/sektorenmodell/strombedarf_2040.csv), both in PJ/a of electricity in 2040 for Transition and the 2023 and 2025 WEM/WAM releases. | [National chart](results/figures/electricity_generation_and_demand_2040.svg) generated in paper notebook 03 §1. The stacks preserve the reported components. Diamonds retain the published totals, and the lower panel retains the source sign for net trade. | Draft |
| 3.1, @fig-energy-demand-and-pv, @fig-heating-plausibility | [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §§2–7 on the full V7 Parquet (43,200 configurations, equal weight, no stock weighting). Fields `UED_heating`, `EUI_el_total − EUIev_el` (electricity excluding mobility, as in 2.4; `EUIev_el` is 0 in V4) and `PV_total` in kWh/(m² NFA·a); envelope groups unrefurbished, 10, 20 and 30 cm (WD1–WD3); ten supply presets with GSHP free cooling separated by cooling system. Main effects (eta²) per factor. Heating-demand comparison (moved from Gebaeudepool_Analyse §8): unrefurbished classes against `data/referenz/heizwaermebedarf_referenz.csv` (draft NGRP May 2025, Table 53; AEA TABULA/EPISCOPE 2014, Tables 2–5), WD1–WD3 against `data/referenz/oib_rl6_hwb_anforderungen.csv`: OIB RL 6, September 2025 edition, Sections 4.4.1–4.4.2 [@oib2025rl6]; major renovation 14 × (1 + 2.8/ℓc) and 20 × (1 + 2.5/ℓc), new construction 9 × (1 + 3.0/ℓc), 8 × (1 + 3.0/ℓc) from 2030 and 13 × (1 + 3.0/ℓc); line values per geometry calculated by the authors with ℓc = conditioned gross volume / thermal envelope area (12.12.2026); reference area conditioned GFA, so the model is converted to GFA with NFA/GFA = 0.8. §7 back-calculates ℓc from each line as a consistency check (0.97–3.8 m). Logic in `modell/gebaeudepool.py`, tests in `tests/test_gebaeudepool.py`. | §11 exports `results/figures/energy_demand_and_pv.png/.svg` with `results/tables/energy_demand_and_pv_summary.csv` (n, median, 5th/95th percentile, min, max per indicator and envelope, supply, PV coverage, geometry) and `results/tables/energy_performance_drivers_summary.csv` (eta²); and `results/figures/heating_demand_plausibility_linear.png/.svg` with `results/tables/heating_demand_plausibility_summary.csv` (60 existing and 30 improved cases with OIB references). Read the V7 exports directly. | V7 |
| 3.2, @fig-energy-balances-by-archetype | Publication notebook 03 §6 calls the model’s `gebaeudepool` reporting functions on a corrected copy. | `energy_balances_by_archetype` figure and summary. Notebook 03 §1 produces the [weighted shares](results/tables/annual_balance_attainment.csv). | V7, paper factors |
| 3.2, @tbl-paired-effects, @fig-positive-energy-determinants | Publication notebook 03 §6 recomputes matched effects, paired surplus frequencies and minimum coverage. | `positive_energy_determinants`, `positive_energy_shares`, `pv_minimum_coverage`. Regenerate after any upstream figure export. | V7, paper factors |
| 3.3–3.4 and 4.3–4.4 | Stock notebooks 01 and 04, five V7 distributions and annual indicators. Publication notebook 03 §§1–2 and 6. | [Totals and state IDs](results/tables/stock_v7.csv), [geometry](results/tables/electricity_by_geometry.csv), [heating](results/tables/space_heat_changes.csv), [fixed-weight changes](results/tables/profile_effects_v5_v7.csv) | V7, paired diagnostic V7 minus V5 |
| 2.7 and 3.4 | Analysis §§3–4, 7–9 and 11. §2.7 takes the published 2040 benchmarks in PJ/a from `fundstellen.csv`. `szenarienvergleich.csv` gives the same references in TWh/a and the saved building-demand substitution. The separate allocation with private motorised transport is recorded in `strombilanz_national.csv` in PJ/a. Use `szenariosummen.csv` (including `PEI_saldo_project_kWh_a`), `energietraeger_vergleich.csv` and `anwendungen_vergleich.csv` for the stock results. | Review `results/figures/stock_energy_balances.png` with matched annual boundaries and the conventional PE series. The scenario comparison chart uses the contextual PE metric. Confirm the building-only national PV split, align the building-sector demand definitions across the 2040 projections, including ambient heat, district heating and biomass, and identify any comparable national PE benchmark. | Draft |
| S17 | V7 operating pairs and wind imports (§7) | Four participation levels, eligible NFA, annual sector imports and on-site PV | V7 |
| 3.5–3.6 | Notebook 02 (§8) | Matrix, projections, user demand and allocation checks | V7 reweighting |

## 5. Editing and rendering

### Rebuild the paper graphics

Run [03_paper_figures.ipynb](notebooks/03_paper_figures.ipynb) in order from this folder or `notebooks/`. It renders the paper figures and additional diagnostic plots from saved inputs. This is separate from the stock model's flow reconstruction notebook 03. Use Python with pandas, NumPy, Matplotlib (3.10.6 tested), PyArrow and Jupyter. The paired operating comparison reads V7. The final section recalculates the primary energy tables and figures and compares V5 and V7 using the two Parquet files. No model notebook or new simulation is required. Render the paper after inspecting the plots.

| Notebook section | Source and exports |
|---|---|
| 1 | [Framework](scripts/modelling_framework.py) uses V7 control totals. [National electricity](scripts/paper_figures.py) reads `Daten/sektorenmodell/stromerzeugung_2040.csv` and `strombedarf_2040.csv`, checks PV and demand against the projections, and preserves published totals and net trade separately from rounded components. |
| 2–3 | [Paper figures](scripts/paper_figures.py) renders V7 pathways, geometry and space heating in §2. Section 3 uses V7 reconstructions for cohorts and operation. |
| 4 | The matrix and matched contrasts use the electricity ledger and paired changes. [Benchmarks](scripts/benchmarks.py) plots national comparisons and PV sites from notebook 02 exports. |
| 5 | `balance_curves` combines V7 rows from `user_electricity_area.csv` and `geometry_margins.csv`. It checks both endpoints and each zero crossing against `geometry_priority.csv`. [Chart data](results/tables/balance_curves_v7.csv) contain minimum, median and maximum surplus area shares (%) at each annual balance in TWh. Setting 0.0 means original V7 loads. Transition means user loads adjusted to 30 TWh/year of total demand. |
| 6 | Regenerate primary energy plots and tables from V7. Use the same factors for the V5/V7 comparison. The heating and electricity panels retain the original physical results. |

[Figure style](scripts/figure_style.py) centralises typography, palette, grid and deterministic SVG export. In demand–PV comparisons blue indicates electricity demand and teal indicates rooftop PV. In the allocation comparisons blue, teal and orange indicate low-rise, uniform and tall-building priority. The curve plot also uses line patterns and marker shapes. Preserve the archived V4 and V5 tables until a matched replacement is available.

### Figure selection for review

Seven main figures currently accompany one scenario guide (@tbl-design-guide). In manuscript order these cover the model, heating demand against published references (conditioned GFA), surplus shares, weighted geometry contributions, pathway energy and surplus shares, annual balance and the national comparison. The paired points include all ten geometries. Eight receive baseline stock weights. S19 separately tests a ninth geometry. The site allocation chart and equal-module-area check are in the supplement.

Figure 5 compares final energy, primary balances and surplus shares. Figure 7 includes both the four V7 pathways and the 40 cohort tests based on reconstructed V7 areas.

The supplementary [paired changes](results/tables/flex_pair_changes_v7.csv) and [scatterplot](results/figures/flex_pair_changes_v7.svg) use 155 V7 configurations with positive eligible NFA. Changes in EUIh_el and EUIc_el are flexible minus conventional in kWh/(m² NFA·year). The plot reconciles these with the eligible totals in heavy_newbuild_hp_flex.csv.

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

### V7 flows and operating comparison

Use publication [notebook 03](notebooks/03_paper_figures.ipynb) §3. The default uses [measures](results/tables/measures_v7.csv) and the existing derived tables. Set `refresh = True` to recalculate the cohort and operating results from the compact [main](results/tables/cohorts_v7_main.parquet) and [efficiency](results/tables/cohorts_v7_efficiency.parquet) allocations. Each row gives m² NFA by target key, initial supply and PV class, and intervention cohort.

To reconstruct the allocations themselves, first call `stocks.export_flows()` after the import cell. This uses the existing model functions in memory, the V7 state IDs in stock_v7.csv, construction and demolition from config/szenarien.xlsx, the eligibility rules from Bestandsentwicklung.xlsx and the common transition and measure definitions in config/flaechenstroeme. It writes only publication tables. Record SciPy and HiGHS versions for archival reuse. Alternative optimal assignments may change the cohort composition even when the endpoint areas match.

- `pv_heat_sensitivity.py` combines two reconstructed stocks, five PV allocations and four residential heating mixes. Partial and subsequent renovations count alongside deep renovations.
- `heavy_newbuild_hp_flex.py` weights the two operating modes on heavy new-build heat-pump NFA. `wind_grid_and_geometry.py` separates ordinary and signal imports and sums direct and flexible PV use. Signal ID 10 covers 21.06% of hours. The participating and national import denominators differ. See PEXL data/schemas/1.13.1_dev/SIM.csv and OUT.csv for the dispatch equations. The minimum load depends on the evolving thermal state. Annual attribution cannot identify shifted energy.
- `stocks.crossed_controls()` uses the four columns of [crossed_nfa.parquet](results/tables/crossed_nfa.parquet) in m². These come from `benchmarks.weights(case)` for the four IDs in [the archived design](results/tables/crossed_stock_cases.csv), joined on normalised keys and zero-filled. All four use V7 intensities in [the comparison](results/tables/crossed_v7.csv). Reference and combined final demand differ from the named V7 pathways by 0.004 and 0.009 TWh/year. The two single changes are unavailable as separate V7 runs.

### National parameter study

The [144 inputs](results/tables/matrix_inputs.csv) and [state IDs](results/tables/matrix_status.csv) describe the original V4.2 transitions. The six codes denote target NFA, demolition, untreated share, insulation split, heat supply and PV uptake. The V4.2 and V7 reference stocks agree to within 0.000001 m² in total absolute differences across 6,636 origin cohorts and 43,200 normalised configuration keys. We retained the verified target areas and recomputed annual indicators with V7. This does not establish that a fresh transition run would reproduce every allocation. The four named V7 pathways are independent. Even the nearest matrix case differs from the main pathway by 0.032 TWh/year in electricity demand.

[Matrix weights](results/tables/matrix_nfa.parquet) contain m² NFA by active key and scenario. They allow reuse without the local run directories. Only to reconstruct this input from the original exports, call `matrix_report.collect_weights()`. It checks state IDs, including the precision retries, and target areas. The historical runner `matrix_runs.py` is outside the publication workflow.

## 8. Annual national comparison

Run [notebook 02](notebooks/02_national_comparison.ipynb) in order with pandas, NumPy, PyArrow, Matplotlib and openpyxl. Then refresh notebook 03 §§4–5. The calculations use [matrix_report](scripts/matrix_report.py) and [benchmarks](scripts/benchmarks.py). The V7 operating and cohort tests stay separate.

| Section | Outputs under results/tables | Interpretation |
|---|---|---|
| 1–2 | electricity_ledger, matrix_end_uses, matrix_paired_contrasts, electricity_benchmarks, national_comparison, national_screen, pv_site_balance | Four stock scenarios and 144 sensitivity cases × five projections × six [site assumptions](inputs/pv_sites.csv). Only factorial cases enter screen counts. |
| 3 | stock_geometry_audit, stock_surplus | Classify strictly positive annual balances by configuration before summing NFA. |
| 4 | user_electricity_sensitivity, user_electricity_area, user_electricity_threshold | Uniform reductions and the reduction for 30 TWh/year. Compare fixed PV with restored balance. |
| 5 | nonresidential_loads, nonresidential_thresholds | Apply ±20% to non-residential user loads, transfer office loads to 26.19% or all of NiWo_3G, or substitute V5 user loads for that class alone. Requires the V7 origin cohorts and V5 library. Only 24 V1 sets bracket zero in the historical stress case. |
| 6 | geometry_priority, geometry_margins, geometry_capacity, balance_curves_v7 | Nine orderings. Distinguish fixed equipped NFA from equal installed capacity. Direct use requires original simulated loads. |

**Units and signs.** All energy fields in TWh/year. Fractions use 0–1. Model minus projection for demand and final energy. Final energy is available for the matrix, four pathways and two contrasts. Missing values are intentional. The alternative columns test WEM 2025 Table 19 and Transition Table 10. National substitution changes demand only. In the site export, positive gap means unmet generation. The plotted Δ has the opposite sign (output minus projection). Ground margin is assumed minus required open-land generation. S1–S3 omit unlabelled floating additions and existing non-building PV. The inverse calculation is stored in each row, not counted as another scenario. Site MWp and hectares use one Austrian landfill installation.

**Evidence still needed.** Recover the unrounded FHTW worksheet and surviving non-building share of 2023 PV. Obtain a public reference or clearance for the statement. Check household/service end-use coverage and ambient heat before interpreting final energy differences as savings. Check assumed PV capacity and roof area against the building potential. The site cases are independent of the national projections.

The profiles contain no autonomous improvement in appliance efficiency through 2045 (author clarification). The paper compares stocks in 2024 and 2040. Holding use-specific intensities fixed isolates stock changes under standard use. More intensive use or increased equipment ownership could offset part of future savings. The model does not quantify rebound or assume that it cancels all efficiency gains. See [IEA 4E, 2016, p. 22](https://www.iea-4e.org/wp-content/uploads/2020/12/4E_2016_S_L_Report_Final.pdf#page=22) for context.

### Reference mapping audit

Notebook 02 §7 reads the saved V7 reference workbook, verifies its recorded hash and compares input and fitted allocations. The [mapping](results/tables/stock_mapping_v7.csv) covers 700 geometry, 81 envelope and 810 heating shares. All match the earlier V5 coefficients.

### Integration review at the V5/V7 handover

The main V7 stock has the same weights as V5. The 161.1 million m² assigned to NiWo_3G use a school profile across six statistical uses. Its electricity change of −5.16 TWh/year exceeds the net stock change of −2.49 TWh/year. The supplementary office-load sensitivity bounds one effect of this proxy. Do not equate the effect of replacing the library with an isolated change in appliances.

The V7 library has 8,985 configurations meeting both annual criteria. All 648 meeting both at 30% roof coverage are single-storey. The V5 flexible heating band varies between +2 and +4 K. V7 uses +2 K. The exported signal is Wind AT 2020, ID 10.


<a id="editorial-plan"></a>

## 9. Editorial plan and author decisions

This register supersedes earlier revision lists. Sections 4, 7 and 8 document provenance and execution. Keep unresolved author decisions here so they remain visible outside the manuscript. Update this register when a dependency is resolved. Work in Quarto on main.

### Submission revision following 35d115a

This entry supersedes the earlier figure and section numbering below. The title and three questions remain unchanged. Figure 6 now shows the annual balance curves and Figure 7 the national comparison. S17 combines the flexibility plot and channel accounting. S18 documents the factorial grid and its input basis. S19 reports the detached-house test. The baseline stays unchanged.

**Reproduction.** Run notebook 02 setup and §1, then set `snapshot = b.MODEL / "results/szenarien/Bestand_2024_v7red"` (or run §7) and execute §8. [benchmarks.detached_mapping](scripts/benchmarks.py) reads the origin cohorts, baseline weights, matrix allocations and V7 library. It uses the existing ledger and scenario IDs. [Output](results/tables/detached_mapping.csv) has 48 rows per mapping. Tall and Low-rise are surplus NFA percentages at 30 TWh/year. Remaining demand and area columns use original loads. P00 means 55% equipped. No flow or simulation runs. The stock run logs for the five V7 cases give 1.3.0-AP3. Dependency notes are in the model directory’s requirements_getestet.txt.

**Author review and disclosure.** OpenAI Codex assisted with restructuring, English editing, the distribution identity, checking literature and V7 inputs, implementation and execution of the reweighting, and HTML review. Authors should record the actual tool version, independently verify the analysis and references and approve the disclosure. Confirm the empirical basis of geometry dimensions and U-values, profile lineage, active zones, fitting tolerance and original batch revision where recoverable. The analysis notebook §13 describes the omitted geometries as a simplification. No empirical justification for the collapse of both heights was located. Review the split as a sensitivity given the 9.33 GWp implied rooftop capacity. Retain the author and rights checks below. Freeze a revision including the new code and CSV before release. The manuscript link to 35d115a identifies the inputs only.

**After submission.** In the living HIGRUBE documentation prioritise observed roof and conditioned areas, differentiated non-residential uses, site-specific PV constraints, occupancy and consumption calibration, structural uncertainty and hourly flexibility with recovery. Keep the teaching example separate from the article.

### AP 7–9 review and handover

- **Scientific review.** Reconstructed primary energy from exported carrier totals for both libraries. Reweighted V7 electricity and primary energy for all five saved stocks. No flexible area or signal-channel imports occur in these states. The 287 primary-only configurations have zero weight. The separate 50% participation case reconciles additional demand, on-site PV and imports. The two heat pathways differ in biomass use by 2.36 TWh/year despite identical biomass area shares. Treat this as a pathway comparison.
- **Editorial and figure review.** Checked the 48 balance points, paired height contrasts, site accounting, captions and rendered links. The review draft has eight figures and one table in the main manuscript and 16 figures and 25 tables in the supplement. Notebook 03 regenerates the revised plots via the existing publication modules. Keep the 20% reduction and the 30 TWh demand test separate.
- **Author decisions.** Confirm the high district heat assumption and 2022 heating-system proxy, the heavy-construction criterion and interpretation of the signal factor as model accounting. Confirm access to the FHTW statement and recover batch revisions where available. See the evidence register for details.
- **Submission.** Prepare separate main and supplementary files with consistent cross-references, check the submission profile and confirm authorship, contributions, funding, conflicts, data rights and archival reference. Record AI assistance with numerical cross-checks, code, figure presentation and English editing for author review and disclosure.

### Decisions retained from the published draft

1. **Register and scope — consolidated.** Keep the three questions in §1 identical to the introduction. The operating comparison reports annual demand changes and signal-attributed imports. Other signals, heating-only controls, recovery, coincident peaks and independent metered validation are outside this revision.
2. **Sources and assumptions — checked against available inputs.** Remaining evidence and decisions are listed below.
3. **Questions and interpretation — aligned.** Use §1 to check the abstract and conclusions after numerical sign-off. Separate unweighted configurations, weighted NFA, installed capacity and module area. Annual equality describes the tested allocation path. Annual load scaling cannot establish a new hourly self-consumption result.
4. **Literature comparison — integrated, author check open.** See the [comparison notes](literaturrecherche-introduction.md). Check scope, year, geography, weighting, PV definition and primary energy factors before adding any numerical comparison. Keep rebound specific to the end use studied.
5. **Methods and supplement — revised.** The design guide in §2.6 identifies the comparisons and denominators. The supplement distinguishes conditional shares from national targets and documents the V7 transition rules. Apply the same renovation definition in all flow comparisons.
6. **Results and discussion — revised.** Section 3.4 covers the pathways and §3.6 the matrix, projections and allocation. Discussion §§4.4–4.6 separate heat, PV and operation. Separate the V5–V7 comparison across all end uses from the user-only stress test.
7. **Figures and length — reviewed.** The seven main figures include the heating comparison and annual balance curves. Matched matrix contrasts are supplementary. Weather, mapping, the V7 flow chart, the full matrix and detailed user-load sensitivities are supplementary. The local review includes the supplement. The main text remains below the 10,500-word target and 12,000-word ceiling. Alternative text supplied for both V5/V7 panels.
8. **Prepare the data handover.** Define separate input, cache and output paths per version. Record the library hash, state IDs, configuration keys, archived tool revision and signal ID. For every main claim record the output, filter, denominator and unit. Keep V4, V5 and V6 results identifiable until the complete replacement passes review.

### Evidence register for work package 2

| Source and check | Decision or open item |
|---|---|
| STATcube, `statistik_Statistik_Austria_2024.xlsx` under `Bestand_2024_v7red/eingaben`, sheet `Datenblatt 0`, F/H/J rows 11–640 | Verified 2024 NFA for AT1–AT3, 1,890 cells, 1,679 positive, 889,872,558 m². Exclude 2022 and building counts. The reference date is 31 October 2024. The source records 9 June 2026 as the last update. Neither this date nor the workbook modification date establishes the extraction date. Obtain it from the original query record if available. |
| AEA, `aea2025energiewelt`, slide 17 | Six shares match the 2022 heating system mix. Applying these to 2024 NFA including non-residential uses is a proxy. Review with the model authors. |
| `krista2025waermewende`, p. 10 | Economic potential for 2050 heat demand depends on connection rates. Document why the authors chose 45/30/25% of 2040 NFA for district heat, heat pumps and biomass. No demand-to-area conversion demonstrated. |
| NGRP, TABULA and OIB RL 6 | May draft Tables 41 and 53 support the major-renovation assumption and heating defaults. The worship estimate is also in the May draft. TABULA Tables 2–5 cover housing. December draft pp. 23–24 confirm the four annual renovation inputs (3.0/7.0 and 2.4/2.2 million m² GFA). Table 41 supports 196 million m². Tables 44 and 50 provide the population and per-capita figures in `flaechen_ist_und_prognose`, row 7. Other conditioned area follows service growth. Amann et al. (2026), pp. 5–7 and 40, support the four-to-one equivalence and the residential benchmark. The V7 depth classes and future rates follow from the model. |
| PEXL and mapping | BauSIM 2024 supports the framework and controller. Mapping checked in §8. See the V7 checks below for provenance, heat factors and dispatch. Confirm the heavy-construction proxy and the scenario rationale. |
| Demand and occupancy | Meteonorm 8.0 manual, Berger and Kernöcker §§3.1–3.2, Majcen et al. and Statistics Austria Tables 8.4–8.5 cited. The German sample is sourced to Loga and Stein’s BBSR project presentation. Do not extrapolate a correction factor. |
| National projections and PV sites | Checked the five demand, generation and final energy rows against REP-0880, REP-0882 and REP-0995. Retain the 300/301 and 53/51 PJ discrepancies. Household and service coverage, ambient heat and self-use remain comparability limits. Confirm access to the FHTW source. Leave unlabelled floating PV and unallocated existing capacity unresolved without source data. |

### V7 integration in submission order

The current priority is one internally consistent manuscript. Keep the title, three research questions and annual scope. Use the existing manual runs and publication notebooks. No additional testing framework or parallel workflow is planned.

**Handover at b8721bb.** The V7 library has 43,200 unique names matching V5. Five saved distributions join to it. The 2024 and main 2040 weights reproduce V5 to numerical precision. The three other distributions differ from the locally available unsuffixed runs. Use the explicit V7 IDs. The 144 local matrix distributions retain the older design.

| Priority | Work and source | Manuscript decision |
|---|---|---|
| 1. Inputs integrated | V7 runs and simulation file pinned in `stock_inputs.py`. Notebook 02 §7 and notebook 03 §§1–2, 6 use these inputs. | Use the saved states for reconstruction. |
| 2. Configurations integrated | §§2.2–2.4, 3.1–3.2 and 4.1–4.2, paired effects, profiles and heating checks updated. V5/V7 panels in supplement. | Active ventilation and cooling settings checked. Common school profile retained as an explicit assumption. DHW correction documented below. Confirm the exact original workbook revision. |
| 3. Stock totals integrated | §§3.3–3.4, 4.3–4.4 and 4.7, pathway and geometry plots, supplementary stock and PE tables updated. | All four pathways have electricity surpluses. See step 5 for the separate control design. |
| 4. Core sensitivity integrated | Notebook 02 §§1–6 reweights 144 V4.2 allocations with V7. All 48 baseline sets bracket zero. Notebook 03 §§4–5 refreshes figures. | Office proxy and V5 stress test retained in the supplement. No new transition or hourly runs. |
| 5. Flow-dependent results integrated | Four V7 reconstructions, 40 heat/PV combinations, 155 pairs, four participation levels and four reweighted area/envelope controls (§7). | The two single-change states have no native V7 runs. Keep the matched V4.2 allocation design labelled. V7 uses PV surplus and signal ID 10. One feasible allocation of overlapping measures is documented in interventions_v7_main.csv. |
| 6. Scientific and editorial review | Questions, numerical claims, scope, abstract and conclusions reviewed. See outstanding sources below. | Author sign-off, declarations, AI disclosure, data rights, software archive and publication-profile review remain before release. |

### V7 source checks and remaining author decisions

- **District heat decision.** Use 1.72 for space heating and DHW in `FW_erneu` in both libraries. Leave `FW_Wien` at 0.33. PEXL workbook 1.13.1_dev at peexcel revision `0706411` shows the mismatch in 💧WW!V5 and V8. The heating carrier in 🔥H!V27 and factors in ⚖!B7 and B13 agree with the exports. Each library has 4,320 affected configurations. [Stock analysis](scripts/stock_sensitivities.py) subtracts 1.39 × `EUIdhw_district_heating` from the original balance for these rows only. Apply once to the original V5/V7 inputs. Recheck the carrier fields before using a later library. Independent reconstruction from delivered energy and grid primary energy gives the same classifications. The [comparison](results/tables/district_heat_factors_v7.csv) labels the paper, original export and Vienna sensitivity separately. No upstream data changes.
- **Batch provenance.** Repository revision `b8721bb`, `scenarios_v7.parquet`, SHA-256 `8dac35e0db07398003820c02d7b9af18c686c132b8914f2fdf83750a68d01a2e`. The embedded catalog records batch `building_sector_v7_EFH_1G_brauchbar`, schema 1_13_1_dev, 432 source files and 43,200 of 43,200 planned rows. Manifest SHA-256 `7277be05e467b27fedcba976f36c9e75f962616b71932d5131dcee314277fbea`. Source hashes were not verified by the catalog. Recover the exact workbook and runner revisions from the batch producer. The matching schema and V7 output channels support the dispatch description in §7.
- **Paired inputs.** V5 and V7 were matched by scenario name after trimming spaces. The review covered NFA_mechvent / NFA_total, cooling_month5–9, cool_cop_1el and EUIc_el. The three omitted labels were checked against renovation_share, EUIev_el, PV_kWp, PV_module_area and PV_total × NFA_total. The supplement distinguishes physical changes from label changes.
- **Before submission.** Confirm the STATcube extraction date if recoverable, the source notes above and the final scenario assumptions. The two isolated controls retain the original four-cell design. The configuration library, stock states and paper outputs need a fixed archival reference.

### Co-author review, AP 10–14

Section headings carry paper numbers to prevent the book from numbering the Introduction as chapter 22. Quarto numbers figures, tables and equations independently of book chapters. Use named links to supplementary sections.

Notebook 02 §3 runs `benchmarks.ventilation_and_cooling()` and exports [service shares and the fan sensitivity](results/tables/ventilation_cooling_v7.csv). Inputs are the original V7 library, five saved distributions and the two reconstructed cohort tables. The last column covers only Main and Efficiency. It counts new MFH and GWB floor area assigned the 30 cm class. A blank means the cohort breakdown was not calculated. The fan test uses 75% of each configuration’s ventilation electricity, fixed thermal loads and unchanged PV. It does not change primary energy or the published baseline.

Review the pairing of envelope, cooling and heat recovery with the modelling team. The Austrian comparisons use households, new dwellings or conditioned areas under different assumptions. They do not provide a direct correction factor. Author names and declarations remain for submission. For disclosure, AI assistance included checking the service presets, calculating the sensitivity, literature screening and editing.

### Austrian stock comparison

Notebook 02 §3 calls `benchmarks.electricity_scope(stock)` using the same rows as [stock_surplus.csv](results/tables/stock_surplus.csv). It removes cooling, converts the V7 NFA to GFA and reports a common-area calculation for comparison only. Keep the 2024 STATcube weights. Tosatto et al. (2026) Table 4 and Appendix S1 cover five classes in 2018. Sum Table 12 heated areas across the ten rows per 2050 scenario. Use §4.1 electricity totals (33.4/21.8 TWh). Multiplying Table 12 row intensities by area instead yields 34.63/22.66 TWh. The cause is unresolved. Retain the published totals and label the intensity estimates as derived. The common area is a rounded reference, not a 2040 allocation.

A future experiment could combine less construction and more renovation with additional storeys on existing buildings. The current transitions retain geometry. Changing the height priority for PV does not simulate vertical extensions.

### Teaching reuse after numerical sign-off

Use the five tracked stock distributions and the V7 library as the starting point. Add a short worked example to the existing README and notebook 02. Reproduce the main balance, then vary one assumption and explain the effects on TWh, positive NFA and the accounting boundary. Start with heating mix at fixed PV, then compare height priorities at fixed capacity. Keep student outputs separate from paper exports. Document which later exercises need local model runs, especially the numerical flows. A fresh checkout should support the first exercise without Excel, a full simulation or changes to the model notebooks.

### Review revision after d341af3

**AP 10 · Scope.** The opening, questions and conclusions distinguish annual building balance from the residual national PV allocation. Deployment is measured by NFA equipped and coverage per roof. The 48 crossings apply to the prescribed mixes only. Retain the title and annual boundaries. AI assistance covered drafting and reconciling the questions and results. TODO for authors — confirm the emphasis on these two comparisons before submission.

**AP 11 · Methods.** §2.5 links the 28% starting assumption to the GFA calculation in S7. §2.6 gives construction and demolition relative to 2024 NFA. §3.4 reports annualised reconstructed improvements from [measures_v7.csv](results/tables/measures_v7.csv), Main, stage 2, divided by initial NFA and 16 years. Do not equate these with dwelling-based monitoring. The design table distinguishes reused weights and external benchmarks.

**TODO for the model authors.** Confirm which zones were active by geometry in the V7 batch and archive the corresponding thermal model reference (PEXL documentation, Envelope, RC model). Two independent zones describe model capability only. All 43,200 V7 rows record EAW-2025. Verify the origin of the hourly shapes separately before attributing them to SIA 2024. Retain the 50/50 school proxy without attributing its consumption to efficiency. Confirm the fitting tolerance used for the 2040 weights separately from the reported 2024 reproduction error.

**AP 12 · Publication figures.** Use notebook 03 with existing tables. §1 calls modelling_framework.framework (stock_v7.csv). §2 calls paper_figures.geometry and stock_figures (electricity_by_geometry.csv, stock_v7.csv and the five national benchmarks). §6 calls stock_sensitivities.configuration_balances, which exports positive_energy_shares_summary.csv before paper_figures.determinants reads the rounded fractions for the paired points. Use the original unrounded classifications for counts. Electricity is violet and primary energy ochre in both surplus plots. Geometry labels end with storey counts.

§4 calls [benchmarks.pathways](scripts/benchmarks.py) for [the national comparison](results/figures/electricity_pathways.svg). Panel A selects only transition_2040 from [national_comparison.csv](results/tables/national_comparison.csv) to avoid repeating the same 148 cases for five benchmarks. Panel B reads the [40 cohort cases](results/tables/pv_heat_sensitivity.csv) from §3, using gross demand and rooftop generation in TWh/year. Both compare annual generation with demand before direct PV use. The band subtracts published non-building totals in [pv_sites.csv](inputs/pv_sites.csv) from 149/3.6 TWh/year. These alternatives include façades in the residual building category. The FHTW additions are separate in S23. Main and District heating nearly coincide. Their true positions are retained.

**Author review.** Confirm readability at final journal size, especially the demand inset and cohort labels. Revisit the temporary eighth main figure before submission. AI assistance included figure design, revision of publication scripts and checks against saved annual outputs.

**Figure 6 follow-up.** Notebook 03 §4, benchmarks.pathways. The inset separates demand at equal rooftop generation. Twenty lines match nominal housing heat targets and PV rules across stocks, even where constraints limit uptake. Panel D subtracts the three labelled FHTW components only. Its residual cannot be interpreted as a roof target. The shaded UBA band uses totals and is independent of panel C.

**AP 13 · Supplementary figures.** Publication notebook 03 §3 calls paper_figures.stock_flows. The V5-labelled stock_mapping_flows.csv supplies the two reference mapping stages. Geometry totals and all geometry × envelope cells agree with V7 weights. The envelope Sankey uses interventions_v7_main.csv for retained areas and the two V7 Verteilung.csv margins for removals and additions by class. These are reconstructed flows, not observed building histories. Check the original transition assumptions with the modelling team before submission.

Notebook 03 §1 uses the reported net trade series independently of rounded component bars. TODO — investigate the 1 and 2 PJ differences in 2025 editions without silently balancing them. §3 pairs wind_grid_types.csv by type with V7 heating and cooling changes. The additional signal channel excludes minimum demand. The denominator includes all end uses. No hourly displacement can be inferred. No upstream files were edited.

**AP 14 · Editorial check.** Quarto HTML review including citations, figures, captions, table and local links. Approximate rendered word counts including headings, captions and table text are 9,050 for §§1–5, under 250 for the abstract and 8,470 separately in the supplement. Submit the supplement separately when applying the 12,000-word main-paper limit. The review revision below moves one figure into the main text. The matched sets bracket balance for the given coverage mix. They cannot identify a unique optimum. The 40 cohort tests yield eight annual surpluses under the reference PV rules and 32 deficits otherwise.

**Remaining human checks.** Review at final print scale and approve interpretation and sources. Resolve the model and trade questions above, confirm authorship, contributions, funding, competing interests, AI disclosure and data rights, then archive the precise code and data revision. No change to the original model, no new simulation and no hourly load-shift estimate.

**Website review.** The 155-pair plot now accompanies §3.5. Import channels and annual reconciliation remain in the supplement. The temporary review layout has eight main figures. Check the submission layout before finalising.

### PV allocation revision · AP 15–18

**AP 15.** Notebook 02 §2 calls benchmarks.allocate. [Site inputs](inputs/pv_sites.csv) distinguish the 2023 assessment, the 2026 assessment (BW000033155, Tables 9, 12–14) and partial FHTW increments. [Site results](results/tables/pv_site_balance.csv.gz) contain 148 stocks × 5 projections × 9 site cases. All 4,440 earlier rows retain their numerical results. The legacy field roof_needed_signed is the remainder including façades and, for increments, omitted sources. Positive potential_gap indicates insufficient total potential. Ground-area equivalents are undefined for the 2026 categories. No attribution of the change between studies to a single driver.

**AP 16.** Notebook 02 §2 calls benchmarks.roof_depth on the 48 P00 stocks, collapses the PV dimension and reassigns each group to one V7 coverage class at a time. [Single-coverage results](results/tables/roof_depth.csv) are unconstrained counterfactuals. A ratio above 100% indicates infeasibility. No transition solver or hourly rerun. The interpolated 46.7–48.5% uses the separate 3:4:4 mix in user_electricity_threshold.csv (zero reduction). The 96 variants below the High estimate are discrete points, not interpolated stocks.

**AP 17.** Archived V7 input excel_Verteilung_Bestand_2024_v5red.xlsx, PV row 12 and Hinweise. The inputs are NFA shares. Their empirical derivation remains open. All five saved V7 distributions reproduce their PV and heating shares to nine decimal places. This verifies the margins only. The 2024 full-year roof yield and all-site annual production differ in time and site coverage. Keep the 7.64 TWh provisional balance distinct from the market report lower bound. Confirm actual roof capacity by commissioning year if available. The 50% participation case uses newly built eligible area only.

**AP 18.** Notebook 03 §4, benchmarks.pathways and _site_panels. The shaded band uses REP-0874 only. Panel C compares each study’s building estimate with the residual for that same row. Panel D subtracts additions only. Keep the wide figure at full text width and check the final proof. AI assistance included source comparison, the coverage calculation, plots and editorial revisions.

**Figure 8 · Annual balance and projection differences.** Notebook 03 §5 reads roof_depth.csv and user_electricity_threshold.csv (zero reduction) from notebook 02. Panel C uses all 48 original-demand stocks. D compares the zero crossings with five projections. Both deltas use model minus projection, so Δ PV is the negative of remaining_national_PV_TWh. S23 gives the same convention for the 144 discrete variants and four pathways. The 35.01 TWh median at balance differs from the main pathway’s 35.48 TWh demand. The supplementary table count increases to 25.
