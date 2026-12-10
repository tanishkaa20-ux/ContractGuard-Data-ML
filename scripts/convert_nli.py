"""Preprocess ContractNLI train and dev sets without touching raw/.

Outputs (under processed/):
- splits.json: document IDs for train, calibration, and dev (test remains locked)
- nli_documents.jsonl: document text, spans, normalized_text, and norm_log
- nli_train.jsonl: shared-schema records for train split
- nli_cal.jsonl: shared-schema records for held-back calibration split
- nli_dev.jsonl: shared-schema records for dev split
- offset_check_50.json: deterministic 50-span offset verification log
- nli_class_balance.json: per-hypothesis label counts across splits

Usage (from contractguard-data root):
    python scripts/convert_nli.py
"""

from __future__ import annotations

import json
import random
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[1]
RAW_NLI = ROOT / "raw" / "contract-nli"
PROCESSED = ROOT / "processed"

LABEL_MAP = {
    "Entailment": "Yes",
    "Contradiction": "No",
    "NotMentioned": "Not mentioned",
}

# Maps ContractNLI hypothesis keys to playbook rule_ids (starter 5-rule focus + remaining keys).
RULE_MAP = {
    "nda-1": "what_counts_as_secret",
    "nda-2": "narrow_inclusion",
    "nda-3": "what_counts_as_secret",
    "nda-4": "purpose_limit",
    "nda-5": "employees_and_advisers",
    "nda-7": "employees_and_advisers",
    "nda-8": "forced_disclosure",
    "nda-10": "secrecy_of_deal",
    "nda-11": "no_license_no_reverse_engineering",
    "nda-12": "usual_exclusions_similar_info",
    "nda-13": "usual_exclusions_similar_info",
    "nda-15": "no_license_no_reverse_engineering",
    "nda-16": "return_copies_retention",
    "nda-17": "return_copies_retention",
    "nda-18": "no_hiring_non_solicitation",
    "nda-19": "survival_of_obligations",
    "nda-20": "return_copies_retention",
}

NEGATION_WORDS = ("no", "not", "never", "neither", "nor", "without", "unless", "except")
NEGATION_RE = re.compile(r"\b(" + "|".join(NEGATION_WORDS) + r")\b", re.IGNORECASE)
HYPHEN_BREAK_RE = re.compile(r"([A-Za-z])-\r?\n([a-z])")
MULTI_SPACE_RE = re.compile(r"[ \t]+")
MULTI_NEWLINE_RE = re.compile(r"\n{3,}")


def count_negations(text: str) -> Dict[str, int]:
    counts = Counter(m.group(1).lower() for m in NEGATION_RE.finditer(text))
    return {w: counts.get(w, 0) for w in NEGATION_WORDS}


def normalize_text(text: str) -> Tuple[str, Dict[str, object]]:
    """Normalize line endings, broken line-wrap hyphenation, and extra whitespace only.

    Never drops negation words or reorders sentences.
    Original document offsets stay anchored to `text`, not `normalized_text`.
    """
    neg_before = count_negations(text)

    crlf_count = text.count("\r\n")
    work = text.replace("\r\n", "\n").replace("\r", "\n")

    work, hyphen_fixes = HYPHEN_BREAK_RE.subn(r"\1\2", work)
    work, space_collapses = MULTI_SPACE_RE.subn(" ", work)
    work, newline_collapses = MULTI_NEWLINE_RE.subn("\n\n", work)
    stripped = work.strip()
    strip_changed = int(len(stripped) != len(work))
    work = stripped

    neg_after = count_negations(work)
    if neg_before != neg_after:
        raise ValueError(f"Negation counts changed during normalization: {neg_before} -> {neg_after}")

    log = {
        "crlf_normalized": crlf_count,
        "hyphen_breaks_joined": hyphen_fixes,
        "whitespace_runs_collapsed": space_collapses,
        "blank_line_runs_collapsed": newline_collapses,
        "edge_whitespace_trimmed": bool(strip_changed),
        "negation_counts_preserved": True,
        "negation_counts": neg_before,
    }
    return work, log


