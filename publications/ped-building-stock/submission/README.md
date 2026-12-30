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

## Source and export

The [article and supplementary text](https://github.com/simonschaluppe/peq-higrube/tree/9edd021a847c796da22596fa362ebfff9c6f58e7/publications/ped-building-stock) use revision `9edd021`. The Word documents link to [archived results](https://github.com/simonschaluppe/peq-higrube/tree/297338d2a7d2063f8a949fa96b8fa5ec23befd9e/publications/ped-building-stock/results) at revision `297338d`.

To reproduce the files, run `python scripts/submission.py` from the publication directory in the same checkout as this guide. The exporter reads the saved results and writes the two documents and ten TIFFs to `_preview/submission/`. The [project notes](https://github.com/simonschaluppe/peq-higrube/blob/9edd021a847c796da22596fa362ebfff9c6f58e7/publications/ped-building-stock/README.md#reading-and-rebuilding-the-paper) list the inputs and build steps.
