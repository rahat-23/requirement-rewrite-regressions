# Detecting regressions in software requirement rewrites across writing guidelines

Replication package · version 1.0.0

Rahat Izhar, Shahid Nazir Bhatti and Aftab Alam Janisar

## What can I reproduce?

We examine when rewriting a software requirement introduces a regression despite an improvement in its overall writing score. The package covers 1,230 template rewrites, an analysis of 75 assisted refactorings and an experiment with NASA flight software requirements.

| Analysis | Start here | Inspect the evidence |
| --- | --- | --- |
| Which rewrites improve under all six guideline profiles? | [Decision rules](replication/README.md) | [Profile comparisons](replication/results/transfer.csv) · [Checklist subsets](extension/results/all_subsets.csv) |
| How many checks settle a decision? | [Inspection code](replication/audit.py) | [Query counts](replication/results/costs.csv) · [Inspection traces](replication/results/traces.csv) |
| Can better wording conceal a changed obligation? | [Flight software experiment](nasa_pilot/README.md) · [Team annotation](review/README.md) | [Refactoring baselines](replication/results/baseline_sensitivity.csv) · [Rating counts](review/results/tallies.csv) |

The scripts replay 1,134 archived model responses. Two coauthors independently assessed 120 distinct pairs. The first author adjudicated 73 pairs. Only grouped human results are included. The [source inventory](SOURCE_FILES.csv) lists the public inputs and their checksums.

## Reproduce the article

Clone this repository or download and extract the source ZIP. Open a terminal in the directory containing this file. Use a fresh environment with CPython 3.12. The reference run used Python 3.12.16 on Linux, NumPy 2.3.5, Matplotlib 3.10.8 and openpyxl 3.1.5. Install the dependencies once. No API key, model, GPU, Java or spreadsheet application is required for the analysis.

    python -m pip install -r requirements.txt
    python reproduce.py

To keep the regenerated tables and figures, supply a directory that does not yet exist.

    python reproduce.py --out ../sqj_rebuilt

The runner verifies SHA-256 digests, copies the inputs and code into a clean working directory, regenerates all result tables and figures, runs independent checks and compares the new tables with the distributed results. Saved results are only read for comparison. CSV rows are compared in order, with relative tolerance 1e-10 and absolute tolerance 1e-12 for numerical entries. The runner checks the format and presence of each regenerated figure. Fonts and PDF binaries may differ between installations. The original inputs remain unchanged. A successful run ends in PASS.

For a quick integrity check using only the Python standard library, run the following command.

    python reproduce.py --verify-only

Do not use optimized Python. Verification relies on assertions. Run individual scripts in a separate copy because they write results in place. Keep an unmodified copy of the release. SHA256SUMS.txt covers the analysis files and their documentation. Repository metadata such as the citation file is excluded. File checksums provide a consistency check and do not authenticate the distributor.

## Citation

Use the three authors and title in [CITATION.cff](CITATION.cff). Include the version used in your analysis and the DOI of the archived version if available. Cite the source datasets separately. This repository contains derived numerical inputs for the first two datasets. Their original archives are available from the records below.

## Where the data came from

