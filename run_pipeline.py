#!/usr/bin/env python3
"""
run_pipeline.py
---------------
Main entry point for the Clara Agent Pipeline.

Runs two sequential pipelines for every account found in the data directory:

  Pipeline A (demo call → v1 outputs)
    1. Load demo transcript
    2. Extract structured fields
    3. Build Account Memo v1
    4. Generate Retell Agent Spec v1
    5. Save outputs

  Pipeline B (onboarding call → v2 outputs)
    1. Load onboarding transcript
    2. Extract structured fields
    3. Merge with v1 memo → Account Memo v2
    4. Generate Retell Agent Spec v2
    5. Save outputs
    6. Generate changelog (v1 → v2)

Usage
-----
    python run_pipeline.py

Optional flags (edit config/config.py):
    FORCE_REPROCESS = True   re-runs accounts that already have outputs
"""

import sys
import os

# Allow imports from scripts/ and config/ without installing the package
sys.path.insert(0, os.path.dirname(__file__))

from scripts.transcript_loader    import discover_account_ids, load_all_transcripts_for_account
from scripts.extractor            import extract_all_fields
from scripts.memo_generator       import build_memo, save_memo
from scripts.agent_prompt_generator import build_agent_spec, save_agent_spec
from scripts.version_manager      import load_memo, merge_memos
from scripts.changelog_generator  import generate_changelog
from config.config                import OUTPUT_PATH, FORCE_REPROCESS


# ---------------------------------------------------------------------------
# Pipeline A — demo call → v1
# ---------------------------------------------------------------------------

def run_pipeline_a(account_id: str, demo_transcript: dict) -> dict:
    """
    Process a demo call transcript and produce v1 memo + agent spec.

    Returns the saved v1 memo dict.
    """
    print(f"\n[PIPELINE A] {account_id} — demo call → v1")

    # Check if v1 already exists and we're not forcing re-process
    existing_memo = load_memo(account_id, "v1")
    if existing_memo and not FORCE_REPROCESS:
        print(f"[INFO] v1 already exists for {account_id}. Skipping. (Set FORCE_REPROCESS=True to override)")
        return existing_memo

    # 1. Extract
    extracted = extract_all_fields(demo_transcript)

    # 2. Build memo
    memo_v1 = build_memo(account_id, extracted, version="v1")

    # 3. Save memo
    save_memo(memo_v1, "v1")

    # 4. Build and save agent spec
    agent_spec_v1 = build_agent_spec(memo_v1, version="v1")
    save_agent_spec(agent_spec_v1, "v1")

    return memo_v1


# ---------------------------------------------------------------------------
# Pipeline B — onboarding call → v2
# ---------------------------------------------------------------------------

def run_pipeline_b(account_id: str, onboarding_transcript: dict, v1_memo: dict) -> dict:
    """
    Process an onboarding transcript, merge with v1, and produce v2 outputs + changelog.

    Returns the saved v2 memo dict.
    """
    print(f"\n[PIPELINE B] {account_id} — onboarding call → v2")

    # 1. Extract from onboarding transcript
    extracted_v2 = extract_all_fields(onboarding_transcript)

    # 2. Merge v1 + new extraction → v2 memo
    merged = merge_memos(v1_memo, extracted_v2)
    merged["version"] = "v2"

    # 3. Save v2 memo
    save_memo(merged, "v2")

    # 4. Build and save v2 agent spec
    agent_spec_v2 = build_agent_spec(merged, version="v2")
    save_agent_spec(agent_spec_v2, "v2")

    # 5. Generate changelog
    generate_changelog(account_id, v1_memo, merged)

    return merged


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

def run_all():
    """Discover all accounts and run both pipelines for each."""
    account_ids = discover_account_ids()

    if not account_ids:
        print("[ERROR] No account transcripts found in data/. Check demo_calls/ and onboarding_calls/.")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"  Clara Agent Pipeline")
    print(f"  Found {len(account_ids)} account(s): {', '.join(account_ids)}")
    print(f"{'='*60}")

    results = {"success": [], "partial": [], "failed": []}

    for account_id in account_ids:
        print(f"\n{'─'*50}")
        print(f"  Processing: {account_id}")
        print(f"{'─'*50}")

        transcripts = load_all_transcripts_for_account(account_id)
        demo_transcript        = transcripts["demo"]
        onboarding_transcript  = transcripts["onboarding"]

        v1_memo = None

        # -- Pipeline A --
        if demo_transcript:
            try:
                v1_memo = run_pipeline_a(account_id, demo_transcript)
            except Exception as e:
                print(f"[ERROR] Pipeline A failed for {account_id}: {e}")
                results["failed"].append(account_id)
                continue
        else:
            # Try loading existing v1 if demo transcript is missing
            v1_memo = load_memo(account_id, "v1")
            if not v1_memo:
                print(f"[WARN] No demo transcript and no existing v1 for {account_id}. Skipping Pipeline B.")
                results["partial"].append(account_id)
                continue

        # -- Pipeline B --
        if onboarding_transcript and v1_memo:
            try:
                run_pipeline_b(account_id, onboarding_transcript, v1_memo)
                results["success"].append(account_id)
            except Exception as e:
                print(f"[ERROR] Pipeline B failed for {account_id}: {e}")
                results["partial"].append(account_id)
        else:
            print(f"[INFO] No onboarding transcript for {account_id}. Only v1 generated.")
            results["partial"].append(account_id)

    # -- Summary --
    print(f"\n{'='*60}")
    print("  Pipeline Complete — Summary")
    print(f"{'='*60}")
    print(f"  ✓ Fully processed (v1 + v2): {len(results['success'])}  — {results['success']}")
    print(f"  ~ Partial (v1 only):          {len(results['partial'])} — {results['partial']}")
    print(f"  ✗ Failed:                     {len(results['failed'])}  — {results['failed']}")
    print(f"\n  Outputs → {OUTPUT_PATH}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    run_all()
