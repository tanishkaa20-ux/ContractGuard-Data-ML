"""Split Common Paper Mutual NDA v1.0 into clean clause files in traps/base/.

Reads from sibling repo ../Mutual-NDA without modifying it.

Usage (from contractguard-data root):
    python scripts/prepare_mutual_nda.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parents[1]
MUTUAL_NDA_DIR = ROOT.parent / "Mutual-NDA"
OUT_DIR = ROOT / "traps" / "base"

SPAN_TAG_RE = re.compile(r"</?span[^>]*>")
BOLD_MD_RE = re.compile(r"\*\*([^*]+)\*\*")
SECTION_RE = re.compile(r"^(\d+)\.\s+\*\*([^*]+)\*\*\.\s*(.+)$")


def clean_inline_markup(text: str) -> str:
    text = SPAN_TAG_RE.sub("", text)
    text = BOLD_MD_RE.sub(r"\1", text)
    return text.strip()


def slugify(title: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    return s


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    cover_raw = (MUTUAL_NDA_DIR / "Mutual-NDA-coverpage.md").read_text(encoding="utf-8")
    terms_raw = (MUTUAL_NDA_DIR / "Mutual-NDA.md").read_text(encoding="utf-8")

    clauses: List[dict] = []

    cover_clean = re.sub(r"</?label>", "", cover_raw).strip()
    cover_file = "cp_00_cover_page.txt"
    (OUT_DIR / cover_file).write_text(cover_clean + "\n", encoding="utf-8")
    clauses.append(
        {
            "clause_id": "cp_00_cover_page",
            "section_number": 0,
            "title": "Cover Page",
            "source_file": "Mutual-NDA/Mutual-NDA-coverpage.md",
            "output_file": cover_file,
            "char_count": len(cover_clean),
            "text": cover_clean,
        }
    )

    for line in terms_raw.splitlines():
        line = line.strip()
        if not line:
            continue
        m = SECTION_RE.match(line)
        if not m:
            continue
        sec_num = int(m.group(1))
        title = m.group(2).strip()
        body = clean_inline_markup(m.group(3))
        full_clause = f"{sec_num}. {title}. {body}"
        clause_id = f"cp_{sec_num:02d}_{slugify(title)}"
        out_file = f"{clause_id}.txt"
        (OUT_DIR / out_file).write_text(full_clause + "\n", encoding="utf-8")
        clauses.append(
            {
                "clause_id": clause_id,
                "section_number": sec_num,
                "title": title,
                "source_file": "Mutual-NDA/Mutual-NDA.md",
                "output_file": out_file,
                "char_count": len(full_clause),
                "text": full_clause,
            }
        )

    full_text = "\n\n".join(c["text"] for c in clauses)
    (OUT_DIR / "full_mutual_nda.txt").write_text(full_text + "\n", encoding="utf-8")
    (OUT_DIR / "clauses.json").write_text(json.dumps(clauses, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Prepared {len(clauses)} Common Paper Mutual NDA clauses in {OUT_DIR}")


if __name__ == "__main__":
    main()