def split_train_calibration(train_docs: List[dict], cal_fraction: float = 0.12, seed: int = 42) -> Tuple[List[int], List[int]]:
    """Split train documents into train and held-back calibration slices, stratified by contradiction count."""
    rng = random.Random(seed)
    buckets: Dict[int, List[int]] = {}
    for doc in train_docs:
        ann = doc["annotation_sets"][0]["annotations"]
        n_contra = sum(1 for v in ann.values() if v["choice"] == "Contradiction")
        bucket = min(n_contra, 3)
        buckets.setdefault(bucket, []).append(doc["id"])

    cal_ids: List[int] = []
    train_ids: List[int] = []
    for bucket in sorted(buckets):
        ids = list(buckets[bucket])
        rng.shuffle(ids)
        n_cal = max(1, round(len(ids) * cal_fraction))
        cal_ids.extend(ids[:n_cal])
        train_ids.extend(ids[n_cal:])

    train_ids.sort()
    cal_ids.sort()
    return train_ids, cal_ids


def build_records(docs: List[dict], split_name: str, hypotheses: List[str]) -> Tuple[List[dict], List[dict], List[dict]]:
    doc_rows: List[dict] = []
    finding_rows: List[dict] = []
    all_evidence_spans: List[dict] = []

    for doc in docs:
        raw_id = doc["id"]
        doc_id = f"{split_name}:{raw_id}"
        text = doc["text"]
        spans = doc["spans"]
        norm_text, norm_log = normalize_text(text)

        doc_rows.append(
            {
                "doc_id": doc_id,
                "raw_id": raw_id,
                "split": split_name,
                "file_name": doc.get("file_name"),
                "document_type": doc.get("document_type"),
                "url": doc.get("url"),
                "text": text,
                "normalized_text": norm_text,
                "norm_log": norm_log,
                "spans": spans,
            }
        )

        annotations = doc["annotation_sets"][0]["annotations"]
        for hyp_key in hypotheses:
            ann = annotations[hyp_key]
            choice = ann["choice"]
            span_indices = ann["spans"]
            evidence_spans = []
            quotes = []

            for span_idx in span_indices:
                start, end = spans[span_idx]
                if not (0 <= start < end <= len(text)):
                    raise ValueError(f"Invalid span bounds at {doc_id} {hyp_key} span_idx={span_idx} ({start}, {end})")
                span_text = text[start:end]
                is_ws_only = not span_text.strip()
                evidence_spans.append({"start": start, "end": end})
                quotes.append(span_text)
                all_evidence_spans.append(
                    {
                        "doc_id": doc_id,
                        "split": split_name,
                        "atom_id": hyp_key,
                        "span_index": span_idx,
                        "start": start,
                        "end": end,
                        "expected_slice": span_text,
                        "length": end - start,
                        "whitespace_only": is_ws_only,
                    }
                )

            non_ws_quotes = [q for q in quotes if q.strip()]
            finding_rows.append(
                {
                    "doc_id": doc_id,
                    "rule_id": RULE_MAP[hyp_key],
                    "atom_id": hyp_key,
                    "side": "receiving",
                    "answer": LABEL_MAP[choice],
                    "evidence_spans": evidence_spans,
                    "quote": non_ws_quotes[0] if non_ws_quotes else (quotes[0] if quotes else ""),
                    "page": None,
                }
            )

    return doc_rows, finding_rows, all_evidence_spans


def compute_class_balance(findings_by_split: Dict[str, List[dict]], hypotheses: List[str], labels_meta: dict) -> dict:
    summary = {}
    for hyp_key in hypotheses:
        entry = {
            "short_description": labels_meta[hyp_key]["short_description"],
            "hypothesis": labels_meta[hyp_key]["hypothesis"],
            "rule_id": RULE_MAP[hyp_key],
            "splits": {},
        }
        for split_name, rows in findings_by_split.items():
            counts = Counter(r["answer"] for r in rows if r["atom_id"] == hyp_key)
            entry["splits"][split_name] = {
                "Yes": counts.get("Yes", 0),
                "No": counts.get("No", 0),
                "Not mentioned": counts.get("Not mentioned", 0),
                "total": sum(counts.values()),
            }
        summary[hyp_key] = entry
    return summary


