"""Extract Governing Law and Liability clauses (+ surrounding context) from CUAD v1.

Reads raw/cuad/CUAD_v1/CUAD_v1.json without modifying raw/.
Writes processed/cuad_subset.jsonl and processed/cuad_subset_stats.json.

Usage (from contractguard-data root):
    python scripts/prepare_cuad_subset.py
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]
RAW_CUAD = ROOT / "raw" / "cuad" / "CUAD_v1" / "CUAD_v1.json"
OUT_JSONL = ROOT / "processed" / "cuad_subset.jsonl"
OUT_STATS = ROOT / "processed" / "cuad_subset_stats.json"

CONTEXT_WINDOW = 500


def classify_question(question: str) -> str | None:
    if '"Governing Law"' in question:
        return "governing_law"
    if '"Uncapped Liability"' in question:
        return "uncapped_liability"
    if '"Cap On Liability"' in question:
        return "cap_on_liability"
    return None


def main() -> None:
    OUT_JSONL.parent.mkdir(parents=True, exist_ok=True)
    with RAW_CUAD.open("r", encoding="utf-8") as f:
        cuad = json.load(f)

    rows: List[dict] = []
    docs_per_cat: Dict[str, set] = {
        "governing_law": set(),
        "uncapped_liability": set(),
        "cap_on_liability": set(),
    }
    clause_counts = Counter()
    offset_mismatches = 0

    for doc_idx, entry in enumerate(cuad["data"]):
        title = entry["title"]
        for para in entry["paragraphs"]:
            context = para["context"]
            for qa in para["qas"]:
                category = classify_question(qa["question"])
                if category is None:
                    continue
                if qa.get("is_impossible") or not qa.get("answers"):
                    continue

                docs_per_cat[category].add(title)
                for ans_idx, ans in enumerate(qa["answers"]):
                    text = ans["text"]
                    start = ans["answer_start"]
                    end = start + len(text)
                    if context[start:end] != text:
                        offset_mismatches += 1
                    ctx_start = max(0, start - CONTEXT_WINDOW)
                    ctx_end = min(len(context), end + CONTEXT_WINDOW)
                    surrounding = context[ctx_start:ctx_end]

                    rows.append(
                        {
                            "doc_id": f"cuad:{doc_idx}:{title}",
                            "title": title,
                            "category": category,
                            "rule_group": "governing_law" if category == "governing_law" else "liability",
                            "qa_id": qa["id"],
                            "answer_index": ans_idx,
                            "quote": text,
                            "start": start,
                            "end": end,
                            "context_start": ctx_start,
                            "context_end": ctx_end,
                            "surrounding_context": surrounding,
                        }
                    )
                    clause_counts[category] += 1

    if offset_mismatches != 0:
        raise ValueError(f"CUAD offset mismatches detected: {offset_mismatches}")

    with OUT_JSONL.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    stats = {
        "total_cuad_documents": len(cuad["data"]),
        "total_extracted_clauses": len(rows),
        "context_window_chars": CONTEXT_WINDOW,
        "offset_mismatches": offset_mismatches,
        "clauses_by_category": dict(clause_counts),
        "documents_with_category": {k: len(v) for k, v in docs_per_cat.items()},
    }
    OUT_STATS.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
