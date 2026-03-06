"""
transcript_loader.py
--------------------
Discovers and loads raw transcript text files from the data directory.

Naming convention expected:
    data/demo_calls/<account_id>_demo.txt
    data/onboarding_calls/<account_id>_onboarding.txt

Each file is plain text. Speaker turns are prefixed with the speaker label,
e.g. "Rep: ..." or "Client: ...".
"""

import os
import re
from pathlib import Path

from config.config import DEMO_CALLS_DIR, ONBOARDING_CALLS_DIR


def _extract_account_id(filename: str) -> str:
    """Pull the account ID from a filename like 'account_003_demo.txt'."""
    match = re.match(r"^(account_\d+)", filename)
    if not match:
        raise ValueError(f"Filename '{filename}' doesn't follow the expected pattern.")
    return match.group(1)


def load_transcript(filepath: str) -> dict:
    """
    Read a single transcript file and return a structured dict.

    Returns
    -------
    {
        "account_id": str,
        "call_type":  "demo" | "onboarding",
        "raw_text":   str,
        "turns":      [{"speaker": str, "text": str}, ...]
    }
    """
    path = Path(filepath)
    filename = path.stem          # e.g. "account_001_demo"
    call_type = "onboarding" if "onboarding" in filename else "demo"
    account_id = _extract_account_id(path.name)

    with open(filepath, "r", encoding="utf-8") as fh:
        raw_text = fh.read()

    turns = _parse_turns(raw_text)

    return {
        "account_id": account_id,
        "call_type":  call_type,
        "raw_text":   raw_text,
        "turns":      turns,
    }


def _parse_turns(raw_text: str) -> list[dict]:
    """
    Split raw transcript text into speaker turns.

    Handles formats like:
        Rep: Hello, how can I help?
        Client: We had a sprinkler leak...
    """
    turns = []
    # Match lines that start with a capitalised speaker label followed by a colon
    pattern = re.compile(r"^([A-Za-z][A-Za-z\s]{0,20}):\s*(.+)$", re.MULTILINE)
    for match in pattern.finditer(raw_text):
        speaker = match.group(1).strip()
        text    = match.group(2).strip()
        turns.append({"speaker": speaker, "text": text})
    return turns


def discover_account_ids() -> list[str]:
    """Return sorted list of unique account IDs found across both call folders."""
    account_ids = set()

    for folder in [DEMO_CALLS_DIR, ONBOARDING_CALLS_DIR]:
        if not os.path.isdir(folder):
            continue
        for filename in os.listdir(folder):
            if filename.endswith(".txt"):
                try:
                    account_id = _extract_account_id(filename)
                    account_ids.add(account_id)
                except ValueError:
                    print(f"[WARN] Skipping unrecognised file: {filename}")

    return sorted(account_ids)


def load_all_transcripts_for_account(account_id: str) -> dict:
    """
    Load both the demo and onboarding transcripts for a given account.

    Returns
    -------
    {
        "demo":       transcript dict | None,
        "onboarding": transcript dict | None
    }
    """
    demo_path       = os.path.join(DEMO_CALLS_DIR,       f"{account_id}_demo.txt")
    onboarding_path = os.path.join(ONBOARDING_CALLS_DIR, f"{account_id}_onboarding.txt")

    result = {"demo": None, "onboarding": None}

    if os.path.exists(demo_path):
        result["demo"] = load_transcript(demo_path)
    else:
        print(f"[WARN] No demo transcript found for {account_id}")

    if os.path.exists(onboarding_path):
        result["onboarding"] = load_transcript(onboarding_path)
    else:
        print(f"[WARN] No onboarding transcript found for {account_id}")

    return result
