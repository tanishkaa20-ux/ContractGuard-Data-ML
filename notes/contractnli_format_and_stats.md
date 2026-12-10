# ContractNLI Format, BERT Expectations, and Class Balance (D2.1 & D2.6)

## 1. Raw ContractNLI JSON Structure

Each split (`raw/contract-nli/train.json`, `dev.json`, locked `test.json`) is a JSON object with two top-level keys:

- `labels`: dictionary mapping 17 hypothesis keys (`nda-1` to `nda-20`, skipping `nda-6`, `nda-9`, `nda-14`) to `{ "short_description": str, "hypothesis": str }`.
- `documents`: list of document objects, each containing:
  - `id` (`int`): unique document identifier across splits.
  - `file_name`, `document_type` (`search-pdf`, `sec-text`, or `sec-html`), `url`.
  - `text` (`str`): full contract text.
  - `spans` (`list[[int, int]]`): `[start, end]` character offsets into `text` (sentence or list-item units; `start` inclusive, `end` exclusive).
  - `annotation_sets[0].annotations`: dictionary mapping each hypothesis key to `{ "choice": "Entailment" | "Contradiction" | "NotMentioned", "spans": list[int] }` where `spans` holds indices into the document's `spans` list.

## 2. Format Expected by `contract-nli-bert`

Inspected `contract-nli-bert/contract_nli/dataset/loader.py` and `test.py`:

- `ContractNLIExample.load` reads the exact ContractNLI JSON layout (`documents`, `labels`, `spans`, `annotation_sets[0].annotations`).
- `NLILabel.from_str` already expects `'Entailment'`, `'Contradiction'`, and `'NotMentioned'` directly (no label renaming to `true`/`false`/`na` is needed).
- `ContractNLIExample.tokenize_and_align` splits on spaces and aligns token offsets to `spans`, so character offsets in `text` must remain exact when feeding the BERT code.

## 3. Splits Created (D2.5)

Saved in `processed/splits.json` (`seed=42`, stratified by per-document `Contradiction` count):

| Split | Documents | Finding Rows (×17) | Output File |
| --- | ---: | ---: | --- |
| `train` | 372 | 6,324 | `processed/nli_train.jsonl` |
| `calibration` | 51 | 867 | `processed/nli_cal.jsonl` |
| `dev` | 61 | 1,037 | `processed/nli_dev.jsonl` |
| `test` | 123 (locked) | — | `raw/TEST_DO_NOT_OPEN/test.json` (unopened) |

## 4. Class Balance per Hypothesis (D2.6)

Labels use the shared schema words: `Yes` = `Entailment`, `No` = `Contradiction`, `Not mentioned` = `NotMentioned`.

| Key | Rule ID | Short Description | Train (Y / N / NM) | Cal (Y / N / NM) | Dev (Y / N / NM) |
| --- | --- | --- | --- | --- | --- |
| `nda-1` | `what_counts_as_secret` | Explicit identification | 78 / 101 / 193 | 13 / 11 / 27 | 19 / 10 / 32 |
| `nda-2` | `narrow_inclusion` | None-inclusion of non-technical info | 22 / 268 / 82 | 1 / 41 / 9 | 6 / 44 / 11 |
| `nda-3` | `what_counts_as_secret` | Inclusion of verbally conveyed info | 239 / 4 / 129 | 31 / 0 / 20 | 45 / 0 / 16 |
| `nda-4` | `purpose_limit` | Limited use | 318 / 6 / 48 | 46 / 1 / 4 | 50 / 3 / 8 |
| `nda-5` | `employees_and_advisers` | Sharing with employees | 307 / 11 / 54 | 38 / 2 / 11 | 54 / 2 / 5 |
| `nda-7` | `employees_and_advisers` | Sharing with third-parties | 230 / 99 / 43 | 29 / 12 / 10 | 39 / 14 / 8 |
| `nda-8` | `forced_disclosure` | Notice on compelled disclosure | 240 / 0 / 132 | 36 / 0 / 15 | 45 / 0 / 16 |
| `nda-10` | `secrecy_of_deal` | Confidentiality of Agreement | 142 / 2 / 228 | 17 / 0 / 34 | 29 / 0 / 32 |
| `nda-11` | `no_license_no_reverse_engineering` | No reverse engineering | 54 / 1 / 317 | 5 / 0 / 46 | 8 / 0 / 53 |
| `nda-12` | `usual_exclusions_similar_info` | Permissible dev. of similar info | 228 / 0 / 144 | 35 / 0 / 16 | 40 / 0 / 21 |
| `nda-13` | `usual_exclusions_similar_info` | Permissible acquirement of similar info | 275 / 0 / 97 | 36 / 0 / 15 | 47 / 0 / 14 |
| `nda-15` | `no_license_no_reverse_engineering` | No licensing | 286 / 0 / 86 | 41 / 0 / 10 | 39 / 0 / 22 |
| `nda-16` | `return_copies_retention` | Return of confidential information | 161 / 1 / 210 | 20 / 0 / 31 | 22 / 2 / 37 |
| `nda-17` | `return_copies_retention` | Permissible copy | 85 / 65 / 222 | 6 / 11 / 34 | 9 / 8 / 44 |
| `nda-18` | `no_hiring_non_solicitation` | No solicitation | 82 / 0 / 290 | 11 / 0 / 40 | 11 / 0 / 50 |
| `nda-19` | `survival_of_obligations` | Survival of obligations | 264 / 11 / 97 | 36 / 0 / 15 | 43 / 0 / 18 |
| `nda-20` | `return_copies_retention` | Permissible post-agreement possession | 107 / 166 / 99 | 11 / 28 / 12 | 13 / 12 / 36 |

**Key observation:** `No` (`Contradiction`) is absent or very rare on 11 of the 17 hypotheses (`nda-3`, `nda-4`, `nda-5`, `nda-8`, `nda-10`, `nda-11`, `nda-12`, `nda-13`, `nda-15`, `nda-16`, `nda-18`, `nda-19`). The 7 hypotheses chosen for the starter pilot (`nda-2`, `nda-4`, `nda-5`, `nda-7`, `nda-16`, `nda-17`, `nda-20`) include the main sources of `No` labels (85 `No` examples on `dev`, 427 total dev rows).
