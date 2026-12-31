# PED building stock paper — agent instructions

## Scope and priorities

These instructions apply to this publication directory and its descendants. Respect the repository's existing instructions, architecture and conventions. The publication is an additional editorial layer over the existing HIGRUBE building stock research environment. Keep the setup lightweight and reuse PEXL and existing notebooks, data paths and export functions. Do not create a second modelling library, duplicate notebooks or reorganise the research repository for the paper.

## Scientific scope

Working title: **Annual Energy Surpluses in Austria’s Building Stock and Their Implications for Positive Energy Districts**.

- Study building archetypes and energy system configurations, their aggregation to the Austrian building stock, and the resulting contribution to future energy targets, primarily for 2040.
- Treat annual electricity and primary energy balances as complementary, distinct indicators. Use the conventional positive annual energy balance criterion; no density-dependent targets.
- Use the existing Transition 2040 scenario as the main application. Do not introduce a dedicated PED transformation scenario unless explicitly requested. The 2050 horizon is contextual unless supported by actual scenario data.
- Distinguish the share of simulated configurations meeting a criterion from the weighted share of the building stock meeting that criterion. Distinguish archetype-level results, aggregated stock balances and actual district-level target achievement.
- Assess the building sector's energy system interaction through available hourly and annual results. Do not claim to model the whole national energy system, physical district energy exchange, grid constraints or flexibility effects without corresponding evidence.
- LCA and mobility remain outside the core boundary. Keep each library and stock pair identifiable. Distinguish annual operating comparisons from hourly load displacement.

## Division of work

- **Research / analysis:** existing Jupyter notebooks remain the authoritative source for calculations, assumptions, figures and scientific notes. The analysis author may continue working entirely in Jupyter. Do not require Quarto or duplicate documentation from this author.
- **Writing / integration:** maintain the Quarto manuscript, references, cross-references, captions and interpretation. Read both code and Markdown cells in the referenced notebooks, as well as their generated outputs.
- The manuscript is the authoritative publication text; the notebooks are the authoritative analytical source. If they disagree, identify the discrepancy and resolve it with the responsible author. Do not silently change the research method to fit the narrative.

## Handoff and result integrity

1. Use the publication's `results/figures/` and `results/tables/` as the stable interface, unless the repository already has a suitable equivalent. Prefer programmatically exported figures (PNG and/or SVG) and CSV tables with clear variable definitions and units. Include figure source data where practical.
2. Use semantic filenames rather than manuscript figure numbers. Keep the same filename when regenerating the same result. Quarto handles numbering. Only add `key_results.json` if useful; it must be generated from the calculations, never maintained independently by hand.
3. Maintain the source mapping in `README.md`: result file, originating notebook and identifiable section, relevant data/scenario/filters, and status. Reuse existing provenance information where available. Scientific comments and methodological explanations may remain in notebook Markdown cells.
4. Check units, floor-area basis (NGF/NFA vs. BGF/GFA), signs, boundaries, energy carriers, primary energy factors, weighting and denominators before using any numbers. Make clear whether grid imports/exports represent local exchanges or aggregate net flows. Do not conflate an annual surplus with self-sufficiency.
5. Never infer exact values from a plot if numerical data are available. Never invent results, model parameters, citations, sources, dates, validation or scenario counts. Mark unresolved information `TODO` and report contradictions or missing evidence.
6. If an analysis changes, regenerate affected outputs and check every dependent claim, caption and table. Do not hand-edit exported numerical results or visually modify generated plots to change their scientific meaning. Do not execute expensive simulations or alter model logic without authorisation.

## Manuscript editing

- Academic British English, concise and precise. Use standard PED terminology and consistent notation.
- Preserve the agreed research questions and scope. Use the current Quarto sources. The original Word draft is archival. Preserve analytical provenance and unresolved scientific questions.
- Separate methods, results and interpretation. Cite verified literature using `references.bib` and Pandoc citation keys. Use Quarto cross-references and native Markdown tables.
- Keep chapter files small enough for parallel editing. Maintain the paper in Quarto Markdown and render HTML for review.
- Separate manuscript rendering from expensive analytical computation. Rendering should consume existing results and must not trigger full simulation runs. Lightweight table loading/formatting is acceptable.
- Follow the target journal's current submission and AI-disclosure rules. Human authors must verify citations, quantitative claims and scientific interpretation. Keep a brief record of substantive AI-assisted work as needed for disclosure.

## Git, access and reproducibility

- Refresh the individual Frontiers files in `submission/` on each revision with `python scripts/submission_files.py`. Keep private author notes out of Git and GitHub Pages. Create a submission ZIP only on explicit request.

- For completed manuscript and website revisions, the project owner requests a commit, push and GitHub Pages publication by default unless the current request says otherwise. Commit the task's sources on main, render the public site from the repository root with `quarto render --profile publikation --no-execute`, and publish the reviewed public output to gh-pages. Verify the live manuscript and return its URL for review. Keep internal chapters, private files and journal upload packages out of the site.
- Follow the existing repository's branch/review conventions. Merging, tagging, changing access permissions, creating repositories and journal submission require a separate request. Avoid editing another author's active files without coordination.
- Do not commit credentials, private data, large raw datasets or unnecessary generated files. Check visibility of the repository before placing unpublished material in it; a branch does not provide privacy.
- At submission, record the exact research code revision, PEXL version/commit, input dataset version/checksum or immutable reference, scenario assumptions, software dependencies and the commands/notebook order needed to regenerate the published results. Record access restrictions and licences. A reference to a moving branch is insufficient.
- Prepare a separate DOI-backed archival package later if requested. It must include or durably reference dependencies outside this folder; the folder alone need not be self-contained during development.

## Definition of done for changes

Check the affected manuscript sections and result paths, render HTML if the local toolchain allows it, check broken citations/cross-references and missing results, and report any unverified assumptions or remaining blockers. Keep changes proportionate to the task. Never claim that a render, analysis or test was completed if it was not run.
