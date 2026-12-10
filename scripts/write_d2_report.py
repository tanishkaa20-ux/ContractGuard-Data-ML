"""Write the Phase D2 preprocessing report (reports/01_d2_preprocessing.docx).

Run from the contractguard-data root:
    py -3.15 scripts/write_d2_report.py
"""

from __future__ import annotations

import json
import platform
import subprocess
from pathlib import Path

import docx
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "01_d2_preprocessing.docx"


def shade(cell, hex_color: str) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = tc_pr.makeelement(
        qn("w:shd"),
        {qn("w:val"): "clear", qn("w:color"): "auto", qn("w:fill"): hex_color},
    )
    tc_pr.append(shd)


def set_run_font(run, name="Calibri", size=11, bold=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_para(doc, text, size=11, bold=False, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)
    return p


def add_heading_styled(doc, text, level):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        set_run_font(run, size={1: 16, 2: 13, 3: 11}[level], bold=True, color=(0x1F, 0x3A, 0x5F))
    return h


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.autofit = True
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(header)
        set_run_font(run, size=9.5, bold=True, color=(255, 255, 255))
        shade(cell, "1F3A5F")
    for r_i, row in enumerate(rows):
        for c_i, value in enumerate(row):
            cell = table.rows[r_i + 1].cells[c_i]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(value))
            set_run_font(run, size=9.5)
            if r_i % 2 == 1:
                shade(cell, "F4F7FB")
    doc.add_paragraph()
    return table


