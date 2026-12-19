# When can a team omit a guideline check?

This folder concerns the published template benchmark only. This analysis uses the existing six rule mappings. No new model calls, new datasets or human verdicts are involved.

## Reproduce

Run with standard Python 3.12 in a fresh extracted copy. Commands overwrite the result CSVs in this folder. Leave assertions enabled.

    python study.py
    python verify.py

The first program rebuilds the decisions from the numerical inputs. The second uses integer bit masks to check the subset totals and independently recomputes the complete group for every changed assessment. No package installation is required.

## How to use the findings

* The subset analysis addresses RQ1. The ranking comparison is an additional diagnostic.
* results/all_subsets.csv tabulates 63 nonempty families under each of two policies. Fixed retains all 35 rules as possible protected properties. Local retains only the union of the selected profiles. Both demand gains only in the selected profiles. Extra means full-decision negatives admitted by the reduced policy. It is a disagreement relative to a rule, not an expert error. Universal is derived using the subset test and, for reduced protection, coverage of the full union. Under these six mappings the latter condition is necessary because the shared R6 can be gained while a rule outside the retained union is lost.
* results/projects.csv shows the ISO, ECSS-S and ECSS-D comparison. results/local_triple_extras.csv identifies the 66 affected rewrites and rule numbers. The 35-rule protection condition applies to whatever subset of 35 the source passed.
* results/document_holdouts.csv lists all training minima and their held-out results. EVS and TSS are related course documents, so the joint exclusion is a separate sensitivity analysis. Do not pool its results with the single-document folds. results/document_holdout_extras.csv records the individual discrepancies.
* results/single_cell_disagreements.csv lists every single candidate-cell change that makes the observed three-profile simplification disagree with all six under fixed protection. Each row describes one artificial change. Source assessments remain fixed. The original rows are untouched. Codes six, gains, losses and missing_gain refer to the observed group. The new columns describe the hypothetical group.
* results/selection.csv compares ranking by fractional improvement on 35 rules, then ranking among improvements with no loss, then ranking among full successes. Fractions are exact and ties are retained. The mean_top, pooled_top and strict_top fields denote template names. Empty lists do not count as successes. A failure of the conservative definition does not by itself imply that a rewrite is poor.
* Each project and source is a distinct original. Read IDs, pass vectors and rule lists as text. Data are matched by project, source and template, with all rows of the template assessed together.

## Data source and reuse

The two inputs are unmodified numerical extracts from ../replication/input, derived from K. Großer, A. S. Ahmadian, M. Rukavitsyna, Q. Ramadan and J. Jürjens (2024), Benchmarking requirement template systems, Requirements Engineering 29, 481–522, https://doi.org/10.1007/s00766-024-00427-0 . Version 3.0.0 is archived by k-grosser and Marina Rukavitsyna at https://doi.org/10.5281/zenodo.13343495 . Benchmark repository https://github.com/k-grosser/Evaluation-of-templates-for-requirements-documentation/tree/96ea441a17cd805d38f9cedba596e124d668191c . The workbook was converted into binary pass vectors in R5 to R39 order and a mapping table. Identifiers TSS 14 and 15 and EVS 24.1 were excluded as in the main study. The source text is omitted. Data licence CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ . Keep data attribution with the extracts. No author endorsement is implied. The article discloses the use of ChatGPT in developing the analysis.
