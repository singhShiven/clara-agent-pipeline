# Pipeline Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                        run_pipeline.py                              │
│                 (discovers accounts, orchestrates)                  │
└────────────────────────────┬────────────────────────────────────────┘
                             │
           ┌─────────────────┴──────────────────┐
           │                                    │
    ┌──────▼──────┐                      ┌──────▼──────┐
    │ PIPELINE A  │                      │ PIPELINE B  │
    │ demo → v1   │                      │ onbrd → v2  │
    └──────┬──────┘                      └──────┬──────┘
           │                                    │
    ┌──────▼──────────────┐            ┌────────▼─────────────┐
    │ transcript_loader   │            │ transcript_loader     │
    │ reads demo .txt     │            │ reads onboarding .txt │
    └──────┬──────────────┘            └────────┬─────────────┘
           │                                    │
    ┌──────▼──────────────┐            ┌────────▼─────────────┐
    │ extractor           │            │ extractor             │
    │ regex + keywords    │            │ regex + keywords       │
    └──────┬──────────────┘            └────────┬─────────────┘
           │                                    │
    ┌──────▼──────────────┐                     │
    │ memo_generator      │            ┌────────▼─────────────┐
    │ builds Account Memo │            │ version_manager       │
    │ flags unknowns      │◄───────────│ merge v1 + v2 fields  │
    └──────┬──────────────┘            └────────┬─────────────┘
           │                                    │
    ┌──────▼──────────────┐            ┌────────▼─────────────┐
    │ agent_prompt_gen    │            │ agent_prompt_gen       │
    │ builds Retell spec  │            │ builds Retell spec v2  │
    └──────┬──────────────┘            └────────┬─────────────┘
           │                                    │
    ┌──────▼──────────────┐            ┌────────▼─────────────┐
    │ outputs/            │            │ changelog_generator   │
    │ accounts/<id>/v1/   │            │ diffs v1 → v2         │
    │  memo.json          │            └────────┬─────────────┘
    │  agent_spec.json    │                     │
    └─────────────────────┘            ┌────────▼─────────────┐
                                       │ outputs/              │
                                       │ accounts/<id>/v2/     │
                                       │  memo.json            │
                                       │  agent_spec.json      │
                                       │ accounts/<id>/        │
                                       │  changelog.md         │
                                       └──────────────────────┘
```

---

## Field Extraction Detail

```
raw transcript text
        │
        ├──► extract_company_name()        regex: "we are X", "you've reached X"
        ├──► extract_business_hours()      regex: day-of-week + time patterns
        ├──► extract_office_address()      regex: US street address format
        ├──► extract_services()            keyword map: 11 service categories
        ├──► extract_emergency_definition() keyword proximity: emergency language
        ├──► extract_emergency_routing()   regex: phone numbers near "emergency"
        ├──► extract_non_emergency_routing() regex: phones near "office/schedule"
        ├──► extract_transfer_rules()      keyword proximity: "transfer/forward"
        ├──► extract_integration_constraints() keyword: CRM / software names
        ├──► extract_after_hours_flow()    keyword proximity: "after hours"
        └──► extract_office_hours_flow()   keyword proximity: "business hours"
```

---

## Version Merge Logic

```
v1_memo fields                v2_extracted fields
      │                              │
      └──────────► merge ◄───────────┘
                     │
                     ▼
            ┌────────────────────┐
            │ scalar fields:     │  v2 wins if non-empty and longer
            │ list fields:       │  union + deduplication
            │ questions_or_unkn: │  remove resolved, carry forward open
            └────────────────────┘
                     │
                     ▼
                  v2_memo
```
