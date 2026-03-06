# Clara Agent Pipeline

A local, zero-cost automation pipeline that converts messy call transcripts into structured Retell AI voice agent configurations for service businesses.

Built for Clara AI's technical placement assessment.

---

## What It Does

Service businesses like fire protection companies, HVAC contractors, and electrical firms receive inbound calls that need intelligent routing — emergencies to on-call staff, routine requests to scheduling.

This pipeline reads two call transcripts per account (a demo call and an onboarding call), extracts structured operational rules using rule-based parsing, and generates:

- **Account Memo JSON** — a structured summary of the company's call handling rules
- **Retell Agent Spec** — a complete AI voice agent configuration including system prompt, transfer protocol, and failure handling
- **Changelog** — a field-level diff showing what changed between v1 and v2

All outputs are versioned. Nothing is overwritten. No API calls are made.

---

## Quick Start

```bash
git clone https://github.com/your-username/clara-agent-pipeline.git
cd clara-agent-pipeline

# No dependencies to install — uses Python standard library only
python run_pipeline.py
```

Python 3.10+ required.

---

## Project Structure

```
clara-agent-pipeline/
│
├── run_pipeline.py              Main entry point
├── requirements.txt             Dependencies (none required for core pipeline)
│
├── config/
│   └── config.py               Paths, thresholds, keyword lists
│
├── data/
│   ├── demo_calls/              <account_id>_demo.txt
│   └── onboarding_calls/        <account_id>_onboarding.txt
│
├── scripts/
│   ├── transcript_loader.py     Reads and parses transcript files
│   ├── extractor.py             Rule-based field extraction
│   ├── memo_generator.py        Builds Account Memo JSON
│   ├── agent_prompt_generator.py  Generates Retell agent configuration
│   ├── version_manager.py       Handles v1 → v2 merge logic
│   └── changelog_generator.py   Produces Markdown changelogs
│
├── schemas/
│   ├── account_memo_schema.json
│   └── agent_spec_schema.json
│
├── outputs/
│   └── accounts/
│       └── <account_id>/
│           ├── v1/
│           │   ├── memo.json
│           │   └── agent_spec.json
│           ├── v2/
│           │   ├── memo.json
│           │   └── agent_spec.json
│           └── changelog.md
│
├── workflows/
│   └── optional_n8n_workflow.json
│
└── docs/
    ├── architecture.md
    └── pipeline_diagram.md
```

---

## How the Pipeline Works

### Pipeline A — Demo Call → v1

1. Discovers all `_demo.txt` files in `data/demo_calls/`
2. Parses speaker turns from the transcript
3. Extracts structured fields using regex and keyword matching
4. Builds an Account Memo JSON (flagging unknown fields rather than inventing data)
5. Generates a Retell Agent Spec with a templated system prompt
6. Saves to `outputs/accounts/<id>/v1/`

### Pipeline B — Onboarding Call → v2

1. Reads the corresponding `_onboarding.txt` file
2. Extracts fields the same way as Pipeline A
3. Merges with the existing v1 memo (v2 values win only when richer)
4. Generates updated Agent Spec v2
5. Produces a changelog comparing v1 and v2 field by field
6. Saves to `outputs/accounts/<id>/v2/` and writes `changelog.md`

---

## Adding a New Account

1. Add a demo transcript: `data/demo_calls/account_006_demo.txt`
2. Add an onboarding transcript: `data/onboarding_calls/account_006_onboarding.txt`
3. Run `python run_pipeline.py`

The pipeline auto-discovers accounts by filename. No config changes needed.

### Transcript Format

Plain text files with labelled speaker turns:

```
Rep: Hi, can you tell me about your company?
Client: Sure, we are Apex HVAC...
```

Any consistent `Speaker: text` format is supported.

---

## Output Examples

### Account Memo (`v1/memo.json`)

```json
{
  "account_id": "account_001",
  "version": "v1",
  "company_name": "ProFire Solutions",
  "business_hours": "Monday through Friday, 8 AM to 5 PM",
  "emergency_routing_rules": "312-555-0174",
  "services_supported": ["fire alarm inspection", "sprinkler inspection", "emergency response"],
  "questions_or_unknowns": [
    "Missing: office_address — not found in transcript. Please confirm."
  ]
}
```

### Retell Agent Spec (`v1/agent_spec.json`)

```json
{
  "agent_name": "ProFire Solutions Virtual Receptionist",
  "voice_style": "professional, calm, empathetic",
  "system_prompt": "You are a professional AI receptionist for ProFire Solutions...",
  "call_transfer_protocol": {
    "emergency_transfer_target": "312-555-0174",
    "transfer_style": "warm"
  }
}
```

### Changelog (`changelog.md`)

```markdown
### `emergency_routing_rules`

| | Value |
|---|---|
| **Before (v1)** | 312-555-0174 |
| **After (v2)**  | 312-555-0188 |

**Reason:** `emergency_routing_rules` was refined with more detail during the onboarding call.
```

---

## Configuration

Edit `config/config.py` to adjust:

| Setting | Default | Purpose |
|---|---|---|
| `FORCE_REPROCESS` | `False` | Re-run accounts that already have outputs |
| `EMERGENCY_KEYWORDS` | see file | Keywords used to detect emergency context |
| `DEFAULT_BUSINESS_HOURS` | Mon–Fri 8–5 | Fallback when hours not found in transcript |
| `DEFAULT_VOICE_STYLE` | professional, calm | Retell voice style descriptor |

---

## Optional: n8n Automation

A pre-built n8n workflow is included at `workflows/optional_n8n_workflow.json`. It can trigger the pipeline on a schedule and send an email notification when done.

See the file for setup instructions.

---

## Limitations

- **Extraction accuracy** depends on transcript quality. Fragments, heavy jargon, and non-standard formats reduce pattern match rates.
- **Phone number patterns** are tuned for US formats (e.g. 555-555-5555). Non-US numbers may require pattern extension in `extractor.py`.
- **Company name detection** can struggle with short or generic names. Review `questions_or_unknowns` after each run.
- The system does not validate whether extracted phone numbers are reachable.

---

## Suggested Improvements

- **LLM-assisted extraction** (local Ollama model) for ambiguous transcript passages — would increase accuracy without adding cost.
- **Whisper integration** for transcribing audio files directly (already referenced in `requirements.txt`).
- **SQLite audit log** to track pipeline runs, extraction confidence, and human review decisions.
- **jsonschema validation** on output files before saving, to catch malformed memos early.
- **Web review UI** (simple Flask app) for the human review step — highlighting unknowns and letting operators fill gaps before the spec goes live.
- **Retell API push** — once the spec is approved, use Retell's REST API to deploy the agent directly.

---

## Design Decisions

**Why rule-based extraction instead of an LLM?**
The brief required zero cost and full offline operation. Regex patterns are deterministic, auditable, and fast. For a production system, a local LLM layer (Ollama + Llama 3) would be a natural upgrade that maintains the zero-API-cost constraint.

**Why flag unknowns rather than default values?**
An AI voice agent configured with invented data causes real-world failures — wrong transfer numbers, missing emergency routing. Every unknown field surfaces as an explicit question for a human to answer before the spec goes live.

**Why versioned outputs?**
Config changes between demo and onboarding are common. Preserving v1 creates an audit trail and makes rollback straightforward if a v2 change causes problems.

---

## License

MIT
