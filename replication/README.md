# Template comparison and assisted refactoring

This directory reproduces the first two datasets. For the separate cFE exercise see ../nasa_pilot and ../review. There is no dependence on a model API or on unpublished labels.

## Reproduce the analysis offline

Use CPython 3.12 (tested with 3.12.16). In the extracted directory, create an environment, install the three pinned dependencies, and run the following commands. The analysis itself uses only local data. The reproduction command regenerates the contents of results and figures. Use a fresh copy if you intend to preserve the shipped files.

    python -m pip install -r requirements.txt
    python reproduce.py

The final verification checks group and external outcomes independently and sets every unseen cell in each supplied trace to the least favorable value. Those completions must still give the same verdict. The run script also verifies 4,480 small instances by enumeration. Run python verify.py on its own to verify the shipped results. The scripts use assertions, so keep ordinary Python checks enabled. Do not pass the -O flag.

## Rebuild the numerical inputs directly from the published packages

The offline analysis already includes the extracts. For an independent extraction download the two original ZIPs below. Keep the files in ZIP form and use the original bytes. File names assigned by the browser may differ. The argument order is template ZIP first, refactoring ZIP second.

1. [Template benchmark, v3.0.0](https://zenodo.org/records/13343495), published 19 August 2024. [Download release](https://zenodo.org/records/13343495/files/k-grosser/Evaluation-of-templates-for-requirements-documentation-v3.0.0.zip?download=1). The deposited archive credits k-grosser and Marina Rukavitsyna. The repository also requests credit for the underlying dataset to Katharina Großer, Marina Rukavitsyna, Amir Shayan Ahmadian, Qusai Ramadan and Jan Jürjens (2024), Evaluation of Templates for Requirements Documentation: Data-set and Sources, [all versions](https://doi.org/10.5281/zenodo.8020672). The specific release used here is [10.5281/zenodo.13343495](https://doi.org/10.5281/zenodo.13343495). Its Data/TemplateComparisonAnalytics.xlsx matches repository tag v3.0.0 at commit 96ea441a17cd805d38f9cedba596e124d668191c. The method and measures are described in [Großer et al. (2024)](https://doi.org/10.1007/s00766-024-00427-0).
2. [Feneberger and Plösch, replication package, v1](https://zenodo.org/records/20394418), published 26 May 2026. [Download release](https://zenodo.org/records/20394418/files/llm_requirement_refactoring.zip?download=1). The companion [IEEE workshop paper](https://doi.org/10.1109/REW72749.2026.00018) is cited separately. Use the data directory within this ZIP. No model, API key or execution of the authors’ software is required to recover the released observations.

Run from this directory, substituting your two download paths.

    python verify_sources.py /path/to/template.zip /path/to/llm_requirement_refactoring.zip

The verifier checks SHA-256 digests for both ZIPs, the five source files and the bundled NASA catalogue. To test a fresh download of the NASA catalogue include --nasa /path/to/cFE_FunctionalRequirements.csv. The program reads only the named workbook and four CSVs from the archives, reconstructs all five text-free inputs in a temporary directory and compares them byte for byte with the distributed copies. Expected output ends with PASS. Consult ../SOURCE_FILES.csv for full links and digests.

For a retained extraction, put Data/TemplateComparisonAnalytics.xlsx under raw and all four CSVs directly under raw. Run the following command.

    python extract.py raw rebuilt

The workbook supplies 35 binary scores per statement. We omit three unmatched originals and retain the published worksheet and row positions. The paired refactoring analysis reads data/original_requirements.csv (75 originals), data/random_improvements.csv (75 rated suggestions) and data/improved_requirements.csv (79 output statements). Join original_uuid to uuid and check the human-readable original_id against id. Match each rated text to its unique output within that original after whitespace normalization. The release contains three output UUID discrepancies and one source quotation discrepancy. The strict analysis excludes all four. Presence of user input means a nonempty JSON object in user_inputs. Violation flags are inverted so that 1 in the derived score vector indicates a pass.

Both archives carry [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See CC-BY-4.0.txt. Preserve the creators' credits, source links and notices of transformations. No licensed standard or human review sheet is included.

## Reconciling the published summary with the archived files

Feneberger and Plösch (2026a), pp. 47–50, distinguish assessments of writing rules from assessments of semantic change. Four originals have two output statements each. One statement per split was randomly selected for the writing assessment. The semantic assessment covers both statements together and excludes certain intended clarifications and removals. We count the semantic code once per original. A zero does not certify equivalence under a stricter interpretation. Our main analysis retains only the 71 originals with a single output.

The IEEE paper reports 274 original violations and 112 revised violations. Its Figure 2 and text on pp. 49–50 provide the starting total. The primary comparison here uses the complete binary rule matrices for both sides. Counting the 28 binary fields in original_requirements.csv gives 275 violations. The paired random_improvements.csv gives 112. The released issues.csv has 78 rows. We matched the 75 source UUIDs to those in original_requirements.csv, checked the texts after whitespace normalization, and excluded the three unmatched log rows. Each matched log cell contains either zero or a JSON issue object. The latter count as violations and sum to 274. We use this as an alternative baseline only. The agreement of totals does not establish which file the authors analysed.

The script extract.py converts both representations to pass vectors. The file input/issue_indicators.csv keeps only the source UUID and the alternative vector. Running reconcile.py writes two tables to results.

* baseline_differences.csv identifies the three differing public source cells. Source 01 has a positive binary flag but no issue object for R03. For R12–14 the log adds a violation for source 21 and removes one for source 33. The rated statements pass all three fields. These source identifiers belong to the public benchmark.
* baseline_sensitivity.csv uses the same output vectors and semantic codes in both analyses. It counts the direction of net change and whether any previously satisfied field regressed. The final five columns give query counts for complete pairs only. The primary comparison fixes 195 recorded violations and adds 32. The alternative fixes 194 and adds 32. On the 71 complete pairs, both yield 19 net gains with a new violation out of 63 net gains and two semantic changes among the 44 gains without a loss. Numerical and gain-first inspections require 1,507 and 1,452 entries on the primary baseline and 1,509 and 1,454 on the alternative. Table 4 uses the primary baseline.

The original publication reports 23 of 75 assessed revisions with at least one added violation. The 19 of 63 in the article is a conditional count among complete revisions that improved their totals. Across the 75 rated rows, three other revisions with a new violation broke even and one had a higher total. The monthly audit example was already reported by Feneberger and Plösch (2026a), pp. 50–51. The paired no-loss decision is calculated here.

## Earlier data release and independent cross-check

The initial extraction used the [25 February 2026 data deposit](https://zenodo.org/records/18771450). The citation provided by that record is Anonymous, A. (2026). Semi-Automated Requirement Refactoring for INCOSE Guideline Compliance - Data [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.18771450 . Its description explains how the semantic-change judgment covers the split outputs. The February and May records have distinct DOIs. The final analysis was rebuilt from the named May release and can be reproduced from that release alone.

The 75 original records and 75 rated suggestions are in two byte-identical CSVs in both releases. In February the inventory is all_improvements.csv. In May it is improved_requirements.csv with an additional source identifier and different field names. All 79 output UUIDs, source UUIDs, source texts, output texts and input-presence flags agree. The February file stores a list of clarification objects. The May file uses a single object. Two histories contain repeated keys. Merging the objects in order with the last value retained reproduces the May objects in all 79 rows. The analysis uses presence only. The two inventory files are therefore distinguishable even though the analytical inputs agree.

To reproduce that additional check, download the three CSVs in the February deposit to one folder and run the following command. This step is optional.

    python verify_sources.py /path/to/template.zip /path/to/llm_requirement_refactoring.zip --earlier /path/to/february

## How to read the files

Read all identifiers and binary strings as text. CSV software can damage long digit strings and leading zeros.

* input/template_statements.csv has one 35-character pass vector per worksheet statement in R5 through R39 order. Use project and template to form the worksheet name. Row is the 1-based worksheet row. The free row is the original. All rows of a particular template and source form a candidate.
* input/profiles.csv holds the exact source worksheet, all rule numbers and retained binary subset for each mapping. These are published projections. They have no standing as a certification rubric.
* input/refactoring.csv uses 28-character vectors in the order in input/refactoring_fields.txt. The meaning of 1 is pass. The original flag field is retained as semantic_code. No evaluation is inferred for an unscored sibling. The UUID and inventory ID fields expose the three ID exceptions. source_match tests whitespace-normalized source agreement. input_present records a nonempty user_inputs object.
* audit.py implements the decision, exhaustive witness search, partial inspection callback and small instance tests. In inspect, the callback receives a zero-based child index and a rule index in the caller's coordinate system. A value of 1 must mean pass. A missing score must never be silently coded as zero or one. The audit assumes a complete scoring service. The bounds in the article apply when the service cannot supply a score.
* run.py reproduces decisions, resampling, order comparisons and individual traces. diagnostics.py tabulates additional checks. figures.py writes the three vector figures. verify.py uses a separate direct comparison and adverse completion check. Seed 1826 initializes the generator for each resampling or simulation family. The random baseline uses 100 sequences per group and endpoint. Deterministic orders use the profile order in the input file, then the ascending field order, as specified in the paper.

## Evidence map

| Manuscript result | File under results |
| --- | --- |
| Table 1 and profile mappings | means.csv, project_totals.csv, input/profiles.csv one directory up |
| Table 2 and masked gains | templates.csv, means.csv, within_profile.csv |
| Individual rule witnesses, source and child locators | candidate_decisions.csv |
| Figure 1 and directional veto versus no gain | transfer.csv |
| Table 3 and all original identifiers | project_totals.csv, source_decisions.csv |
| Saturation and profile perturbation | checks.json, sensitivity.csv, relabeling.csv |
| Figure 2 and one-child expectations | sampling_summary.csv, split_sampling.csv |
| Table 4 and Figure 3 | costs.csv, statement_rule_cost.csv, sensitivity_costs.csv |
| Replay of inspected cells | traces.csv |
| Table 5, source comparison and split bounds | external_totals.csv, external_pairs.csv, baseline_sensitivity.csv, baseline_differences.csv |
| Intervals | conditional_intervals.csv, query_intervals.csv, external_intervals.csv |

Each space-separated trace entry is statement/rule/pass. Statement is one-based within the group. For the first data source the rule is its original R number. For the second, it is a zero-based position in refactoring_fields.txt. The policy names number, loss, historical, gain, bottleneck and hybrid mean numeric order, loss first, loss by history, gain first, fewest options and fewest plus history. The minimum column uses full information and is not a deployable policy. The random column contains means. The reason column in statement_rule_cost.csv is for fewest options. A failed case can have several sufficient reasons. The first one observed depends on inspection order.

External clear denotes a measured improvement without loss on the scored statement. For split outputs it is an upper bound on complete improvement. Joint requires a zero semantic code as well. The all-rated row should never be presented as 75 fully assessed rewrites.
