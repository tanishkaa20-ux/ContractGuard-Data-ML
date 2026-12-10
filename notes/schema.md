# Shared finding schema

Status: proposed by Data and ML on 9 December 2026. Backend and Frontend still need to confirm it. Until they do, every Data and ML export uses this format so the files do not drift.

One JSON object is one answer about one atom in one document.

```json
{
  "doc_id": "NDA_001",
  "rule_id": "purpose_limit",
  "atom_id": "purpose_001",
  "side": "receiving",
  "answer": "Yes",
  "evidence_spans": [
    {
      "start": 100,
      "end": 180
    }
  ],
  "quote": "Confidential information shall only be used...",
  "page": 2
}
```

## Fields

| Field | Meaning |
| --- | --- |
| `doc_id` | Stable document id. For ContractNLI this is the dataset `id` as a string, prefixed with the split name when we need to tell train and dev apart, for example `dev:1`. |
| `rule_id` | Playbook rule, such as `purpose_limit`. |
| `atom_id` | One small question inside that rule. For ContractNLI this is the hypothesis key, such as `nda-4`. |
| `side` | `receiving`, `disclosing`, or `both`. The main study is `receiving`. Other sides are untested unless we say so. |
| `answer` | `Yes`, `No`, or `Not mentioned`. |
| `evidence_spans` | Character offsets into the **original** document text. `start` is inclusive and `end` is exclusive, matching ContractNLI. Empty when nothing was cited. |
| `quote` | The exact characters `text[start:end]` for the cited span. If several spans are cited, `quote` is the first span and the others stay in `evidence_spans`. |
| `page` | Page number when the source file has pages. Use `null` for plain text. |

## Label translation

ContractNLI names are kept in the raw files. Exports use the shared words:

| ContractNLI `choice` | Shared `answer` |
| --- | --- |
| Entailment | Yes |
| Contradiction | No |
| NotMentioned | Not mentioned |

Offsets always refer to the original `text` string. Whitespace cleanup, if any, is stored beside the text. It must not move these offsets.

## Backend alignment note

This 8-field object is the Data & ML export core (Task Sheet 1, D0.4). Backend's full `Finding` model (Task Sheet 2, B1.2) adds engine-stage fields (`party`, `flag`, `severity`, `region`, `reason`, `failed_lock`, `search_log`, `locks`, `suggested_fix`, `fix_status`, `reviewer_state`) on top of these fields.

## Sign-off

| Role | Status | Date |
| --- | --- | --- |
| Data and ML Lead | Confirmed (baseline export format) | 9 December 2026 |
| Backend Lead | Pending confirmation | — |
| Frontend Lead | Pending confirmation | — |