1. **Template revisions.** [Großer et al. (2024)](https://doi.org/10.1007/s00766-024-00427-0) compared five template systems. The [Zenodo release v3.0.0](https://doi.org/10.5281/zenodo.13343495) contains Data/TemplateComparisonAnalytics.xlsx. The workbook in that Zenodo release is byte-identical to the [versioned GitHub file](https://raw.githubusercontent.com/k-grosser/Evaluation-of-templates-for-requirements-documentation/96ea441a17cd805d38f9cedba596e124d668191c/Data/TemplateComparisonAnalytics.xlsx). Preserve the workbook as downloaded. Do not refresh links or recalculate it before extraction.
2. **Assisted refactoring.** [Feneberger and Plösch (2026a)](https://doi.org/10.1109/REW72749.2026.00018) describe the study on pp. 47–52 and identify their [replication package (2026b)](https://doi.org/10.5281/zenodo.20394418) on p. 53. The primary files are original_requirements.csv, random_improvements.csv and improved_requirements.csv. They contain 75 sources, 75 rule assessments of revised statements and 79 output statements, respectively. We also read issues.csv to check the baseline discrepancy. See replication/README.md for matching, units of assessment and the source comparison.
3. **Flight software.** The [NASA cFE catalogue](https://github.com/nasa/cFE/blob/7a319cd2e18cf77dc6d854962935b2b0d2cc654a/docs/cFE_FunctionalRequirements.csv) and repository licence are included unchanged in nasa_pilot/input. This [snapshot](https://github.com/nasa/cFE/commit/7a319cd2e18cf77dc6d854962935b2b0d2cc654a) is dated 7 December 2026. It supplies the experimental texts and is separate from the NASA writing profile in the template benchmark.

The complete numerical run uses local inputs. For independent checks against the original archives, see SOURCE_FILES.csv, replication/README.md and replication/verify_sources.py. External software in these archives need never be executed. The template and extension analyses use identical inputs. Treat identifiers and pass vectors as strings to preserve leading zeros.

## Find the evidence

Each entry below gives paths relative to this file. Each analytical directory has its own README. Results are under the directory's results folder unless specified.

| Article | Data and analysis |
| --- | --- |
| Section 3, propositions and stopping rule | replication/audit.py implements the decision, certificate search and sequential inspection. replication/verify.py checks adverse completions. replication/run.py calls the exhaustive test on 4,480 small instances. |
| Table 1, profiles | replication/input/profiles.csv and replication/results/means.csv, project_totals.csv |
| RQ1, Fig. 1, direction of disagreement | replication/results/transfer.csv and candidate_decisions.csv. Compare ISO to NASA and then reverse the order. |
| Table 2, gains and losses | replication/results/templates.csv, means.csv and within_profile.csv. The field n in templates.csv counts statements. Each template has 246 original requirements. |
| Table 3, alternatives per original | replication/results/project_totals.csv, source_decisions.csv, checks.json and extension/results/selection.csv |
| Reduced profiles, robustness | extension/results/all_subsets.csv, projects.csv, local_triple_extras.csv, document_holdouts.csv and single_cell_disagreements.csv |
| Fig. 2, partial observation | replication/results/sampling_summary.csv and split_sampling.csv |
| RQ2, Table 4 and Fig. 3 | replication/results/costs.csv, statement_rule_cost.csv, traces.csv, sensitivity_costs.csv and query_intervals.csv |
| RQ3, Table 5 | replication/results/external_pairs.csv, external_totals.csv and external_intervals.csv. The new violation counts and the two baselines are in baseline_sensitivity.csv. The three differing source cells are in baseline_differences.csv. |
| Table 6, first and repeat generations | nasa_pilot/results/summary.csv, paired.csv and replay_summary.csv. For the targeted follow-up see challenge_summary.csv. |
| Table 7 and Fig. 4, independent ratings by two coauthors | review/results/tallies.csv, confusion.csv, agreement.csv, marginal_limits.csv, bounds.csv and intervals.csv |
| Table 8, adjudication and sensitivity | review/results/tallies.csv, bounds.csv, modal.csv, contrasts.csv, intervals.csv and review/input/author_transitions.csv, formatting.csv |
| Figure files | replication/figures/Fig1.pdf through Fig3.pdf and review/results/Fig4.pdf |

## Interpreting a successful run

* The ISO and NASA profiles agree on 327 positive decisions and disagree on 115. The six-profile test accepts 187 of 1,230 proposals. Requiring gains in just ISO and the two ECSS profiles accepts the same 187 with full protection and 253 with reduced protection.
* Numerical order and the history-assisted fewest-options order inspect 17,199 and 10,816 entries. The difference is 6,383 queries. The latter opens 11 more statements. An entry is a binary assessment, and elapsed review time was never measured.
* In the refactoring sample, 19 of 63 net improvements among 71 single outputs introduced a violation. Four split rewrites have incompletely assessed statements.
* The IEEE paper reports 274 original violations and 112 after revision. The primary binary file gives 275 and 112. The issue log gives 274 on the same 75 sources. Both comparisons round to 59% fewer violations. The 23 revisions with new violations comprise 19 with a smaller total, three with the same total and one with a larger total. This partition and the two nonzero semantic assessments among 44 complete improvements without loss hold under both baselines. Of 75 semantic judgments, 69 were zero under the original study’s rubric.
* The cFE archive contains 288 initial generations, 288 repeats and 558 follow-up generations. Of the 95 shorter first-run responses, 83 pairs are distinct. Adding 37 prefix edits gives 120 human-reviewed pairs. Both raters classified the same seven of 38 passing model pairs as changed in meaning.

## Scope, privacy and reuse

The grouped human data allow readers to recompute the agreement tables, point estimates, sign tests and percentile endpoints. They cannot be used to reconstruct the original source-level bootstrap or verify how specific judgments were assigned. The review directory contains no individual sheets, item identifiers, explanations, source links to ratings or record-level adjudications. The analyses distinguish the two coauthors’ initial ratings from the first author’s subsequent decisions. The term “author” in file and field names for adjudication refers to the first author.

The archived generation protocols describe earlier stages of the work. Their text and checksums are preserved. The preliminary AI interpretations in nasa_pilot are distinct from the subsequent human review in review. No AI opinion enters a human tally. For optional fresh model runs see nasa_pilot/README.md. The model weights and server are separate downloads. Rerunning a model need not give the same text.

Keep the original data citations and notices with the extracts. CC BY 4.0 terms for the benchmark data are in replication and extension. The NASA repository notice is in nasa_pilot/input/LICENSE.txt. Rights in third-party texts, standards, models and software remain subject to their respective terms. No endorsement by the data creators, NASA or the standards bodies is implied. The accompanying article describes the use of AI in analysis and writing.
