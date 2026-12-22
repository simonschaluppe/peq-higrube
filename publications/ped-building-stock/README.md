# PED building stock paper

**Status:** Quarto working manuscript and initial result handoff. The register identifies the saved research inputs and the exports still needed for publication.

**Working title:** Annual Energy Surpluses in Austria’s Building Stock and Their Implications for Positive Energy Districts

**Target:** Frontiers research topic [Enabling Positive Energy District and Climate-Neutral Cities: Data, Governance and Flexibility](https://www.frontiersin.org/research-topics/80823/enabling-positive-energy-district-and-climate-neutral-cities-data-governance-and-flexibility). The topic lists Original Research among its article types. Apply the current [author guidelines](https://www.frontiersin.org/guidelines/author-guidelines) and [AI disclosure policy](https://www.frontiersin.org/guidelines/policies-and-publication-ethics) at submission.

**Working manuscript:** `manuscript.qmd` and the files in `sections/`. **Original draft:** `Paper_A_PED_Building_Stock_Manuscript.docx` (the agreed, prefilled English working manuscript; supplied separately). See `AGENTS.md` for binding publication-specific working rules.

## 1. Scientific concept

The paper connects three scales: (1) hourly archetype simulations and positive energy potential, (2) bottom-up aggregation to the future Austrian building stock, and (3) contribution to energy demand reduction, renewable generation and temporal energy system interaction.

- **RQ1:** Which combinations of building geometry, envelope standard, heat supply and PV deployment achieve a positive annual electricity balance, and which achieve a positive annual primary energy balance?
- **RQ2:** How does the allocation of net floor area to building configurations affect sectoral energy demand, PV generation and the share of floor area meeting each annual balance criterion?
- **RQ3:** How do the annual sector balances vary across stock projections, and how much electricity demand could be shifted under the modelled operating conditions as the share of flexible building types changes?

Use the existing Transition 2040 scenario as the central application, rather than inventing a dedicated PED policy scenario. Treat both electricity and primary energy balances explicitly and retain the conventional positive annual balance criterion. A building stock aggregate is not itself proof of district-level PED implementation. Exclude LCA and mobility from the core scope. Additional bottom-up stocks with different allocations of net floor area to the new flexible types are planned. The type simulations are in progress. Stock weights and comparative results for these variants are pending. Verify the availability of scenario comparisons before making comparative claims about additional PED contributions.

The 2023 final energy statistic provides national context. The modelled reference stock is 2024. The annual component of RQ3 is supported for the existing reference pair. The flexibility component awaits the new types, stock weights and operating references. The active exports provide no verified stock-wide hourly series. The [annual balance attainment table](results/tables/annual_balance_attainment.csv) groups the active typology export by year and the signs of Stromsaldo and PEI_saldo_project. It reports configuration counts and represented net floor area for all four outcomes.

### Outline

| Section | Content |
|---|---|
| Abstract | Motivation, multiscale methodology, quantitative findings, contribution |
| 1 Introduction | Energy transition; PEDs; gap between individual districts and building stock modelling; research questions |
| 2.1 Overall modelling framework | PEXL and scale transition |
| 2.2 Building and district archetypes | Geometry, use, envelope, renovation, supply systems, PV, storage |
| 2.3 Hourly energy simulation | Energy demand, supply, operation, validation, database |
| 2.4 Energy balance and performance indicators | Electricity, primary energy, demand/generation, grid interaction |
| 2.5 Bottom-up building stock modelling | Statistics, archetype assignment, weighting, aggregation |
| 2.6 Building stock transformation scenarios | Reference and Transition 2040, assumptions |
| 2.7 Assessment of energy system contribution | Comparable national energy targets, boundaries, residual demand |
| 3.1 Energy performance of building archetypes | Demand and PV potential |
| 3.2 Positive energy potential | Electricity and primary energy target achievement |
| 3.3 Determinants of positive energy performance | Geometry, renovation, heating, PV, interactions |
| 3.4 Transformation of national building stock | Composition, carriers, demand, aggregated balances |
| 3.5 Contribution to future energy system targets | Renewable generation, demand, surpluses and deficits |
| 3.6 Temporal interaction with the energy system | Load-shifting potential across planned stock variants, subject to available temporal outputs |
| 4 Discussion | Feasibility, balance methods, scalability, system integration, limitations |
| 5 Conclusions | Answers to RQ1–3 |

Use the supplied DOCX for the full manuscript text and detailed placeholders. If it is unavailable in the checkout, use this outline as a fallback and flag the missing source rather than inventing its text.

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
    _discussion.qmd
    _conclusions.qmd
  _preview/                            # local HTML preview, ignored by Git
```

Keep the saved research outputs in place. Add `results/figures/` and `results/tables/` here when the first manuscript-specific exports are ready. Quarto renders the current draft with numbered TODOs for the eight planned figures and the missing simulation matrix.

## 3. Everyday workflow and handoff

The analysis author works in the existing Jupyter notebooks. The writing author works in Quarto, using the notebooks' Markdown explanations and exported results as scientific sources. Both can use AI agents in their respective environments. A colleague does not need to use Quarto to contribute scientific content.

1. Agree on the result/question in the mapping below.
2. The analysis author computes the result and documents method, assumptions and interpretation in the existing notebook. Give the relevant section a stable descriptive heading.
3. Export publication-ready plots and numerical tables (including underlying figure data where practical) to the agreed stable paths. Reuse existing exports if suitable; do not copy by hand if a reproducible reference suffices.
4. Update the mapping with source, filters/units and status, then commit or share the changes via the normal repository workflow. The analysis author flags scientific uncertainties and changed results.
5. The writing author reads the notebook and data, integrates results with automatic cross-references, and verifies all numerical statements. If anything is missing, request it or mark TODO rather than guessing.
6. The analysis author reviews the resulting interpretation and figures/tables; the writing author renders the manuscript. Repeat as needed.

### Example of a notebook export

Reuse the notebook's resolved `REPO` path and export from the existing result objects. In the analysis notebook, `AUSGABE` already points to the shared consolidation exports. For a paper-specific figure and its source table, use the same Matplotlib and pandas methods as §6 of the analysis. Run the following only after reviewing the data and figure. Here `fig` and `df_summary` stand for the reviewed outputs.

```python
paper_results = REPO / "publications" / "ped-building-stock" / "results"
figures = paper_results / "figures"
tables = paper_results / "tables"
figures.mkdir(parents=True, exist_ok=True)
tables.mkdir(parents=True, exist_ok=True)

fig.savefig(figures / "energy_balances_by_archetype.png", dpi=300, bbox_inches="tight")
df_summary.to_csv(tables / "energy_balances_by_archetype.csv", index=False, encoding="utf-8-sig")
```

Use descriptive filenames, English axis labels, explicit units and documented CSV columns. The manuscript can use the existing machine-readable outputs directly when their scope matches the paper.

### Example of manuscript integration

```markdown
The annual electricity and primary energy balances are compared in
@fig-energy-balances-by-archetype.

![Annual energy balances by building archetype.](results/figures/energy_balances_by_archetype.png){#fig-energy-balances-by-archetype}
```

Replace the matching TODO block when the result is available and retain its existing identifier. Paths resolve from `manuscript.qmd`. Use a native Markdown table for short reviewed summaries, and retain the CSV as the numerical source.

## 4. Result handoff register

### Active data and notebook entry points

The active stock pair is **`Bestand_2024_v5red`** and **`Transition_2040_v5_HighDH`**. V5 is the simulation version; both states retain the V4.2 stock weights and target distributions. The paper scripts take the pair from `scripts/stock_inputs.py` and the Parquet path from the model's `config/projekt.json`. The configured [V5 Parquet](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/data/simulation/scenarios_v5.parquet) has 43,200 rows with distinct `scenario_name` values and reports `tool_version=1.13.1_dev` and `input_version_number=9`. The paper's eligible denominator still depends on the agreed filters. The two stock snapshots and their inputs are kept under the [scenario results](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/results/szenarien/). The [provenance JSON](../../Berechnungen/gebaeudesektormodell/outputs/konsolidierung/herkunft.json) and [file manifest](../../Berechnungen/gebaeudesektormodell/outputs/konsolidierung/quellen.csv) record the current hashes and state IDs. The historical simulation log has a weaker path and size record. See [METHODENSTAND.md](../../Berechnungen/gebaeudesektormodell/METHODENSTAND.md).

| Notebook | Manuscript use |
|---|---|
| [Gebaeudesektormodell_Analyse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektormodell_Analyse.ipynb) (**Analysis** below) | Primary source for the active pair. §§1–6 link scenario weights, simulation indicators and control totals. §§7–9 cover national comparisons and energy carriers, §10 stock flows, §11 criterion-specific contributions, §12 provenance and §13 the stock-mapping figure (Fig. 3). |
| [Internes_Kalibrierungsdashboard.ipynb](../../Berechnungen/gebaeudesektormodell/Internes_Kalibrierungsdashboard.ipynb) | Internal visual check for §§3.4–3.5. “Nationaler Vergleich und Beiträge” reads the saved results. “Separate GFZ-Zielbewertung” is a contextual sensitivity to keep outside the core PED criterion. |
| [00_Start.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/00_Start.ipynb) and [01_Szenario.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/01_Szenario.ipynb) | §§2.1–2.6. “Projektprüfung”, “Eingaben”, “Zustand bilden und Bilanzkontrollen”, “Eigenschaften und Energie” and “Gespeichertes Ergebnis laden” document the configuration, stock formation and validation workflow. |
| [02_Szenarienvergleich.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/02_Szenarienvergleich.ipynb) | §§2.6, 3.4–3.5. “Vergleichbarkeit je Kennwert”, “Referenzvergleich” and “Paarvergleich” document multi-state comparison. Its saved `V4_Vergleich` selector includes historical variants. Use the Analysis exports for the active pair and verify boundaries before selecting any sensitivity case. |
| [03_Flaechenstroeme.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/03_Flaechenstroeme.ipynb) | §§2.6, 3.4 and 4.3. “Flüsse laden oder rekonstruieren”, “Flüsse, Matrizen und Sankey” and “Maßnahmenraten und Maßnahmenkombinationen” document a feasible transition between fixed states. Rates use initial NFA over 16 years. |
| [04_Szenariolauf.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/04_Szenariolauf.ipynb) | §2.6. The saved batch reads the scenario table in `config/szenarien.xlsx` and records the active Transition state and checks. The saved settings for 03 and 04 can start calculations. The paper uses their saved results. |
| [allokation.ipynb](../../Berechnungen/sektorenmodell/allokation.ipynb) | §§2.7 and 3.5. “Quellbilanz vor Allokation” and “Modellannahmen” distinguish the UBA source balance from the allocation case, which includes private motorised transport. Use the source benchmarks and the building-only boundary for the core comparison. |

### Existing outputs and publication exports

In the table, `outputs/konsolidierung/` is the [current research export directory](../../Berechnungen/gebaeudesektormodell/outputs/konsolidierung/). New filenames under `results/` are publication handoff paths relative to this README. **Draft** indicates a saved source or partly supported result. **TODO** indicates that the specific result or evidence is still needed. All results require author review.

| Paper section | Existing result and source | Publication handoff | Status |
|---|---|---|---|
| 2.1–2.3, Figs. 1–2, Tables 1–2 | Analysis §§1–3, 12; [Gebaeudepool_Analyse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Analyse.ipynb) §§2–8 (weather and PV series from `data/simulation/ka_PEQ_Nachweistool_DEV.xlsb`, sheets `Wetter` and `PV-Import`; dataset summaries from the V4 Parquet; the heating-demand comparison moved to [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §§6–7, see 3.1); 00 “Projektprüfung”; 01 “Eingaben”. V4 Parquet and [typology catalogue](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/data/referenz/typologien_43200.csv) cover geometry, quality, heat supply, PV, flex, weather and mass. | `results/figures/modelling_framework.svg` (Fig. 1) shows the three scales and their links; it is a schematic generated by `scripts/modelling_framework.py` (no data input). Fig. 2: `results/figures/simulation_weather_pv.png` and `.svg` with source data `results/tables/simulation_weather_pv_summary.csv` (annual weather indicators for Innsbruck 2020 and Wien 2020, Meteonorm 8; PV profile `Dach Ost-West 15° (Wien, 1130 kWh/kWp)`, 5.0 m²/kWp), exported by Gebaeudepool_Analyse §8 (formerly §9). §2.3 keeps only the method of the heating-demand comparison; results and figure are in 3.1. Export `results/tables/archetypes.csv` with areas, storeys and use shares, plus `results/tables/scenario_matrix.csv` with factor levels, units, exclusions and eligible counts. Confirm demand algorithms, validation and the simulation's PEXL commit. | Draft |
| 2.4 | Analysis §§3–5, 11. Annual building electricity demand is `EUI_el_total − EUIev_el`, annual PV is `PV_total`, and the positive electricity criterion is `Stromsaldo > 0` with saldo defined as PV minus demand. The conventional annual primary energy balance is `PEI_saldo_project`. Values are specific to NFA before scaling. The existing contextual target criterion uses `PEI_balance ≥ 0`. | Verified against the PEXL 1.13.1_dev schema and all 43,200 V4 output rows: import components, PV feed-in credit, zero mobility terms and strict positive threshold (§2.4.2). The district-heat ratios reported there are effective annual values. | Draft |
| 2.5–2.6, Fig. 2, Table 4 | Analysis §§1–4, 9–10 and 12; 01 “Zustand bilden und Bilanzkontrollen”; 03 §§1–8; 04 scenario table. Table 4 draws on each active state's `laufprotokoll.json` for floor area and heat-supply targets, `flaechenmix.csv` for envelope and PV shares, `Kennwerte.csv` for the flexibility mix, `anwendungen_vergleich.csv` for user electricity intensity and `massnahmenraten.csv` for the reconstructed rates. Weights use NGF/NFA, with BGF/GFA = 1.25 × NFA in the delivered stock. | Table 4 records the saved values. Installed PV capacity, module area and storage capacity and operation remain TODO. Add `results/figures/stock_mapping.png` showing statistical classes, configuration keys and state-specific weights. | Draft |
| 2.6, Fig. 3 | First two charts in [Nationales Zielszenario 2040](../../Kapitel/03-zielszenario.qmd#stromerzeugung-und-strombedarf). Source data are [generation](../../Daten/sektorenmodell/stromerzeugung_2040.csv) and [demand](../../Daten/sektorenmodell/strombedarf_2040.csv), both in PJ/a of electricity in 2040 for Transition and the 2023 and 2025 WEM/WAM releases. | [Paired chart](results/figures/electricity_generation_and_demand_2040.png) generated from the existing CSVs. The plotted series match both original chart exports. The stacks preserve the reported components. Diamonds retain the published totals, and the lower panel retains the source sign for net trade. | Draft |
| 3.1, @fig-energy-demand-and-pv, @fig-heating-plausibility | [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §§2–7 on the full V5 Parquet (43,200 configurations, equal weight, no stock weighting). Fields `UED_heating`, `EUI_el_total − EUIev_el` (electricity excluding mobility, as in 2.4; `EUIev_el` is 0 in V4) and `PV_total` in kWh/(m² NFA·a); envelope groups unrefurbished, 10, 20 and 30 cm (WD1–WD3); ten supply presets with GSHP free cooling separated by cooling system. Main effects (eta²) per factor. Heating-demand comparison (moved from Gebaeudepool_Analyse §8): unrefurbished classes against `data/referenz/heizwaermebedarf_referenz.csv` (draft NGRP May 2025, Table 53; AEA TABULA/EPISCOPE 2014, Tables 2–5), WD1–WD3 against `data/referenz/oib_rl6_hwb_anforderungen.csv`: OIB RL 6, September 2025 edition, Sections 4.4.1–4.4.2 [@oib2025rl6]; major renovation 14 × (1 + 2.8/ℓc) and 20 × (1 + 2.5/ℓc), new construction 9 × (1 + 3.0/ℓc), 8 × (1 + 3.0/ℓc) from 2030 and 13 × (1 + 3.0/ℓc); line values per geometry calculated by the authors with ℓc = conditioned gross volume / thermal envelope area (12.12.2026); reference area conditioned GFA, so the model is converted to GFA with NFA/GFA = 0.8. §7 back-calculates ℓc from each line as a consistency check (0.97–3.8 m). Logic in `modell/gebaeudepool.py`, tests in `tests/test_gebaeudepool.py`. | §11 exports `results/figures/energy_demand_and_pv.png/.svg` with `results/tables/energy_demand_and_pv_summary.csv` (n, median, 5th/95th percentile, min, max per indicator and envelope, supply, PV coverage, geometry) and `results/tables/energy_performance_drivers_summary.csv` (eta²); and `results/figures/heating_demand_plausibility.png/.svg` with `results/tables/heating_demand_plausibility_summary.csv` (previous 60 rows unchanged, plus 30 WD rows and OIB columns). Text values in 3.1 come from a sandbox run of the notebook on the same Parquet (SHA-256 2B117787…); local export pending, then check the 3.1 numbers against the exported CSVs. | Draft |
| 3.2, @fig-energy-balances-by-archetype | [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §8 on the full V5 Parquet (equal weight). `strom_saldo` = `PV_total − (EUI_el_total − EUIev_el)`, `pe_saldo` = `PEI_saldo_project` (conventional PE balance, 2.4.2); criterion met for a strictly positive unrounded balance; four joint categories. NFA-weighted stock shares remain in 3.4 (Analysis §§3, 5 and 11, `typenflaechen.parquet`, `peq_beitrag.csv`). | §11 exports `results/figures/energy_balances_by_archetype.png/.svg` and `results/tables/energy_balances_by_archetype_summary.csv` (counts and shares of the four categories, share per criterion and median, 5th and 95th percentile of both balances, overall and per factor level). Text values from the sandbox run; local export pending. | Draft |
| 3.3, @tbl-paired-effects, @fig-positive-energy-determinants | [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) §9. Matched pairs differ in one factor only; all other factors (geometry, envelope preset, supply preset, PV coverage, operating mode, climate, thermal mass) are held constant. “Unrefurbished → 10 cm” pairs each of the six unrefurbished presets with WD1; heat-supply changes use gas as reference, plus air-to-water → ground-source heat pump. Minimum PV coverage per combination of the other factors (10,800), with a monotonicity check. Battery storage is not varied in V4 (`Batt_is_used` false throughout). | §11 exports `results/figures/positive_energy_determinants.png/.svg` with `results/tables/positive_energy_determinants_summary.csv` (pairs, median and 5th/95th percentile of both balance changes, shares gaining or losing each criterion; source of @tbl-paired-effects), `results/tables/positive_energy_shares_summary.csv` (heatmap values) and `results/tables/pv_minimum_coverage_summary.csv`. Text values from the sandbox run; local export pending. | Draft |
| 3.4, Fig. 7 | Analysis §§2, 9–11 and 03 §§6–8. `flaechenmix.csv` covers the active pair in m² NFA, `energietraeger_vergleich.csv` gives demand by carrier, and `massnahmenraten.csv` gives reconstruction-based rates. | Reuse the CSVs and export `results/figures/stock_transformation.png` for the two states. Add weighted conventional criterion shares from §3.2 after review. | Draft |
| 2.7, 3.5, Fig. 8 | Analysis §§3–4, 7–9 and 11. §2.7 takes the published 2040 benchmarks in PJ/a from `fundstellen.csv`. `szenarienvergleich.csv` gives the same references in TWh/a and the saved building-demand substitution. The separate allocation with private motorised transport is recorded in `strombilanz_national.csv` in PJ/a. Use `szenariosummen.csv` (including `PEI_saldo_project_kWh_a`), `energietraeger_vergleich.csv` and `anwendungen_vergleich.csv` for the stock results. | Export `results/figures/stock_energy_balances.png` with matched annual boundaries and the conventional PE series. The scenario comparison chart uses the contextual PE metric. Confirm the building-only national PV split, align the building-sector demand definitions across the 2040 projections, including ambient heat, district heating and biomass, and identify any comparable national PE benchmark. | Draft |
| 3.6, Fig. 9 | Analysis §§3, 6 and 9 and the V5 Parquet supply annual quantities. The inspected V5 schema has no hourly time axis or profile arrays, and the active stock exports have no stock-level hourly series. | Planned comparison using the new flexible types and stock variants. Verify the temporal resolution and matched operating references before selecting metrics. Export `results/figures/temporal_energy_interaction.png` with `results/tables/temporal_energy_interaction.csv` or a durable data reference. Record calendar, weather, sampling, scenario coverage, NFA weights and units. Report summed local imports/exports separately from the stock-wide residual load and check against annual totals. | TODO |
| Abstract, 4–5 | Discussion and conclusions depend on the verified result rows above. | Confirm literature, validation and scenario comparability. Use quantified results only after author review. Describe configuration potential, stock-level outcomes and spatial PED implementation at their respective scales. | TODO |

## 5. Editing and rendering

After each requested paper revision, render the publication profile, publish the verified HTML to GitHub Pages and check the changed content at its public URL, unless the author explicitly requests a local draft.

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

The initial standalone build passed with Quarto 1.10.19. The HTML had local assets, native MathML and working internal links. The initial ten-page DOCX was checked against the source text in Microsoft Word.

The GitHub origin is public. Review unpublished manuscript content, simulation inputs and licences before any external sharing. The preview directory is local and Git-ignored. For the AI disclosure record, Codex converted the supplied manuscript, established the Quarto project and drafted the notebook-to-manuscript register from existing files. Perplexity Computer (11.12.2026) added Analysis §13, exported the stock-mapping figure and tables and drafted the §2.5 stock-mapping text. It also added the model notebook `analysen/Gebaeudepool_Analyse.ipynb` with the module `modell/gebaeudepool.py`, exported Fig. 2, drafted the §2.3 simulation text, updated §2.2 and Table 2, and redrew Fig. 1 with `scripts/modelling_framework.py`. It further drafted the §2.6 scenario framework text, the stock-balance and measure-rate equations and Table 5 from the flow-reconstruction configuration. It also drafted the §2.6 comparison with the national Transition projection from author-supplied keywords and the §2.3 revisions, and added the heating-demand plausibility check (Gebaeudepool_Analyse §8, `gebaeudepool.hwb_*`, reference table and tests) with its §2.3 method paragraph. On 12.12.2026 it added [Gebaeudepool_Ergebnisse.ipynb](../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/analysen/Gebaeudepool_Ergebnisse.ipynb) with the 3.1 indicators, the main-effect analysis, the OIB RL 6 comparison of WD1–WD3 and the reference table `oib_rl6_hwb_anforderungen.csv` from author-supplied values, moved the heating-demand comparison out of Gebaeudepool_Analyse, drafted the 3.1 text and moved the comparison results from §2.3 to 3.1. It then updated the OIB table to the author-recalculated lines with the formulas from OIB RL 6 (September 2025), added the bibliography entry `oib2025rl6`, extended the notebook with the 3.2 balance categories and the 3.3 matched comparisons and minimum PV coverage, and drafted the 3.2 and 3.3 text, @tbl-paired-effects and both figures. The authors are responsible for reviewing the paper's citations, claims and interpretation.

## 6. Reproducibility / FAIR at submission

Development remains within the existing research repository. At submission or publication, fix a reproducible research snapshot and prepare a DOI-backed archive (for example Zenodo), subject to approval and licensing. A DOI is not a substitute for reproducibility.

Record: exact repository revision and PEXL version, Parquet dataset versions and stable references or checksums, scenario assumptions and stock weights, notebook execution order and software versions, source-to-output mapping, and the generated publication figures/tables. Document access conditions, licences and data dictionary/units. If large or restricted data cannot be archived, provide durable references, access procedures and clearly describe what cannot be reproduced without them. Aim to reproduce figures and tables from the archived simulation inputs; describe the upstream simulation process and its own dependencies separately. Preserve the final manuscript source and relevant references. Archive only the approved publication snapshot, not unrelated private project material.

## 7. Initial implementation record

The checklist records the publication setup. The outstanding analyses are listed in §4.

- [x] Inspect the repository, notebook sources and saved outputs, path conventions, Quarto profiles and repository visibility.
- [x] Establish the publication project in the supplied directory and convert the complete Word draft into Quarto chapters.
- [x] Configure HTML and DOCX rendering with the shared bibliography and numbered placeholders.
- [x] Map the notebooks and saved results to the manuscript, record outstanding exports and adapt the example to the existing export methods.
- [x] Keep generated previews local and document repository visibility and access considerations.
- [x] Verify the rendered content, Word tables and equations, citation, cross-references and assets.
- [x] Document the render commands, scope and remaining scientific work.

**Acceptance criteria:** a usable English manuscript draft, a documented minimal handoff interface, a mapping to the existing research environment, a verified render or explicit render blocker, and no unnecessary changes to the existing research structure.

### Reproducing the 2040 stock sensitivities

The input rows in the consolidated model's `config/szenarien.xlsx` are `Paper_2040_Effizienz`, `Paper_2040_Fernwaerme` and `Paper_2040_Elektrifizierung`. Select these three IDs in notebook `04_Szenariolauf.ipynb` and use full energy evaluation (`MODUS = "Voll"`, `AUSFUEHREN = True`, `ERSETZEN = False` for fresh outputs). Notebook 03 supplies the reference reconstruction for `Bestand_2024_v4_2red__Transition_2040_v4_2_HighDH`. The efficiency inputs take floor areas and envelope shares from `Transition_2040_v4_1_redBGF_SanMax_HighDH` and use the current V4.2 base and reference PV and heat supply shares. The heating cases vary only the heat supply targets. These assumptions are analyst-defined sensitivities.

Run `python scripts/stock_sensitivities.py` from the paper directory after the reconstructions. The [comparison table](results/tables/stock_sensitivities_2040.csv) links each stock to its state ID. Sources are the scenario register, saved scenario indicators and weights, reconstructed measure areas, and the V5 primary energy indicator. Construction, demolition and changes in existing buildings cover 2024–2040. Annual energy quantities describe the 2040 stock. The separate planned experiment on flexible operation remains open.

## 8. Editorial tasks for the next manuscript revision

Defer the text reductions and any transfer to supplementary material until the results, figures and discussion are agreed. These tasks follow the review of the published draft. Word counts are approximate and include tables, captions and drafting notes. Aim for a net reduction of about one quarter of the main text while allowing room for interpretation.

### First priority — settle the scope and interpret the scenarios

- [ ] **Decide the scope of the flexibility claim** (§§1, 2.7, 3.6 and abstract). The recommended revision focuses the research question on annual outcomes and gives hourly load shifting one sentence under future work. If flexibility remains a research question, specify matched operating cases and supply time-resolved evidence before drawing conclusions about peaks or shifted load.
- [ ] **Explain the heating trade-off** (§§3.5 and 4). At equal stock area, envelope targets and biomass share, the heat-pump case uses 7.8 TWh/year less final energy and 3.3 TWh/year more electricity than the district-heating case. Explain why this brings the annual PV balance close to zero.
- [ ] **Qualify the efficiency finding** (§§3.5 and 4). Attribute the 19.9 TWh/year reduction relative to the main case to the combined change in stock size and envelope quality. Separate estimates for the two contributions would require additional controlled cases.

### Second priority — shorten the text and strengthen the discussion

- [ ] **Reduce Methods** (§§2.1–2.7) from about 6,800 to 3,500–4,000 words. Start with §§2.5–2.6. Retain the stock-weighting rule, transition constraints, scenario assumptions and balance definitions. Move detailed stock mappings, class parameters and national benchmark reconciliation to the supplement.
- [ ] **Cut 600–900 words from the archetype results** (§§3.1–3.3, currently about 2,400 words). Start §3.1 with the first finding. Remove previews of the analysis and prose that repeats figure values. Keep the denominators explicit for configuration counts and floor-area-weighted shares.
- [ ] **Preserve the stock and scenario results** (§§3.4–3.5) and keep the short introduction. Review the planned figures against the two scenario tables. Keep a figure only where it reveals an additional pattern.
- [ ] **Rewrite the Discussion around three questions** (§4). How does stock weighting change the interpretation? Why do the electricity and primary energy criteria diverge? What do the heating pathways imply? Retain the §4.3 example of a high-surplus configuration contributing only 0.034 TWh nationally. Replace the six drafting prompts with interpretation and relevant literature.
- [ ] **Reduce Conclusions to one paragraph** (§5). State the stock-level finding, the scenario trade-off and the temporal limit of the evidence. Remove numerical detail already carried by the results tables.

### Before submission — check evidence and complete the publication record

- [ ] Explain which heating-demand outputs the existing plausibility check supports and which uncertainties remain when interpreting national savings (§§2.3 and 4).
- [ ] Resolve outstanding source references, figure placeholders and drafting notes. Complete the data and code availability statement, licensing, author contributions, funding and conflict-of-interest declarations using the reproducibility record in §6.
- [ ] Render the revised manuscript. Compare section lengths with the review baseline, check figure and table references after moving material, and verify that the abstract and conclusions match the agreed scope and reported results.

### Reproducing the heat-pump operating comparison

Run `python scripts/heavy_newbuild_hp_flex.py` from the paper folder after reconstructing the main 2024–2040 pair in notebook 03. The script joins positive heavy heat-pump rows in the pair’s `Neubau.csv` to the operating pairs of the configured Parquet. The [annual comparison](results/tables/heavy_newbuild_hp_flex.csv) provides the data for §3.6, including the participation denominator, transferred area and annual heating and cooling indicators. Section 3.6 uses the combined V5 operating mode. The superseded V4 script and table are kept in `results/_sicherung/2026-12-16_v5_skripte/` and `results/tables/heavy_newbuild_hp_flex_v4.csv`. A separate heating-only test and a coincident hourly grid assessment remain open.

### Scenario comparison figures in §§3.4–3.5

Run `python scripts/stock_scenario_figures.py` from the paper folder to regenerate the SVG and PNG exports. The [energy comparison](results/figures/stock_energy_balances.svg) uses the national rows of the analysis notebook’s `outputs/konsolidierung/szenarienvergleich.csv` and the [four stock cases](results/tables/stock_sensitivities_2040.csv). National PV includes ground-mounted installations and is omitted from the building PV panel. The [area comparison](results/figures/stock_transformation.svg) uses the same stock-case export, drawing on the 2024–2040 construction inputs and reconstructed measure areas from notebook 03. Both figures retain the main Transition case as the model reference.
`python scripts/heat_pump_flex_figure.py` generates the §3.6 electricity-change figure from `heavy_newbuild_hp_flex.csv` by subtracting the unrounded 0% reference for each end use.

### Wind-signal imports, geometry contributions and crossed efficiency cases

Run `python scripts/wind_grid_and_geometry.py` after the reference flow reconstruction. The wind tables give kWh/(m² NFA·year) by operating type and GWh/year for the full stock; percentage columns use annual grid imports as denominator. The geometry export sums positive and negative area-weighted balances separately. Run `python scripts/crossed_stock_cases.py` for the two mixed area/envelope cases with notebook 04’s model, or use `--export-only` for saved results. Its CSV retains the feasibility status of every cell.

## 9. Remaining tasks before submission

- [ ] **Confirm the scope of the flexibility claim.** Align research question 3, abstract and discussion with the measured annual grid-import channels. Explain that non-participants can consume during wind peaks. Quantifying shifted electricity, rebound or coincident peak relief requires aligned hourly controls and loads. Other control signals and a heating-only run remain outside the current stock experiment.
- [ ] **Finish the evidence trail for §§2.3–2.6.** Identify the archived PEXL build and development references, exact STATcube extraction, renovation-plan source and AEA heating-share denominator. Document the translation from a 2050 heat-demand potential to the assumed 2040 district-heating floor-area share and the rationale for heat-pump and biomass targets. Fill or remove the empty PV capacity and module-area row.
- [ ] **Reconcile the national comparisons.** Document building coverage, ambient heat and carrier boundaries for each UBA comparison. Keep national PV and building PV explicitly labelled.
- [x] **Complete the discussion using the delivered results.** Interpret the two crossed efficiency cases and their interaction, geometry-specific surplus and deficit, and signal-attributed imports. Discuss the limits of standard occupancy, heating-demand validation, stock weighting and transfer to real districts.
- [ ] **Final editorial pass after results sign-off.** Implement the deferred reductions in §8, remove drafting prompts, review the combined figure/table count and select supplementary items.
- [ ] **Complete the author and reproducibility declarations.** Confirm authorship, contributions, funding, conflicts, AI disclosure and data licences. Record the final source revision, V4 checksum, executable versions and a tested clean-checkout reproduction sequence for notebooks 03/04 and the paper scripts. Re-render and check citations, graphics and downloadable tables before submission.

The committed reference-pair `Neubau.csv` supplies the exact eligible areas used in the published flexible-operation comparison. Full solver outputs for the additional cases can be regenerated with the notebook and script instructions above.

### Discussion review and outstanding author decisions

- [ ] **Check the literature comparison (§§4.1–4.3).** Identify a published Austrian or European stock study with comparable annual balance boundaries and denominators if a numerical comparison is added. Document differences in PV coverage, district geometry and primary energy factors.
- [ ] **Sign off on stock assumptions (§§4.4–4.5).** Review non-residential heating shares, the construction/demolition package, feasible renovation rates and the proxy linking heavy thermal mass to participation. Keep the four operating cases explicitly conditional on uptake.
- [ ] **Check the accounting interpretation (§§4.2 and 4.4).** Confirm the V4 primary energy factor for signal imports and the distinction between flexible load, minimum load in signal windows and measured load displacement in the final abstract and research questions.
- [ ] **Agree the limits of validation (§4.5).** Decide whether a comparable metered dataset can support a further check. If none is available, retain the typological plausibility comparison and its limits.
- [ ] **Optional follow-up only.** A heating-only variant requires a matched export. A peak or recovery claim requires coincident event data. Other signals would require separate evidence before quoting stock-wide percentages.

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

The saved matrix uses V4. For a full rebuild use a matching library, stock states, pathway tables and flexibility export before running `python scripts/matrix_runs.py` and `python scripts/matrix_report.py`. Do not reuse the V4 run cache for a new library. For analysis of saved results, start with the notebook in §10. Quarto uses the saved figures and tables.

### Submission checks after scenario integration

- [ ] Verify source coverage and sector boundaries across the five national benchmarks. Record evidence for any translation from heat-demand shares to floor-area shares.
- [ ] Complete the STATcube extraction reference, PEXL version and citations, mapping coefficients and the heating-share denominator.
- [x] Screen conditional open-land PV requirements against Austrian site scenarios. A single design gives equivalent hectares only. See §10.
- [ ] Supply authors, affiliations, contributions, funding, acknowledgements and competing interests. Confirm licences, dataset access and archival identifiers before submission.
- [ ] For any future hourly flexibility analysis, document comfort limits and export aligned baseline, event and recovery profiles.

### Editorial review priorities

1. **Align title and unit of inference.** Name Austria and the floor-area-weighted building stock in the title. In the abstract, distinguish the share of floor area with an annual surplus from district performance. The analysis does not delineate districts or simulate exchange between neighbours.
2. **Make the national comparison auditable.** Show the gross building electricity and national PV boundaries alongside each benchmark. Explain the 6.5–9.7 TWh/year demand gap against Transition 2040, distinguishing differences that can be quantified from unresolved coverage differences. Treat residual PV as conditional on each projection. Keep land area as a discussion question.
3. **Deferred to the stock-model colleague.** An independent 2024 comparison is outside this revision. Record data coverage and calibration overlap if resumed.
4. **Qualify the sensitivity ranking.** State the size of each parameter change next to its effect. V1 to V2 changes four carrier shares together. The ranking applies to the chosen ranges, and the 21 core cases are part of the 144. Show the core and extended cases in one scenario guide alongside the other families and their denominators.
5. **Tighten after the results are settled.** Rebuild the abstract around the stock-weighting result and one matched sensitivity. Compress overlapping national comparisons in §§3.5 and 3.7. Retain the matrix contrast figure for attribution and let the benchmark table carry exact values. Keep all scenario outputs accessible.
6. **Keep the flexibility claim measurable.** Put the eligible-area and sector-import denominators alongside the flexibility result. Distinguish annual demand change, imports attributed to signal windows and measured load displacement. The last requires matched hourly profiles.
- Section 3.5 space-heating panel and source table: `scripts/space_heat_changes.py` reads the four notebook 04 stock exports (`Kennwerte.csv`, overall annual space-heating final energy and its electricity component). Period and boundary are common to all four cases.


## 10. Annual national comparison and editorial budget

Run [02_national_comparison](notebooks/02_national_comparison.ipynb) from top to bottom with Python, pandas, NumPy and Matplotlib. The notebook calls [benchmarks.py](scripts/benchmarks.py). It reads the saved ledger and annual V4 exports without running the stock model. Then run `quarto render manuscript.qmd --to html`. Recheck numbers in the Quarto source after changing any input. The report script no longer overwrites manuscript text.

| Notebook section | Output under results/ | Review check |
|---|---|---|
| 1 | tables/matrix_end_uses.csv | Five end uses sum to gross electricity for every matrix case. |
| 2 | tables/national_comparison.csv, tables/national_screen.csv | 194 labelled cases × 5 references. Only 144 factorial cases enter screen counts. The 21 core rows are included. Count conditions separately and jointly. |
| 3–4 | tables/pv_site_balance.csv.gz | 970 pairs × 6 site assumptions from [inputs](inputs/pv_sites.csv). Check both directions of the balance and retain negative residuals. |
| 5 | figures/electricity_pathways.svg, figures/pv_site_balance.svg | Matrix plus named pathways, then matched NGRP/A020/U06/S55/V1 cases. |

**Units and signs.** All energy fields in TWh/year. Fractions use 0–1. Model minus projection for demand and final energy. Final energy is available for the matrix, four pathways and two contrasts. Missing values are intentional. The alternative columns test WEM 2025 Table 19 and Transition Table 10. National substitution changes demand only. In the site export, positive gap means unmet generation. The plotted Δ has the opposite sign (output minus projection). Ground margin is assumed minus required open-land generation. S1–S3 omit unlabelled floating additions and existing non-building PV. The inverse calculation is stored in each row, not counted as another scenario. Site MWp and hectares use one Austrian landfill installation.

**Evidence still needed.** Recover the unrounded FHTW worksheet and surviving non-building share of 2023 PV. Obtain a public reference or clearance for the statement. Check household/service end-use coverage and ambient heat before interpreting final energy differences as savings. Check assumed PV capacity and roof area against the building potential. The site cases are independent of the national projections.

**Word budget.** Target 10,500 including abstract, main captions and data note. Allow 250 abstract, 700 introduction, 3,500 methods, 3,800 results, 1,800 discussion, 350 conclusions and 100 data note. Retain the detailed scenario design, mapping, source differences and site accounting in the separate submission supplement. The local review HTML combines both parts. The 12,000-word check applies to the article when separated. AI assistance covered the comparison module, notebook, figure and text revisions. Author verification remains pending.

### Review calculations after the V4 checkpoint

Use notebook 02 §§6–9 on the V4 comparison branch. These are exploratory checks. They do not update the simulation, the national projections or the manuscript. A local checkout needs the 144 saved matrix distributions, the four pathway distributions and the two precision retries where applicable. These large working files are outside the paper export. Fetch the commit cca55ea from the project repository for the V5/V6 comparison. The first five sections work independently of these additional inputs.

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

### Geometry sensitivity for discussion

Run notebook 02 §13 with the import cell, the same saved allocations as §12 and its exported thresholds. [Strategy results](results/tables/geometry_priority.csv) cover 48 stock sets, six demand conditions, two libraries and nine priority rules. The eight geometry columns report the percentage of each geometry’s NFA equipped at balance. The fixed-area balance is a separate calculation with the uniform equipped share held constant. [Marginal output](results/tables/geometry_margins.csv) is per additional square metre of NFA in configurations with PV. [Figure](results/figures/geometry_priority.svg) uses the V6 30 TWh case. Priority tests change only the mixture of the 25% and 55% endpoint allocations within each geometry. They preserve all non-PV configuration totals but do not constrain installed capacity, cost or retrofit feasibility. The minimum and maximum are conditional linear bounds.

### Physical PV check for discussion

Notebook 02 §14 uses the imports, the §13 export, the V4 endpoint distributions and V4/V6 simulation fields. [Physical totals](results/tables/geometry_capacity.csv) derive GWp and km² from PV_kWp and PV_module_area divided by the simulated NFA_total, then weighted by stock NFA. Each set holds both quantities constant across nine strategies. The common profile gives 1,128.318 kWh/kWp before the 0.9 factor and 1,015.4865 kWh/kWp in the stock outputs. All systems use 5 m²/kWp. Module area is distinct from site area.

Annual surpluses and deficits are sums of signed configuration balances separated by sign. Only the original noFlex profiles support direct consumption and exports. The corresponding fields are blank for adjusted loads. Paired differences are computed before taking medians. Equal annual generation here follows from a shared PV profile. It does not imply equal real-world yields across locations or a change in aggregate hourly residual load at fixed generation and demand.


### Integration review at the V5/V7 handover

The current working text combines V5 configuration and main stock results with the archived V4 sensitivities and the V6 fixed-weight checks. The V7 comparison is pending. Its two figure blocks are retained in a comment in the supplement until exported. Refresh the analysis inputs, configuration IDs, operating cases, notebook and narrative together for a new baseline. The merged report script selects the archived V4 operating table for the archived matrix.

V5 stock capacity totals use the two saved `Verteilung.csv` files for Bestand_2024_v5red and Transition_2040_v5_HighDH from cca55ea. Join Archetype to scenario_name in scenarios_v5.parquet and weight PV_kWp and PV_module_area by NGF_m2/NFA_total. The V5 library gives 8,509 positive configurations under both criteria, including 659 at 30% coverage and 4,536 at 90%. The joint criterion is strict. The 30% group includes 618 single-storey configurations.