def build() -> None:
    splits = json.loads((ROOT / "processed" / "splits.json").read_text(encoding="utf-8"))
    offsets = json.loads((ROOT / "processed" / "offset_check_50.json").read_text(encoding="utf-8"))
    balance = json.loads((ROOT / "processed" / "nli_class_balance.json").read_text(encoding="utf-8"))
    cuad_stats = json.loads((ROOT / "processed" / "cuad_subset_stats.json").read_text(encoding="utf-8"))
    clauses = json.loads((ROOT / "traps" / "base" / "clauses.json").read_text(encoding="utf-8"))

    git_head = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], text=True).strip()

    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Cm(1.8)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(1.8)
    sec.right_margin = Cm(1.8)
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)

    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run_font(hdr.add_run("ContractGuard  ·  Data and ML  ·  Phase D2 Report"), size=9, color=(0x5B, 0x6B, 0x7C))

    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run_font(ftr.add_run("10 December 2026  ·  Phase D2 Preprocessing"), size=9, color=(0x5B, 0x6B, 0x7C))

    title = doc.add_paragraph()
    set_run_font(title.add_run("Phase D2 Report: Data Preprocessing & Verification"), size=20, bold=True, color=(0x1F, 0x3A, 0x5F))
    sub = doc.add_paragraph()
    set_run_font(sub.add_run("ContractNLI normalization, splits, offset checks, Mutual NDA clauses, and CUAD subset"), size=11, color=(0x33, 0x3C, 0x47))

    # 1. Task and objective
    add_heading_styled(doc, "1. Task and objective", 1)
    add_para(
        doc,
        "Phase D2 prepares all datasets needed for baseline evaluation (D3), atom mapping (D4), the flip pilot (D5), "
        "and trap construction (D7), while keeping raw/ completely untouched and raw/TEST_DO_NOT_OPEN/test.json locked. "
        "Before D2, we also verified D0.3 (dated H1 cutoffs), D0.4 (shared finding schema and sign-off status), and all D1 downloads.",
    )

    # 2. Work completed
    add_heading_styled(doc, "2. Work completed", 1)
    add_table(
        doc,
        ["Task", "Summary of work completed"],
        [
            ["D0/D1 check", "Confirmed pilot_success_rule.md is complete and dated (9 Dec 2026). Added teammate sign-off tracker to notes/schema.md. Confirmed all D1 files on disk and verified test.json was never opened."],
            ["D2.1 Format check", "Inspected ContractNLI JSON and contract-nli-bert loader.py; confirmed loader.py expects Entailment/Contradiction/NotMentioned directly. Documented schema and class stats in notes/contractnli_format_and_stats.md."],
            ["D2.2–D2.5 NLI convert", "Wrote and ran scripts/convert_nli.py to create train (372 docs), calibration (51 docs), and dev (61 docs) JSONL files in the shared schema, plus nli_documents.jsonl with side-by-side normalized_text."],
            ["D2.3 Offset check", "Verified all 9,569 evidence spans across train/cal/dev plus a deterministic 50-span random sample (seed=42): 0 mismatches."],
            ["D2.4 Normalization", "Collapsed repeated horizontal spaces/tabs only, trimmed edges, preserved all negation words (exact count check), and left original text & offsets untouched."],
            ["D2.6 Class balance", "Computed Yes / No / Not mentioned counts for all 17 hypotheses across train, calibration, and dev."],
            ["D2.7 Mutual NDA", "Split Common Paper Mutual NDA v1.0 cover page and 11 standard terms sections into 12 stable clause files under traps/base/."],
            ["D2.8 CUAD subset", "Extracted Governing Law, Uncapped Liability, and Cap On Liability spans with ±500-char context from CUAD_v1.json into processed/cuad_subset.jsonl."],
        ],
    )

    # 3. Files created or modified
    add_heading_styled(doc, "3. Files created or modified", 1)
    add_table(
        doc,
        ["File", "Action", "Purpose"],
        [
            ["notes/schema.md", "Modified", "Added Backend field-alignment note and teammate sign-off table."],
            ["notes/contractnli_format_and_stats.md", "Created", "D2.1 format spec, BERT loader check, and D2.6 class balance table."],
            ["notes/lab_notes.md", "Modified", "Logged pre-D2 verification and D2 preprocessing runs/outputs."],
            ["scripts/convert_nli.py", "Created", "Automated ContractNLI conversion, split, normalization, and offset check."],
            ["scripts/prepare_mutual_nda.py", "Created", "Splits Common Paper Mutual NDA into traps/base/ clause files."],
            ["scripts/prepare_cuad_subset.py", "Created", "Extracts Governing Law and Liability clauses from CUAD_v1.json."],
            ["scripts/write_d2_report.py", "Created", "Generates this Phase D2 Word report."],
            ["processed/nli_{train,cal,dev}.jsonl", "Created", "Shared-schema ContractNLI finding records per split."],
            ["processed/nli_documents.jsonl", "Created", "Original text, normalized_text, norm_log, and spans for 484 docs."],
            ["processed/splits.json, offset_check_50.json, nli_class_balance.json", "Created", "Split manifest, 50-span offset audit log, and class balance JSON."],
            ["processed/cuad_subset.jsonl, cuad_subset_stats.json", "Created", "1,303 CUAD governing-law/liability clauses and summary stats."],
            ["traps/base/cp_00..11_*.txt, clauses.json, full_mutual_nda.txt", "Created", "12 clean Common Paper Mutual NDA clause files and manifest."],
            ["reports/01_d2_preprocessing.docx", "Created", "This Phase D2 report."],
        ],
    )

    # 4. Tools, libraries and versions
    add_heading_styled(doc, "4. Tools, libraries and versions", 1)
    add_table(
        doc,
        ["Component", "Version / Details"],
        [
            ["Python (preprocessing & reports)", platform.python_version()],
            ["Python (contract-nli-bert .venv)", "3.8.10 (torch 1.7.1+cpu, transformers 4.5.1, numpy 1.20.1, scikit-learn 0.24.1)"],
            ["python-docx", docx.__version__],
            ["Starting Git commit", f"{git_head} (branch main)"],
        ],
    )

    # 5. Commands and implementation details
    add_heading_styled(doc, "5. Commands and implementation details", 1)
    add_para(
        doc,
        "Commands executed from C:\\Users\\Myan Foods\\Documents\\ContractGuard\\contractguard-data:\n"
        "• py -3.15 scripts/convert_nli.py\n"
        "• py -3.15 scripts/prepare_mutual_nda.py\n"
        "• py -3.15 scripts/prepare_cuad_subset.py\n"
        "• py -3.15 scripts/write_d2_report.py",
    )
    add_para(
        doc,
        "Implementation notes: Train/calibration splitting (88%/12%) used seed=42 stratified by per-document Contradiction "
        "counts so rare 'No' examples appear proportionally in calibration. Normalization collapsed horizontal space/tab runs "
        "and trimmed edges only, asserting identical counts of negation words (no, not, never, neither, nor, without, unless, except) "
        "before and after normalization on every document.",
    )

    # 6. Actual outputs, metrics and verification results
    add_heading_styled(doc, "6. Actual outputs, metrics and verification results", 1)
    add_table(
        doc,
        ["Check / Artifact", "Observed Result"],
        [
            ["Train / Calibration / Dev splits", f"{splits['counts']['train']} train (6,324 rows) / {splits['counts']['calibration']} cal (867 rows) / {splits['counts']['dev']} dev (1,037 rows); test LOCKED"],
            ["All ContractNLI evidence spans", f"{offsets['total_evidence_spans_checked']} checked, {offsets['total_mismatches']} mismatches"],
            ["Random 50-span offset audit", f"{offsets['random_sample_size']} sampled (seed=42), {offsets['sample_mismatches']} mismatches"],
            ["Negation preservation", "Passed on all 484 train+cal+dev documents (798,094 whitespace runs collapsed)"],
            ["Common Paper Mutual NDA clauses", f"{len(clauses)} clause files created in traps/base/"],
            ["CUAD subset extraction", f"{cuad_stats['total_extracted_clauses']} clauses across {cuad_stats['total_cuad_documents']} docs (464 governing law, 167 uncapped liability, 672 cap on liability), {cuad_stats['offset_mismatches']} offset mismatches"],
        ],
    )
    add_para(doc, "Starter 7-hypothesis class balance on dev (61 docs = 427 rows):", bold=True, space_after=4)
    starter_keys = ["nda-2", "nda-4", "nda-5", "nda-7", "nda-16", "nda-17", "nda-20"]
    starter_rows = []
    for k in starter_keys:
        b = balance[k]
        s = b["splits"]["dev"]
        starter_rows.append([k, b["rule_id"], b["short_description"], s["Yes"], s["No"], s["Not mentioned"], s["total"]])
    add_table(doc, ["Key", "Rule ID", "Description", "Yes", "No", "Not mentioned", "Total"], starter_rows)

    # 7. Screenshots
    add_heading_styled(doc, "7. Screenshots", 1)
    add_para(doc, "Not applicable. Phase D2 is a command-line data preprocessing and verification phase with no UI changes.")

    # 8. Errors encountered and solutions
    add_heading_styled(doc, "8. Errors encountered and solutions", 1)
    add_table(
        doc,
        ["Error / Quirk Encountered", "Root Cause & Solution"],
        [
            ["ValueError on empty span text at dev:582 nda-19 span_idx=68 (13736, 13737)", "ContractNLI raw dev.json contains one 1-character whitespace evidence annotation (' ') on doc 582 alongside 5 valid spans. Updated convert_nli.py to verify valid bounds (0 <= start < end <= len(text)), log whitespace-only spans explicitly in offset_check_50.json, and select the first non-whitespace span for the primary `quote` preview while preserving original offsets."],
            ["Default `python` resolved to Python 3.12 without python-docx", "Used `py -3.15` (Python 3.15.2), where python-docx 1.2.0 was installed for report generation."],
        ],
    )

    # 9. Limitations and pending work
    add_heading_styled(doc, "9. Limitations and pending work", 1)
    add_para(
        doc,
        "• Backend and Frontend sign-off on notes/schema.md is still pending.\n"
        "• ContractNLI has no page numbers (page=null) and 'No' (Contradiction) is scarce on several hypotheses (e.g. nda-4 has 3 on dev, nda-5 has 2, nda-16 has 2).\n"
        "• raw/contract-nli/test.json sits alongside the locked copy in raw/TEST_DO_NOT_OPEN/test.json; both are ignored until D9.\n"
        "• Models have not yet been evaluated on dev (next phase: D3).",
    )

    # 10. Next steps
    add_heading_styled(doc, "10. Next steps", 1)
    add_para(
        doc,
        "1. Phase D3: Evaluate models/span-nli-bert-base on dev.json only using contract-nli-bert/.venv (CPU) and save predictions/metrics to results/dev_baseline/.\n"
        "2. Compare dev accuracy and Contradiction ('No') F1/accuracy against the ~87.5% baseline and record keep-or-retrain decision.\n"
        "3. Export dev predictions in the shared schema plus 5–10 sample report JSONs for Frontend.",
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"Saved {OUT}")


if __name__ == "__main__":
    build()
