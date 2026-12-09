"""Write the D0–D9 priority-plan report.

Run from the contractguard-data root:

    python scripts/write_priority_report.py
"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "00_priority_plan.docx"


def shade(cell, hex_color: str) -> None:
    tc = cell._tePr if hasattr(cell, "_tePr") else cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = tc_pr.makeelement(qn("w:shd"), {
        qn("w:val"): "clear",
        qn("w:color"): "auto",
        qn("w:fill"): hex_color,
    })
    tc_pr.append(shd)


def set_run_font(run, name="Calibri", size=11, bold=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_para(doc, text, style=None, size=11, bold=False, space_after=8):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)
    return p


def add_heading_styled(doc, text, level):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        set_run_font(run, size={1: 18, 2: 14, 3: 12}[level], bold=True, color=(0x1F, 0x3A, 0x5F))
    return h


def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.autofit = True
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(header)
        set_run_font(run, size=10, bold=True, color=(255, 255, 255))
        shade(cell, "1F3A5F")
    for r_i, row in enumerate(rows):
        for c_i, value in enumerate(row):
            cell = table.rows[r_i + 1].cells[c_i]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(str(value))
            set_run_font(run, size=10)
            if r_i % 2 == 1:
                shade(cell, "F4F7FB")
    if col_widths:
        for row in table.rows:
            for i, width in enumerate(col_widths):
                row.cells[i].width = Cm(width)
    doc.add_paragraph()
    return table


def build() -> None:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(1.8)
    section.right_margin = Cm(1.8)
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = header.add_run("ContractGuard  ·  Data and ML  ·  Priority plan")
    set_run_font(run, size=9, color=(0x5B, 0x6B, 0x7C))

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = footer.add_run("9 December 2026  ·  Working plan, not a legal opinion")
    set_run_font(run, size=9, color=(0x5B, 0x6B, 0x7C))

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title.add_run("Priority plan for tasks D0–D9")
    set_run_font(run, size=22, bold=True, color=(0x1F, 0x3A, 0x5F))

    sub = doc.add_paragraph()
    run = sub.add_run("Audit of the Data and ML task sheet against the files already on disk.")
    set_run_font(run, size=12, color=(0x33, 0x3C, 0x47))

    add_heading_styled(doc, "1. Task and objective", 1)
    add_para(
        doc,
        "This report decides which Data and ML tasks are required for a credible research project, "
        "which can be done in a smaller form, and which should wait. The research question is unchanged: "
        "do flip tests and needle tests catch wrong answers that confidence scores and a second opinion miss, "
        "when the amount of human review is held the same?",
    )
    add_para(
        doc,
        "The sources read for this audit were the Master Project Plan, Task Sheets 1, 2 and 3, "
        "notes/lab_notes.md, notes/schema.md, notes/pilot_success_rule.md, the data repository README "
        "and .gitignore, the ContractNLI README, the Span NLI BERT README, the CUAD readme, and the "
        "Common Paper Mutual NDA README. Train and development JSON files were counted. "
        "raw/TEST_DO_NOT_OPEN/test.json was not opened.",
    )

    add_heading_styled(doc, "2. Work completed", 1)
    add_para(doc, "What is already done", size=12, bold=True, space_after=4)
    add_table(
        doc,
        ["Item", "State on 9 December 2026"],
        [
            ["D0 folders", "raw, processed, labels, traps, models, results, notes, scripts all exist. processed, labels, traps, results and scripts were empty."],
            ["D0 notes", "Lab notes existed for the downloads. The pilot success rule had no date and no numeric cutoff."],
            ["D0 schema", "A sample JSON object existed. It was not yet a field specification."],
            ["D1 ContractNLI", "train.json has 423 documents. dev.json has 61 documents. Both have 17 hypotheses. This matches the plan."],
            ["D1 test lock", "test.json is present in raw/TEST_DO_NOT_OPEN/ (2,260,203 bytes). It was not read."],
            ["D1 model code and weights", "contract-nli-bert is cloned. span-nli-bert-base weights are on disk (438,035,308 bytes). We have not run evaluation ourselves."],
            ["D1 other data", "Mutual NDA, CUAD v1 (checksum matched), CUAD code, and the PolicyGuard PDF are on disk."],
            ["D2–D9", "Not started. No processed JSONL, no atom map, no trap files, no experiment results."],
        ],
    )
    add_para(
        doc,
        "A short check of the first spans in train and dev found no empty span text in that sample. "
        "A full 50-span offset check is part of D2, not this audit.",
    )

    add_heading_styled(doc, "3. Files created or modified", 1)
    add_table(
        doc,
        ["File", "Change"],
        [
            ["reports/00_priority_plan.docx", "This report. Created."],
            ["scripts/write_priority_report.py", "Script that builds this report. Created."],
            ["notes/pilot_success_rule.md", "Dated H1 cutoffs added before any flip result."],
            ["notes/schema.md", "Field meanings and ContractNLI label translation added. Teammate sign-off is still pending."],
            ["notes/lab_notes.md", "Download log cleaned up, and this audit recorded with the real document counts."],
        ],
    )
    add_para(
        doc,
        "No file inside raw/ was edited. Model weights were not moved or recommitted. "
        "The test file was not opened.",
    )

    add_heading_styled(doc, "4. Tools, libraries and versions", 1)
    add_table(
        doc,
        ["Tool", "Version used for this audit"],
        [
            ["Python", "3.15.2 (counting and this report). The Span NLI BERT environment remains Python 3.8.10 and is separate."],
            ["pypdf", "7.3.1, used only to read the plan PDFs."],
            ["python-docx", "1.2.0, used to write this report."],
            ["Git", "Git for Windows at C:\\Program Files\\Git\\cmd\\git.exe. The repo is main, one commit ahead of origin/main at the start of this task (75d3dcc)."],
        ],
    )

    add_heading_styled(doc, "5. Commands and implementation details", 1)
    add_para(
        doc,
        "Document counts were computed by loading train.json and dev.json with the Python json module and "
        "counting documents, hypothesis keys, and Entailment / Contradiction / NotMentioned labels. "
        "The test file path was listed by name and size only.",
    )
    add_para(
        doc,
        "The priority decision uses three bins. MUST DO means the project cannot answer the research question "
        "without it. SIMPLIFY means the task stays, but in a smaller form that still checks the claim. "
        "DEFER/CUT means the task is real work in the sheet, and we will not do it in this pass. "
        "Each cut below says what the paper can no longer claim.",
    )

    add_heading_styled(doc, "6. Actual outputs, metrics and verification results", 1)
    add_heading_styled(doc, "6.1 Hypothesis keys do not match the task sheet numbers", 2)
    add_para(
        doc,
        "ContractNLI has 17 hypotheses, but the keys skip nda-6, nda-9 and nda-14. "
        "The task sheet’s suggested grouping (NLI 6, NLI 10 and 11 as “usual exclusions”, NLI 16 as duration) "
        "does not match the hypothesis text. Using those numbers unchanged would test the wrong clauses. "
        "The starter rules below follow the hypothesis text.",
    )
    add_table(
        doc,
        ["Playbook rule", "Use these keys", "What the hypothesis actually says"],
        [
            ["Purpose limit", "nda-4", "Receiving party uses confidential information only for the stated purpose."],
            ["Employees and advisers", "nda-5 and nda-7", "Sharing with employees, and sharing with third parties such as consultants and advisers. There is no nda-6."],
            ["Narrow inclusion (stands in for exclusions)", "nda-2", "Confidential information includes only technical information. This is the exclusion-style question that actually exists, and it has many Contradiction labels."],
            ["Return, copies, retention", "nda-16, nda-17, nda-20", "Return or destroy, allowed copies, and keeping information after the agreement ends. nda-13 is about acquiring similar information, not return."],
            ["Duration", "No ContractNLI key", "Duration is not one of the 17 hypotheses. nda-16 is return or destroy, not a time limit. Duration stays a later parser check, not part of the NLI pilot."],
        ],
    )
    add_para(
        doc,
        "Seven hypotheses on 61 development documents give 427 labelled answers. "
        "That is enough for the plan’s target of about 400 answers, without using the test set.",
    )

    add_heading_styled(doc, "6.2 Class balance that affects the study", 2)
    add_para(
        doc,
        "Contradiction (our “No”) is rare for several starter hypotheses. "
        "On the development set, nda-4 has 3 Contradiction labels, nda-5 has 2, and nda-16 has 2. "
        "nda-2 has 44 and nda-7 has 14. The paper’s own warning applies: “No” is the weak class. "
        "We will report it separately and we will not claim a per-rule error limit.",
    )

    add_heading_styled(doc, "6.3 Priority plan", 2)
    add_table(
        doc,
        ["Phase", "Decision", "What we will actually do"],
        [
            ["D0", "MUST DO, almost done", "Folders exist. Success rule is now dated with a 15 point gap. Schema is written and waiting for teammates. Do not block the pipeline on that signature."],
            ["D1", "MUST DO, already on disk", "Do not download again. Confirm files by count and checksum notes already in the lab log. Leave the test file unread until D9."],
            ["D2", "MUST DO", "Convert train and dev to JSONL in the shared schema, check 50 evidence offsets, keep a 10 percent calibration slice cut from train, record class counts, split the Mutual NDA into stable clauses, and extract only governing-law and liability text from CUAD."],
            ["D3", "MUST DO, simplify the retrain", "Evaluate the downloaded base weights on dev. Keep them if accuracy is within 10 points of the plan’s 87.5 percent figure. Retrain only if they are farther off and a GPU is available. CPU retraining of BERT is not a reasonable use of the remaining time."],
            ["D4", "SIMPLIFY", "Write atom_map_v0.yaml for the four labelled rules above, marked unvalidated. Duration is included as a parser rule with no NLI label. Do not wait for a lawyer before the pilot. The user still needs to contact a lawyer; this assistant cannot send that message."],
            ["D5", "MUST DO", "This is the research bet. Build the answer table, delete cited evidence, run a placebo deletion, apply the written pass rule, spot-check 20 edits, and compute H1 with the cutoffs already fixed."],
            ["D6", "SIMPLIFY", "Write one-page guidelines for the five rules and label two public NDAs (Common Paper plus one development document) as a single annotator. Mark them as one person’s labels."],
            ["D7", "SIMPLIFY", "A small trap set: about three needles, flip and placebo copies, one exception pair, and three duration wordings per relevant rule, plus a golden set of known answers. Enough for Backend’s tests and for H3 and H4."],
            ["D8", "SIMPLIFY", "Reader table is ML-only unless a local language model is already installed. Set a simple confidence cutoff on the calibration slice. Measure how often “No” is wrong. Do not train a CUAD neural finder."],
            ["D9", "MUST DO the comparisons we can compute", "H1 from D5. H2 from the same dev rows (flip lock versus confidence). H3 on the needle files. A small H4 by turning exception text on and off. Open the test file once, at the end, for final numbers only."],
        ],
    )

    add_heading_styled(doc, "6.4 Cuts and the effect on the research", 2)
    add_table(
        doc,
        ["Cut or deferral", "Why it is not essential now", "What the project can no longer claim"],
        [
            ["Full playbook after the five rules, including non-compete, indemnity, forum, transfer, residuals, hidden transfer of ideas, and non-circumvention (D4.7)", "These rules have no ContractNLI labels. Labelling them well is the slow part of the plan.", "No accuracy number for those rules. The paper covers the labelled NDA questions we actually test."],
            ["Law layer and the Delhi High Court example (D4.8)", "Needs a lawyer and the judgment text. It does not change the flip-test measurement.", "No legal-validity claim. Every rule stays marked unvalidated."],
            ["Messaging a lawyer (D4.1)", "A person has to send this. The pipeline should not wait.", "Rules stay drafts. The report must say so."],
            ["Collecting 10 to 15 messy, scanned, one-way and Indian NDAs, plus a photographed scan set (D6.3, D6.4)", "Licences, scanning and double labelling take longer than the core experiment. ContractNLI is already a labelled NDA set.", "No claim that the result holds on scans, Indian NDAs, or messy files. Backend will not have a scan set from this pass."],
            ["Two labellers and Cohen’s kappa (D6.5)", "Needs a second person. Gold ContractNLI labels already support H1.", "No inter-annotator agreement number. Our two extra NDAs are single-annotator drafts."],
            ["Training or downloading a large CUAD model (D8.2)", "The research question is the flip and needle tests, not clause-extraction accuracy. CUAD weights are not on disk. Training DeBERTa needs a GPU we do not have in the current environment (PyTorch 1.7.1+cpu).", "No CUAD model score. Governing law and liability are extracted from the existing CUAD annotations for later use, and are not part of the main accuracy claim."],
            ["Language-model rival and a full PolicyGuard rebuild (D8.1, D9.1)", "PolicyGuard used private data and 95 rules. No local LLM is set up. A fair LLM run also needs redaction, which is Backend’s job.", "We will not claim we beat PolicyGuard or a language model. If time remains we can add a small rules-only baseline and label it as a simplified rebuild."],
            ["Hidden-instruction files, white text, huge files, and a privacy catch-rate set (D7.5, D7.6, D9.5)", "These test the product’s security, not H1–H4. Backend owns the defences.", "No attack-success rate and no redaction catch rate in the Data and ML results."],
            ["A promise that at most 5 percent of violations slip through (D7.8)", "That promise needs at least 45 labelled violations and zero misses. We will not have that for each rule.", "No statistical guarantee. We report error rates and how many cases go to a human."],
            ["Knowledge-format study, chat, and deployment", "The master plan already says to cut these before cutting tests. Deployment is on hold on every task sheet.", "No product-deployment claim."],
        ],
    )

    add_heading_styled(doc, "6.5 H1 cutoff fixed before results", 2)
    add_para(
        doc,
        "On 9 December 2026, before any flip test was run, the decision rule was written into "
        "notes/pilot_success_rule.md. Signal means the failed-flip error rate is at least 15 percentage points "
        "higher than the passed-flip error rate, and both groups have at least 30 answers. "
        "Flat means the absolute gap is under 5 percentage points. Anything in between, or a group smaller "
        "than 30, is inconclusive. These numbers were not taken from the model’s metrics.json file.",
    )

    add_heading_styled(doc, "6.6 What teammates still need from this role", 2)
    add_table(
        doc,
        ["Handoff", "Who needs it", "Plan for it"],
        [
            ["Shared finding schema", "Backend, before their schema work", "notes/schema.md is the proposal. They still need to confirm it."],
            ["Cleaned train and dev JSONL", "Backend and Frontend", "D2, next."],
            ["atom_map_v0.yaml for five rules", "Backend, before the Judge", "D4, after the data format is stable."],
            ["Model folder and dev predictions", "Backend, before the reader", "D3. We hand over the existing weight folder plus our own dev output. CUAD neural weights will not be part of that handoff."],
            ["5 to 10 sample report JSON files", "Frontend", "Built in D3 from real dev predictions, using the shared schema. No “Approved” value."],
            ["Trap set and golden set", "Backend tests", "Small D7 set, with a README that says what each file tests."],
            ["Scan samples", "Backend OCR tests", "Not in this pass. Backend should use text NDAs until a scan set exists."],
        ],
    )

    add_heading_styled(doc, "7. Screenshots", 1)
    add_para(
        doc,
        "No screenshots were taken. This task was a document and data audit, not a user-interface change.",
    )

    add_heading_styled(doc, "8. Errors encountered and their solutions", 1)
    add_table(
        doc,
        ["What happened", "What we did"],
        [
            ["git was not on the PowerShell path.", "Used C:\\Program Files\\Git\\cmd\\git.exe. Git itself is installed."],
            ["The first lab notes file had escaped Markdown characters, so lists and headings did not read cleanly.", "Rewrote the notes in plain Markdown, keeping the same download facts, sizes, hashes and commits."],
            ["The task sheet’s NLI numbers did not match the dataset keys.", "Printed every hypothesis string from dev.json and remapped the five starter rules. Recorded the mismatch here so later scripts do not use the wrong ids."],
        ],
    )

    add_heading_styled(doc, "9. Limitations and pending work", 1)
    add_para(
        doc,
        "This is a plan, not an experiment. No model accuracy has been measured by us yet. "
        "The 87.5 percent figure in the task sheet is the plan’s published baseline, not a number we reproduced. "
        "The metrics.json beside the weights is the uploader’s report. D3 still has to run the model on dev.",
    )
    add_para(
        doc,
        "The schema is not signed by Backend or Frontend. The success-rule cutoffs are a practical bar, "
        "not a formal sample-size calculation. Single-annotator labels, if we add two extra NDAs, "
        "are weaker than ContractNLI’s gold labels. The study will not show that the method works on scans "
        "or on contracts outside this NDA collection.",
    )

    add_heading_styled(doc, "10. Next steps", 1)
    add_para(doc, "Work proceeds in this order, without waiting for another planning round:", space_after=4)
    steps = [
        "D2. Convert train and dev, verify 50 offsets, write the split ids and class counts, prepare Mutual NDA clauses and the CUAD subset.",
        "D3. Evaluate span-nli-bert-base on dev only. Record the keep-or-retrain decision. Export predictions and a few sample finding JSON files.",
        "D4. Write the five-rule atom map and check that it loads with yaml.safe_load.",
        "D5. Run the flip and placebo pilot and apply the cutoff already written down.",
        "Then the small labelling guidelines, the small trap set, and the H2 and H3 comparisons.",
        "Open the test file only when those development results are finished and written up.",
    ]
    for i, step in enumerate(steps, 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(f"{i}. {step}")
        set_run_font(run, size=11)

    add_para(
        doc,
        "Order of magnitude: D2 and the atom map are ordinary scripting. "
        "The long step is D3 and D5, because each flip runs the reader again. "
        "Those runs stay on the development set and on the seven hypotheses named above.",
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
