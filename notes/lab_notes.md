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
