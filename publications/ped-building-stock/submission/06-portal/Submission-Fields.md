# Frontiers submission fields

## Title

From individual buildings to national energy targets — A reusable building archetype catalogue for Austria’s energy transition to 2040

## Running title

Building Stocks and Energy Targets

## Scope statement

How can cities tell which buildings contribute to an annual energy surplus when national projections report only totals? Studies of individual buildings describe what particular designs can achieve. National projections estimate how much energy the whole sector will need. Connecting these scales requires knowing how much floor area each design represents.

We link hourly simulations of 43,200 building configurations to the Austrian building stock. Planners can substitute local floor areas and recalculate annual electricity and primary energy balances without rerunning the simulations.

The order of calculation matters. In Main, our central 2040 stock scenario, configurations with an annual electricity surplus account for 43.2% of net floor area. Averaging the balances within each archetype before classifying it raises that estimate to 77.1%, even though the stock electricity balance stays the same.

This finding addresses the Research Topic’s focus on data quality and repeatable district assessments. It shows which information planners need to retain when combining building records. It also connects Positive Energy District targets to the Sustainable Energy Systems section’s interest in how local energy production and consumption add up across a country.

## Abstract

Introduction How much can buildings contribute to Austria’s energy efficiency and renewable electricity targets for 2040? Setting building performance requirements and Positive Energy District (PED) targets calls for estimates of how individual contributions add up across the national stock.

Methods We simulated 43,200 configurations of ten Austrian building archetypes at hourly resolution. A reusable catalogue links their annual electricity and primary energy balances to net floor area in the 2024 reference stock and four 2040 stock scenarios. We tested the order of classification and aggregation. A separate sensitivity analysis combined 48 stock profiles with three levels of photovoltaic (PV) uptake to give 144 sensitivity cases. Further tests varied the mapping of detached houses and the allocation of PV by height.

Results All four stock scenarios assumed ambitious PV deployment, with PV uptake of 55% by net floor area. With the same PV uptake, size distribution and specific yield, the larger floor area in Main raised annual generation to 41.25 TWh, compared with 37.47 TWh in Efficiency. All four scenarios produced annual electricity surpluses of 3.2–5.8 TWh and primary energy deficits. In the Main scenario, configurations with an electricity surplus accounted for 43.2% of floor area, compared with 29.7% for primary energy. Classifying whole archetypes by their mean balances changed these shares to 77.1% and 8.1%, respectively.

Discussion In the Main scenario, on-site PV alone would generate 99.7% of Austria’s projected PV output across all sites, while building electricity demand would exceed the Transition 2040 projection by 18%. The catalogue can be used to test targets for building cohorts, including Positive Energy District targets, against national energy objectives.

## Keywords

positive energy districts; building stock modelling; building archetypes; energy transition; primary energy balance; electricity balance; energy system integration; Austria

## Author contributions

SS developed the concept and the PEXL software and wrote the original manuscript. RD developed the model, carried out the simulations and analysed the archetype catalogue. RD also critically reviewed the manuscript and suggested revisions to the terminology, Table 3 and Figure 10. TZ provided scientific guidance, conducted quality assurance and reviewed the manuscript.

## Funding

The authors received no financial support for the research, authorship or publication of this article.

## Conflict of interest

The authors declare that the research was conducted in the absence of any commercial or financial relationships that could be construed as a potential conflict of interest.

## Acknowledgements

The authors used ChatGPT and Codex (OpenAI, models including Astra 6.3 and GPT-6) for assistance with code, documentation, figure preparation, annual sensitivity checks, terminology and consistency checks, literature screening, manuscript drafting and English editing. The authors take responsibility for the analysis and content of this article.

An earlier version of this manuscript was made publicly available for discussion on the PEQ-HIGRUBE project website (Schneider et al., 2026b).

## Data availability statement

