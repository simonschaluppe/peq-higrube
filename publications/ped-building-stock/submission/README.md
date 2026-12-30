# Frontiers submission files

**From individual buildings to national energy targets — A reusable building archetype catalogue for Austria’s energy transition to 2040**

Simon Schneider, Raphael Drexel and Thomas Zelger · Original Research · 30 December 2026

## Upload checklist

Use the two Word documents and ten individual TIFF files. This guide is for the authors.

| Upload as | File | Contents |
|---|---|---|
| Manuscript | [Manuscript.docx](01-manuscript/Manuscript.docx) | Article with continuous line numbering, seven editable display equations, Tables 1–3 and captions for Figures 1–10 |
| Supplementary material | [Supplement.docx](02-supplement/Supplement.docx) | Sections S1–S25, Tables S1–S37, embedded Figures S1–S14 and supplementary references |
| Figures | [03-figures](03-figures/) | Upload one TIFF per figure in numerical order. Each file contains all panels for that figure. |

The [scope statement](https://github.com/simonschaluppe/peq-higrube/blob/9edd021a847c796da22596fa362ebfff9c6f58e7/publications/ped-building-stock/README.md#scope-statement-for-the-submission-portal) is available for the submission form.

## Figure index

Each TIFF uses RGB colour and lossless LZW compression. The image width is 2,450 pixels, equivalent to 346 dpi at 180 mm.

| Figure | Subject |
|---|---|
| [01](03-figures/Figure_01.tif) | Catalogue, stock scenarios and sensitivity cases |
| [02](03-figures/Figure_02.tif) | Mapping census categories to the 2040 stock |
| [03](03-figures/Figure_03.tif) | Space heating demand by geometry and envelope |
| [04](03-figures/Figure_04.tif) | Electricity demand and balance by PV size |
| [05](03-figures/Figure_05.tif) | Configuration counts and floor area with a surplus |
| [06](03-figures/Figure_06.tif) | Paired changes in annual energy balances |
| [07](03-figures/Figure_07.tif) | Contributions to the stock electricity balance by archetype |
| [08](03-figures/Figure_08.tif) | National projections and stock scenarios for 2040 |
| [09](03-figures/Figure_09.tif) | Building electricity demand, on-site PV and other PV sites |
| [10](03-figures/Figure_10.tif) | Detached-house geometry and PV allocation across 48 stock profiles |

## Supplementary figures for the authors

[04-supplementary-figures](04-supplementary-figures/) contains individual RGB TIFF copies of Figures S1–S14, in the same order and at the same resolution as in the supplement. Each file includes all panels. The captions appear alongside the figures in [Supplement.docx](02-supplement/Supplement.docx).

For the initial submission, upload the supplement once, including its figures and captions. Keep these TIFFs available if the editor requests separate supplementary images. The [Frontiers guidelines](https://www.frontiersin.org/guidelines/author-guidelines#supplementary-material) list Word documents and individual images among the accepted supplementary formats.

| Figure | Subject |
|---|---|
| [S1](04-supplementary-figures/Figure_S01.tif) | Weather and PV inputs |
| [S2](04-supplementary-figures/Figure_S02.tif) | Annual demand and on-site PV generation in V7 |
| [S3](04-supplementary-figures/Figure_S03.tif) | Annual distributions in V5 and V7 |
| [S4](04-supplementary-figures/Figure_S04.tif) | Electricity and primary energy balances at four PV sizes |
| [S5](04-supplementary-figures/Figure_S05.tif) | Surplus frequencies in the unweighted catalogue |
| [S6](04-supplementary-figures/Figure_S06.tif) | Floor area affected by stock transformation |
| [S7](04-supplementary-figures/Figure_S07.tif) | Flexible operation in matched pairs |
| [S8](04-supplementary-figures/Figure_S08.tif) | Grid imports during wind signal hours |
| [S9](04-supplementary-figures/Figure_S09.tif) | PV size classes by uptake assumption |
| [S10](04-supplementary-figures/Figure_S10.tif) | Electricity balances across cohort combinations |
| [S11](04-supplementary-figures/Figure_S11.tif) | Changes in user loads and the annual balance |
| [S12](04-supplementary-figures/Figure_S12.tif) | Balance curves across 48 stock profiles |
| [S13](04-supplementary-figures/Figure_S13.tif) | PV allocation across eight geometries |
| [S14](04-supplementary-figures/Figure_S14.tif) | PV generation requirements and roof and façade potential |

## Source and export

The manuscript acknowledges and cites the [public discussion draft](https://github.com/simonschaluppe/peq-higrube/blob/0955f641051ce40381eced8ee18193582462fe74/publications/ped-building-stock/manuscript.html) archived on 30 December 2026. It includes the [updated author contributions](https://github.com/simonschaluppe/peq-higrube/commit/45a33793a2b1c9b4633ceed7b4eaef74f5ca5612). The scientific text, supplement and figures are unchanged from [revision `9edd021`](https://github.com/simonschaluppe/peq-higrube/tree/9edd021a847c796da22596fa362ebfff9c6f58e7/publications/ped-building-stock). The Word documents link to [archived results](https://github.com/simonschaluppe/peq-higrube/tree/297338d2a7d2063f8a949fa96b8fa5ec23befd9e/publications/ped-building-stock/results) at revision `297338d`.

To reproduce the files, run `python scripts/submission.py` from the publication directory in the same checkout as this guide. The exporter writes the two documents and ten main TIFFs to `_preview/submission/` and the supplementary TIFFs to its `04-supplementary-figures/` subdirectory. The [project notes](https://github.com/simonschaluppe/peq-higrube/blob/9edd021a847c796da22596fa362ebfff9c6f58e7/publications/ped-building-stock/README.md#reading-and-rebuilding-the-paper) list the inputs and build steps.