def write_jsonl(path: Path, rows: List[dict]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)

    with (RAW_NLI / "train.json").open("r", encoding="utf-8") as f:
        raw_train = json.load(f)
    with (RAW_NLI / "dev.json").open("r", encoding="utf-8") as f:
        raw_dev = json.load(f)

    labels_meta = raw_dev["labels"]
    hypotheses = sorted(labels_meta.keys(), key=lambda k: int(k.split("-")[1]))

    train_ids, cal_ids = split_train_calibration(raw_train["documents"], cal_fraction=0.12, seed=42)
    cal_id_set = set(cal_ids)

    train_split_docs = [d for d in raw_train["documents"] if d["id"] not in cal_id_set]
    cal_split_docs = [d for d in raw_train["documents"] if d["id"] in cal_id_set]
    dev_split_docs = raw_dev["documents"]

    train_doc_rows, train_findings, train_ev = build_records(train_split_docs, "train", hypotheses)
    cal_doc_rows, cal_findings, cal_ev = build_records(cal_split_docs, "cal", hypotheses)
    dev_doc_rows, dev_findings, dev_ev = build_records(dev_split_docs, "dev", hypotheses)

    all_doc_rows = train_doc_rows + cal_doc_rows + dev_doc_rows
    doc_text_lookup = {d["doc_id"]: d["text"] for d in all_doc_rows}
    all_evidence = train_ev + cal_ev + dev_ev

    # Verify ALL evidence spans + sample 50 random spans for D2.3 audit log.
    all_mismatches = 0
    for item in all_evidence:
        actual = doc_text_lookup[item["doc_id"]][item["start"]:item["end"]]
        if actual != item["expected_slice"]:
            all_mismatches += 1

    rng = random.Random(42)
    sample_50 = rng.sample(all_evidence, min(50, len(all_evidence)))
    sample_records = []
    sample_mismatches = 0
    for item in sample_50:
        actual = doc_text_lookup[item["doc_id"]][item["start"]:item["end"]]
        matched = actual == item["expected_slice"]
        if not matched:
            sample_mismatches += 1
        sample_records.append(
            {
                "doc_id": item["doc_id"],
                "atom_id": item["atom_id"],
                "span_index": item["span_index"],
                "start": item["start"],
                "end": item["end"],
                "matched": matched,
                "preview": actual[:80],
            }
        )

    assert all_mismatches == 0, f"Found {all_mismatches} evidence offset mismatches!"
    assert sample_mismatches == 0, f"Found {sample_mismatches} sample offset mismatches!"

    # Verify normalized text never altered negation counts
    assert all(d["norm_log"]["negation_counts_preserved"] for d in all_doc_rows)

    write_jsonl(PROCESSED / "nli_documents.jsonl", all_doc_rows)
    write_jsonl(PROCESSED / "nli_train.jsonl", train_findings)
    write_jsonl(PROCESSED / "nli_cal.jsonl", cal_findings)
    write_jsonl(PROCESSED / "nli_dev.jsonl", dev_findings)

    splits_payload = {
        "seed": 42,
        "cal_fraction_target": 0.12,
        "counts": {
            "train": len(train_split_docs),
            "calibration": len(cal_split_docs),
            "dev": len(dev_split_docs),
            "test": "LOCKED (raw/TEST_DO_NOT_OPEN/test.json not accessed)",
        },
        "train_raw_ids": train_ids,
        "calibration_raw_ids": cal_ids,
        "dev_raw_ids": sorted(d["id"] for d in dev_split_docs),
    }
    (PROCESSED / "splits.json").write_text(json.dumps(splits_payload, indent=2), encoding="utf-8")

    ws_only_spans = [
        {
            "doc_id": item["doc_id"],
            "atom_id": item["atom_id"],
            "span_index": item["span_index"],
            "start": item["start"],
            "end": item["end"],
            "repr": repr(item["expected_slice"]),
        }
        for item in all_evidence
        if item["whitespace_only"]
    ]

    offset_payload = {
        "seed": 42,
        "total_evidence_spans_checked": len(all_evidence),
        "total_mismatches": all_mismatches,
        "whitespace_only_evidence_spans": ws_only_spans,
        "random_sample_size": len(sample_records),
        "sample_mismatches": sample_mismatches,
        "samples": sample_records,
    }
    (PROCESSED / "offset_check_50.json").write_text(json.dumps(offset_payload, indent=2), encoding="utf-8")

    class_balance = compute_class_balance(
        {"train": train_findings, "calibration": cal_findings, "dev": dev_findings},
        hypotheses,
        labels_meta,
    )
    (PROCESSED / "nli_class_balance.json").write_text(json.dumps(class_balance, indent=2), encoding="utf-8")

    print(f"Train docs: {len(train_split_docs)} ({len(train_findings)} rows)")
    print(f"Cal docs:   {len(cal_split_docs)} ({len(cal_findings)} rows)")
    print(f"Dev docs:   {len(dev_split_docs)} ({len(dev_findings)} rows)")
    print(f"All evidence spans checked: {len(all_evidence)} (mismatches={all_mismatches}, ws_only={len(ws_only_spans)})")
    print(f"Random 50-span check: {len(sample_records)} (mismatches={sample_mismatches})")


if __name__ == "__main__":
    main()
