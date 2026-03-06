# System Architecture

## Overview

The Clara Agent Pipeline is a local, zero-cost automation system that converts raw call transcripts into structured Retell AI voice agent configurations.

It follows a two-stage pipeline model per account, producing versioned outputs that a human reviewer can inspect, correct, and import into Retell.

---

## Design Principles

**No fabricated data.** If a field cannot be reliably extracted from a transcript, it is flagged in `questions_or_unknowns` rather than filled with a default or guess. This keeps configurations honest and reviewable.

**Offline by default.** The core pipeline uses only Python's standard library and regex-based extraction — no LLM API calls, no cloud services, no cost.

**Modular scripts.** Each script has a single, clear responsibility. You can swap out the extractor, add a new output format, or extend the schema without touching the orchestrator.

**Versioned outputs.** Every account has a `v1` (from demo) and `v2` (from onboarding) output directory. Nothing is overwritten — the history is preserved.

---

## Component Responsibilities

```
run_pipeline.py              Orchestrator — discovers accounts and runs pipelines A and B
│
├── transcript_loader.py     Reads .txt files, parses speaker turns
├── extractor.py             Rule-based field extraction (regex + keyword matching)
├── memo_generator.py        Assembles Account Memo JSON, flags unknowns
├── agent_prompt_generator.py Builds Retell agent spec and system prompt
├── version_manager.py       Merges v1 + v2 extractions → updated memo
└── changelog_generator.py   Diffs v1 and v2 memos → Markdown changelog
```

---

## Data Flow

```
data/demo_calls/<id>_demo.txt
        │
        ▼
transcript_loader  →  raw transcript dict
        │
        ▼
extractor          →  extracted field dict (None if not found)
        │
        ▼
memo_generator     →  Account Memo v1 (flagging unknowns)
        │
        ▼
agent_prompt_gen   →  Retell Agent Spec v1
        │
        ▼
outputs/accounts/<id>/v1/
  ├── memo.json
  └── agent_spec.json

──── onboarding transcript arrives ────

data/onboarding_calls/<id>_onboarding.txt
        │
        ▼
transcript_loader  →  raw transcript dict
        │
        ▼
extractor          →  extracted field dict
        │
        ▼
version_manager    →  merge v1 memo + v2 fields → Account Memo v2
        │
        ├── agent_prompt_gen   →  Retell Agent Spec v2
        └── changelog_gen      →  changelog.md (v1 → v2 diff)
        │
        ▼
outputs/accounts/<id>/v2/
  ├── memo.json
  └── agent_spec.json
outputs/accounts/<id>/changelog.md
```

---

## Extraction Strategy

The extractor uses three techniques in combination:

1. **Pattern matching** — targeted regex for phone numbers, addresses, hours formats
2. **Keyword proximity** — find sentences containing domain keywords (emergency, transfer, etc.) and return the most informative match
3. **Keyword lists** — service category detection via a curated keyword map

No NLP library or ML model is required. The patterns are permissive by design — they prefer to surface a rough match for human review over silently dropping data.

---

## Version Merge Logic

When Pipeline B runs:

- **Scalar fields**: v2 value replaces v1 only if v2 is non-empty and longer/richer
- **List fields**: union of v1 and v2 items, deduplicated
- **questions_or_unknowns**: items are dropped if the referenced field now has a value in v2

This ensures onboarding calls can add detail without accidentally erasing data from the demo call.

---

## Output Structure

```
outputs/accounts/
└── account_001/
    ├── v1/
    │   ├── memo.json          Account Memo (demo call)
    │   └── agent_spec.json    Retell Agent Spec v1
    ├── v2/
    │   ├── memo.json          Account Memo (onboarding call)
    │   └── agent_spec.json    Retell Agent Spec v2
    └── changelog.md           Field-level diff v1 → v2
```

---

## Limitations

- Extraction accuracy depends on transcript quality. Heavily informal or fragmented speech reduces pattern match rates.
- Phone number extraction uses a broad US format pattern. Non-US numbers require pattern extension.
- Company name extraction struggles with very short or very generic names.
- There is no confidence score threshold enforced beyond the field being non-empty.

See `docs/pipeline_diagram.md` for a visual representation.