Download the [**V7** catalogue and weights](https://raw.githubusercontent.com/simonschaluppe/peq-higrube/8395413857c2cd59bb4a2e762ff2c915535ab7ee/publications/ped-building-stock/results/tables/PED-catalogue-v7.zip) as a single ZIP archive. The [data dictionary](https://github.com/simonschaluppe/peq-higrube/blob/8395413857c2cd59bb4a2e762ff2c915535ab7ee/publications/ped-building-stock/inputs/catalogue-guide.md) describes the fields, units and conventions. After extraction, run `python read_catalogue.py` to reproduce both balances and surplus shares for the reference stock and the four stock scenarios using the Python standard library. The processed file includes the corrected primary energy balance and the original export value.

The [research repository at revision 9668473](https://github.com/simonschaluppe/peq-higrube/tree/9668473707682c058aabd07e2970ef62bea3b58e) provides the **V7** annual simulation results, stock weights, input assumptions and analyses used here, including the detached-house comparison. The [stock model directory](https://github.com/simonschaluppe/peq-higrube/tree/9668473707682c058aabd07e2970ef62bea3b58e/Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert) contains `data/simulation/scenarios_v7.parquet` and the scenario-specific weights in `results/szenarien`. Section S8 explains how to join them and apply the primary energy correction. The simulation catalogue uses PEXL 1.13.1_dev with input version 9. The reference stock and four **V7** stock scenarios use stock model 1.3.0-AP3. The 144 sensitivity cases and four controls use V4.2 area allocations.

The [original analysis directory](https://github.com/simonschaluppe/peq-higrube/tree/9668473707682c058aabd07e2970ef62bea3b58e/publications/ped-building-stock) provides the underlying stock comparisons. The [annual diagnostics](https://github.com/simonschaluppe/peq-higrube/blob/297338d2a7d2063f8a949fa96b8fa5ec23befd9e/publications/ped-building-stock/notebooks/02_national_comparison.ipynb) in Sections 9 and 10 use the archived tables and the released catalogue to reproduce the classification, PV allocation and reference demand comparisons. The [figure notebook](https://github.com/simonschaluppe/peq-higrube/blob/297338d2a7d2063f8a949fa96b8fa5ec23befd9e/publications/ped-building-stock/notebooks/03_paper_figures.ipynb) reproduces the publication graphics and the regression diagnostics from the archived data in Section 7. The analysis uses Python, pandas, NumPy, PyArrow, openpyxl and Matplotlib. Flow reconstruction uses SciPy HiGHS. The saved results support reweighting without new simulations. Recreating the hourly runs requires the original workbook and weather inputs. Third-party inputs remain subject to their respective licences.

## Dataset reference

Schneider, S., Drexel, R., and Zelger, T. (2026a). Austrian building archetype catalogue, version V7 [Dataset]. PEQ-HIGRUBE, GitHub. Available at: https://github.com/simonschaluppe/peq-higrube/blob/8395413857c2cd59bb4a2e762ff2c915535ab7ee/publications/ped-building-stock/results/tables/PED-catalogue-v7.zip (Accessed December 31, 2026).

## Preprint reference

Schneider, S., Drexel, R., and Zelger, T. (2026b). From individual buildings to national energy targets — A reusable building archetype catalogue for Austria’s energy transition to 2040. PEQ-HIGRUBE, GitHub [Preprint]. Available at: https://github.com/simonschaluppe/peq-higrube/blob/0955f641051ce40381eced8ee18193582462fe74/publications/ped-building-stock/manuscript.html (Accessed December 30, 2026).

## Figure 1

The two applications of the V7 catalogue use the same energy intensities per m² of NFA. The symbols identify the four stock scenarios in Table 2. National projections enter only at the comparison stage.

**Alternative text**

The 43,200 configurations supply energy intensities for two separate analyses. Four scenarios describe possible developments from 2024 to 2040. In the sensitivity analysis, 48 profiles combined with three PV uptake levels give 144 cases.

## Figure 2

From census use to envelope classes along the pathway to Main (Table 2). Band widths show net floor area on one scale. The first three columns describe the same 2024 reference stock. Numbers after archetypes give storeys. Year ranges denote original envelope presets and centimetres denote envelope packages. The last set of bands shows reconstructed changes to 2040, including new construction and demolition. Each band links adjacent categories. The reconstruction does not identify individual buildings through time.

**Alternative text**

Ten census uses map to eight archetypes with positive weights and eight envelope classes in 2024. The 30 cm class grows from 136.2 to 443.1 million square metres in 2040.

## Figure 3

Annual space heating demand by geometry, original construction period and envelope package per m² of conditioned gross floor area. The solid line and band give the V7 median and 5th–95th percentiles. The dashed line gives the V5 median for the same configurations. Diamonds show renovation-plan values and squares show TABULA estimates with their ranges. Warm and blue backgrounds distinguish residential and non-residential uses. Hatching connects the two OIB Guideline 6 compliance paths for major renovation (orange) and new construction from 2030 (teal). The short dashed segment shows the earlier new-build limit for path 1. Section S3 gives the formulae for each geometry. The icons are schematic. The names give use and storey count. Table S3 links them to the catalogue codes.

**Alternative text**

Ten panels compare heating demand for six original envelope classes and three improvement packages. The two detached-house archetypes differ most for the 1919–44 class.

## Figure 4

A catalogue comparison with fixed envelope, heat supply, operating mode, climate and thermal mass. (A) Annual electricity demand comprises user electricity and building services, including heating, cooling, hot water and ventilation. (B) On-site PV generation less gross electricity demand at three system sizes. Orange indicates a deficit, white marks zero and green indicates a surplus. The colour scale uses the inverse hyperbolic sine of the balance divided by 12 kWh/(m² NFA·year) to distinguish small deficits and surpluses. Each cell represents one configuration. Numbers after archetypes give storeys. Balances use unrounded values.

**Alternative text**

In the Vienna example two of ten archetypes have an electricity surplus at PV30, seven at PV70 and eight at PV90.

## Figure 5

How the choice of denominator changes the result. (A) Annual electricity and primary energy balances per m² NFA. Each row contains 4,320 equally weighted configurations. Heights count observations per bin, dots mark medians and vertical lines mark zero. Surplus frequencies count strictly positive balances as a percentage of configurations. (B) Electricity surplus share within each archetype, using its assigned NFA in the reference stock or the respective stock scenario. A dash indicates zero assigned NFA. Red and blue row bands distinguish residential and non-residential uses. Darker bands and the numbers after the labels indicate more storeys.

**Alternative text**

The single-storey detached archetype has 62.8% positive electricity balances and no assigned area. For four-storey multi-family buildings the electricity surplus frequency is 31.1% and the corresponding share of NFA in Main is 38.7%.

## Figure 6

Median change in the annual balance when one catalogue dimension changes. Values are the second configuration minus the first, per m² of net floor area. The panels use different scales. Positive values indicate a larger surplus or a smaller deficit. HP denotes heat pump. Squares identify envelope packages and PV sizes before and after each change. Green shading darkens as PV size increases. Original pools the six age classes. Section S7 reports the numbers of pairs and changes in surplus status.

**Alternative text**

Air-source heat pumps replacing gas reduce the median electricity balance by 50.9 and improve the primary energy balance by 91.1 kWh per square metre and year on their respective bases.

## Figure 7

Annual building electricity balance by archetype in the 2024 reference stock and Main. Bars sum the deficits and surpluses of individual configurations separately. Diamonds show their net contribution. The eight archetypes with positive weights have the same NFA shares in 2024 and in Main. Red and blue backgrounds distinguish residential and non-residential uses. Numbers after names count storeys.

**Alternative text**

The Main scenario combines 23.0 TWh of annual surpluses and 17.2 TWh of deficits. Both occur within the same building geometries.

## Figure 8

Austrian projections and stock scenarios in 2040. (A) G and D denote national generation and demand. Percentages refer to published totals. (B) PV covers all sites in the projections and on-site generation in the four stock scenarios (Table 2). Electricity demand and PV generation share a scale. Dashed lines mark the corresponding Transition 2040 values for the three indicators. Final energy excludes ambient heat in the model. (C) Net balances and shares of total NFA with a surplus. Primary energy is in TWh of primary energy per year.

**Alternative text**

Main uses 35.48 TWh of electricity against 30.00 TWh in Transition. Its on-site PV produces 41.25 TWh against 41.39 TWh projected across all sites. All four stock scenarios show an annual electricity surplus and a primary energy deficit.

## Figure 9

Two annual comparisons for Austria in 2040. (A) Open diamonds identify the four stock scenarios. Colour identifies PV uptake in the 144 sensitivity cases. Open squares and filled circles represent 960.1 and 998.3 million m² of NFA, respectively. Some cases overlap. Ranges give on-site generation minus gross building demand across 48 stock profiles at each uptake level. Dashed lines mark projected demand. (B) The same generation plus reported additions at other sites, compared with Transition. Paired bars show 960.1 and 998.3 million m² of NFA. The blue row identifies 40% uptake in both panels.

**Alternative text**

At 40% uptake every stock profile falls below the line of zero annual electricity balance. Even the Half additions raise generation above the national PV projection of 41.39 TWh per year for both area totals.

## Figure 10

Influence of detached-house geometry on electricity balances and PV allocation across 48 stock profiles. Each row represents one profile. Original class gives the percentage of total NFA in original envelope classes. Open circles show the joint mapping of all detached houses to a two-storey archetype. Filled circles show the height-specific mapping of one- and two-storey houses. (A) Annual electricity balance at original demand with PV30 on every building. (B) Within-profile change in electricity surplus share (% of total NFA), Tall first minus Low-rise first, at 29.54 GWp and 30 TWh/year of demand.

**Alternative text**

Open and filled circles compare joint and height-specific mapping for each stock profile. In A all 48 deficits become surpluses. In B the median paired difference in surplus shares (Tall first minus Low-rise first) rises from 4.8 to 7.6 percentage points.
