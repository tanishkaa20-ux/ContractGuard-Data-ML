# ContractGuard – Data and ML Lab Notes

## Project Details

Project: ContractGuard
Role: Data and ML Lead

## Experiment Log

### Entry 1

Date:
Task:
Dataset:
Model:
Python Version:
Library Versions:
Git Commit Hash:
Actions Performed:
Observations:
Results:



\### Entry – Span NLI BERT Download



Date: 09-12-2026

Task: Downloaded Span NLI BERT repository

Repository: https://github.com/stanfordnlp/contract-nli-bert

Git Commit Hash: 058c56fd62d56897bb4fcfbf1be71b17aee3a79c

Status: Successfully cloned



\## 9 December 2026 – Environment and Model Setup



\- Python version: 3.8.10

\- PyTorch: 1.7.1+cpu

\- Transformers: 4.5.1

\- NumPy: 1.20.1

\- Scikit-learn: 0.24.1

\- Hugging Face Hub: 0.20.3

\- Span NLI BERT repository cloned.

\- Repository commit: 058c56fd62d56897bb4fcfbf1be71b17aee3a79c

\- Pretrained model downloaded from nikotang/span-nli-bert-base.

\- Model weights verified: pytorch\_model.bin (438035308 bytes).

\- ContractNLI train/dev downloaded and verified.

\- Test annotations copied to raw/TEST\_DO\_NOT\_OPEN/ and protected.

\- Transformers dependency-check compatibility adjustment documented.



\## 9 December 2026 – CUAD Dataset and Repository



\- Dataset: CUAD v1

\- Source: https://zenodo.org/records/4595826

\- Archive: CUAD\_v1.zip

\- Archive size: 105.9 MB

\- MD5 checksum: c38f490a984420b8a62600db401fafd5

\- Downloaded archive checksum verified successfully.

\- Dataset extracted under raw/cuad/CUAD\_v1/.

\- Available data folders: full\_contract\_pdf, full\_contract\_txt, label\_group\_xlsx.

\- Selected annotation categories:

&#x20; 1. Governing Law

&#x20; 2. Uncapped Liability (Group 5)

\- CUAD code repository: https://github.com/TheAtticusProject/cuad

\- Repository commit: 67faa0e6023b04fcaae6cc09497ab00e5d63a2a2

\- Original dataset archive preserved.

\- CUAD source files and annotations have not been modified.



\## 9 December 2026 – PolicyGuard Reference Paper



\- Paper: PolicyGuard

\- Source: https://arxiv.org/abs/2606.32004

\- Downloaded PDF: raw/references/PolicyGuard.pdf

\- PDF size: 1,328,549 bytes

\- PDF file signature verified.

\- Original downloaded paper preserved without modification.

