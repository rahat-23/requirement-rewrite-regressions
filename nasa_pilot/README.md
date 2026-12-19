# NASA cFE rewrite experiment

This folder records the exploratory generation and AI comparison stage. For the subsequent independent human review of shorter alternatives, see ../review/README.md. The NASA functional requirements are separate from the template benchmark and its NASA guideline mapping. The new screen checks selected text cues only. It does not implement the 35 reference measures.

## Recompute without models

Use ordinary CPython 3.12 with assertions enabled. No API key, external service, GPU or third-party Python module is needed. Work in a fresh unpacked copy. The first four commands regenerate CSV files. The fifth checks the outputs.

    python sample.py
    python analyze.py
    python robustness.py
    python contrast.py --score
    python verify.py

Analyze regenerates summary counts from the responses and the saved AI interpretations. It does not regenerate subjective interpretations. Running blind.py prints the coding view in the original review order. In input/sources.csv and input/challenge.csv the ID is the stable join key. CSV records count logical rows after the header, including continuation rows. AI reviews use only the pilot's first pass. File hashes document versions, not prospective registration.

## Corpus

NASA Core Flight Executive, cFE Functional Requirements, 7 December 2026 snapshot, GitHub revision 7a319cd2e18cf77dc6d854962935b2b0d2cc654a. Original file at https://github.com/nasa/cFE/blob/7a319cd2e18cf77dc6d854962935b2b0d2cc654a/docs/cFE_FunctionalRequirements.csv . Repository licence at https://github.com/nasa/cFE/blob/7a319cd2e18cf77dc6d854962935b2b0d2cc654a/LICENSE is included unchanged in input/LICENSE.txt. Preserve attribution and check any separate third-party terms. No agency endorsement is implied. The original CSV is unmodified. Selections, generated alternatives, mechanical edits and analysis are new research material. Do not substitute any output for the source specification.

The 596 CSV data records comprise 414 distinct IDs and 182 rows without IDs. We reject IDs directly followed by a continuation row. Filters and exclusion order are in sample.py. The selected descriptions are one line with a final period, 12 to 46 whitespace tokens, one shall, and the exact adjacent phrase cFE shall. Sampling is by ascending SHA-256 of sqj-1826|ID in each module and marker stratum. Markers include digits, angle-bracket parameters and not, never, unless, except, only or without. Enriching the sample precludes treating rates as corpus prevalence. Closely related texts remain possible.

## Inference and raw records

The 288 initial requests are in raw, the 288 stability checks in repeat, and the 558 follow-up requests in challenge. Each JSONL record contains the complete request and the response returned by the local model server, including token counts, build fingerprint, timing, model alias, finish reason and the native assistant text. Analysis strips outer whitespace only. The 1,134 calls are repeated measurements and related rewrites. They are not independent cases. No generated result was removed or picked from multiple runs. Exact copies are allowed.

The files in input/models.json give repository, commit, GGUF filename and SHA-256 for each checkpoint. q05 and q15 are Qwen2.5 Instruct 0.5B and 1.5B respectively. s17 is HuggingFaceTB SmolLM2 Instruct 1.7B in the bartowski conversion. These are three checkpoints in two families. GGUF Q4_K_M identifies the quantization label. Converters, architecture and tokenization can differ. Use model cards and weights under the applicable terms. No weights or server binaries are bundled.

The server was the Linux Ubuntu x64 release of llama.cpp b6500, build a7a98e0f. Official archive at https://github.com/ggml-org/llama.cpp/releases/download/b6500/llama-b6500-bin-ubuntu-x64.zip . The archive SHA-256 was 716803084e565fe779bc2d01ea576c418be141f8fabac97509bc6d7c3cd786b2. Execution used an AMD EPYC 9V74 CPU, eight threads, no GPU, default embedded chat templates, eight parallel slots, total context 4,096, temperature 0, seed 1826, top_p 1 and a 128-token output limit. One server is started per model. No cross-turn chat history is passed. Parallel execution can affect results. No mechanism is inferred for observed variation.

## Optional local regeneration

Obtain the verified server archive, extract it, and choose a new weights directory. The download script retrieves about 2.7 GB and checks the three digests. Use a compatible system with port 18626 free. These commands leave the archived responses untouched.

    python fetch_models.py weights
    python generate.py weights /path/to/build/bin/llama-server rerun_pilot_1
    python generate.py weights /path/to/build/bin/llama-server rerun_pilot_2
    python generate_contrast.py weights /path/to/build/bin/llama-server rerun_followup

Generate_contrast differs from generate only in the input filename. Console progress is the count of batch slots visited in steps of eight. The last two slots of the last follow-up batch are unused. Each model has 186 real follow-up completions. Rerun outputs may differ from the archived responses. Never transfer a judgment by numeric item number to a different generation. Recode changed responses.

## Outcomes and scope

The primary joint screen combines strict shortening in whitespace tokens with all seven checks from screen.py. A normal stop and single line ending in a period are required. Quotes after the final period fail this format rule. The actor must be literal cFE adjacent to shall. One shall must occur. For inputs starting with Upon or If, the output must have at least one trigger cue from the scripted lexicon anywhere. Source and output must match in the multiset of specified polarity/scope words and placeholders and in the ordered sequences of digit runs. These tests cannot bind a condition to an action, evaluate whether a term has been paraphrased correctly, or certify semantic preservation. Both controls are mechanical. The prefix control replaces only a leading “Upon receipt of ” with “On ” and leaves the rest unchanged. The pilot strongly favours this edit. Mechanical shortening is not a quality label.

All percentages in paired.csv use 48 matched source IDs. The contrast is explicit minus brief. Intervals resample IDs with replacement within the original eight module-by-marker groups, with both prompts retained. The script uses 10,000 draws, seed 1826 and interpolated percentiles. They describe conditional variation given these sources and this run. No multiplicity or generalization claim is made. See robustness.py for post hoc handling of quotation marks, a 10% shortening threshold, and the diagnostic that removes articles and case/punctuation differences.

AI notes in assessment.txt are tied to hash-ordered alternatives from blind.py. P, C and U denote provisionally preserved, changed and unclear. The response-to-note mapping is in outputs.csv. Copy and prefix controls have blank AI fields. The 133 exact model copies receive P by construction. For the other 155 model responses, 121 distinct original and rewrite pairs were examined once each. Identical text for a given ID receives the same code. Model and prompt fields were hidden in this view. The assistant had experiment context and these are exploratory AI annotations for human checking. Never report them as human judgments.

The follow-up criteria are in challenge_protocol.md. Canonicalization uses Python Unicode casefold, then word runs. The edit metric works on whole words. Equal outputs can result from removal of harmless differences. A reduced distance has no automatic interpretation as a semantic error. Shared endpoints make pair counts dependent. The analysis deliberately keeps the follow-up separate from the pilot and its repeat.
