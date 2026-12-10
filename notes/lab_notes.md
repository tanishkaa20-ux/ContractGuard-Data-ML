# ContractGuard – Data and ML Lab Notes

## Project Details

Project: ContractGuard
Role: Data and ML Lead
Repository: contractguard-data

## Rules that always apply

- Do not edit files inside `raw/`.
- Do not open `raw/TEST_DO_NOT_OPEN/test.json` before phase D9.
- Do not use the test split for training, validation, or tuning.
- Keep original evidence offsets.
- Do not drop negation or rewrite clause meaning.
- Keep large raw datasets and model weights out of Git.

## Experiment Log

### 9 December 2026 – Environment and downloads

Python used for the Span NLI BERT environment: 3.8.10

- PyTorch: 1.7.1+cpu
- Transformers: 4.5.1
- NumPy: 1.20.1
- Scikit-learn: 0.24.1
- Hugging Face Hub: 0.20.3

Actions:

- Span NLI BERT repository cloned from https://github.com/stanfordnlp/contract-nli-bert
- Repository commit: `058c56fd62d56897bb4fcfbf1be71b17aee3a79c`
- Pretrained weights downloaded from `nikotang/span-nli-bert-base`
- Weight file size: `pytorch_model.bin` is 438,035,308 bytes
- ContractNLI train and dev downloaded
- Test annotations copied to `raw/TEST_DO_NOT_OPEN/` and left unread after that
- CUAD v1 archive: `raw/cuad/CUAD_v1.zip`, 105.9 MB, MD5 `c38f490a984420b8a62600db401fafd5` (checksum matched)
- CUAD extracted under `raw/cuad/CUAD_v1/` with `full_contract_pdf`, `full_contract_txt`, and `label_group_xlsx`
- CUAD code repository commit: `67faa0e6023b04fcaae6cc09497ab00e5d63a2a2`
- PolicyGuard PDF saved at `raw/references/PolicyGuard.pdf` (1,328,549 bytes, PDF signature checked)
- Common Paper Mutual NDA v1.0 is in the sibling folder `Mutual-NDA`

These weights have not yet been evaluated by us on dev. The `metrics.json` shipped with the model is the uploader's file, not our result.

### 9 December 2026 – Audit of tasks D0 to D9

Checked train and dev only. Test file was not opened.

| File | Documents | Hypotheses |
| --- | --- | --- |
| `raw/contract-nli/train.json` | 423 | 17 |
| `raw/contract-nli/dev.json` | 61 | 17 |

The 17 hypothesis keys skip `nda-6`, `nda-9`, and `nda-14`. Several task-sheet NLI numbers do not match these keys. The corrected starter map is in the priority report. Duration is not a ContractNLI hypothesis. `nda-16` is return or destroy, not duration.

Decision recorded the same day, before any flip result:

- H1 signal: failed-flip error rate is at least 15 percentage points higher than passed-flip error rate, and both groups have at least 30 answers.
- Flat: absolute gap under 5 percentage points.
- Written in `notes/pilot_success_rule.md`.

Working plan: finish a five-rule pipeline on ContractNLI dev (preprocess, baseline, atom map, flip and placebo, H1 and H2). Cut the unlabelled legal rules, the 10 to 15 extra NDAs, CUAD model training, and a full PolicyGuard or LLM rebuild. Details and research impact are in `reports/00_priority_plan.docx`.

Next step: phase D2, preprocess train and dev without touching `raw/`.

### 10 December 2026 – Pre-D2 checks and Phase D2 preprocessing

Python used for preprocessing and Word report generation: 3.15.2 (`python-docx` 1.2.0).

Actions and verified outputs:

- Verified D0/D1 state (`00_priority_plan.docx`, `pilot_success_rule.md`, `schema.md`, all D1 files on disk; `raw/TEST_DO_NOT_OPEN/test.json` untouched). Added sign-off tracker to `notes/schema.md`.
- Inspected `contract-nli-bert/contract_nli/dataset/loader.py`: confirmed it reads `Entailment`, `Contradiction`, and `NotMentioned` directly. Documented format and class balance in `notes/contractnli_format_and_stats.md`.
- Ran `scripts/convert_nli.py`:
  - Split 423 train docs into `train` (372 docs, 6,324 rows) and `calibration` (51 docs, 867 rows, `seed=42` stratified by contradiction count), plus `dev` (61 docs, 1,037 rows). Saved IDs in `processed/splits.json`.
  - Verified all 9,569 evidence spans across train/cal/dev: **0 offset mismatches**. Sampled 50 random spans (`processed/offset_check_50.json`, `seed=42`): **0 mismatches**. Found and logged 1 raw 1-char whitespace span in ContractNLI (`dev:582`, `nda-19`, `span_idx=68`, `[13736, 13737]`).
  - Normalized `normalized_text` beside original `text` in `processed/nli_documents.jsonl` (798,094 repeated space/tab runs collapsed, 484 edge trims, 0 broken-hyphenation joins, 0 CRLF changes). Verified negation word counts identical before and after on all 484 documents.
- Ran `scripts/prepare_mutual_nda.py`: split `Mutual-NDA` cover page + 11 standard-terms sections into 12 stable clause files + `clauses.json` + `full_mutual_nda.txt` under `traps/base/`.
- Ran `scripts/prepare_cuad_subset.py`: extracted 1,303 clauses across 510 CUAD v1 docs for Governing Law (464 clauses, 437 docs), Uncapped Liability (167 clauses, 111 docs), and Cap On Liability (672 clauses, 275 docs) with ±500 char context into `processed/cuad_subset.jsonl` (**0 offset mismatches**).
- Generated `reports/01_d2_preprocessing.docx` via `scripts/write_d2_report.py`.

Next step: phase D3, evaluate `models/span-nli-bert-base` on `dev` only (`results/dev_baseline/`) using `contract-nli-bert/.venv` and export predictions in the shared schema.
