"""
memo_generator.py
-----------------
Assembles the Account Memo JSON from raw extracted fields.

Key principle: never invent missing data. If a field could not be extracted,
it goes into questions_or_unknowns so a human can verify it later.
"""

import json
import os
from datetime import datetime

from config.config import DEFAULT_BUSINESS_HOURS, OUTPUT_PATH


def _is_empty(value) -> bool:
    """Return True if a field has no usable content."""
    if value is None:
        return True
    if isinstance(value, (list, dict)) and len(value) == 0:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def build_memo(account_id: str, extracted: dict, version: str = "v1") -> dict:
    """
    Construct the Account Memo dict from extracted fields.

    Empty or None fields are moved to questions_or_unknowns rather than
    being stored as null values — this makes the output actionable.

    Parameters
    ----------
    account_id  : str   e.g. "account_001"
    extracted   : dict  output of extractor.extract_all_fields()
    version     : str   "v1" or "v2"

    Returns
    -------
    Account Memo dict matching account_memo_schema.json
    """
    questions = []
    notes     = []

    # Fields that must come from extraction or get flagged
    required_fields = [
        "company_name", "business_hours", "office_address",
        "emergency_definition", "emergency_routing_rules",
        "non_emergency_routing_rules",
    ]

    for field in required_fields:
        if _is_empty(extracted.get(field)):
            questions.append(f"Missing: {field} — not found in transcript. Please confirm.")

    # Business hours fallback note
    if _is_empty(extracted.get("business_hours")):
        notes.append(
            f"Business hours not stated in transcript. "
            f"Defaulted to '{DEFAULT_BUSINESS_HOURS}' for prompt generation only."
        )

    memo = {
        "account_id":                account_id,
        "version":                   version,
        "generated_at":              datetime.utcnow().isoformat() + "Z",
        "company_name":              extracted.get("company_name"),
        "business_hours":            extracted.get("business_hours") or DEFAULT_BUSINESS_HOURS,
        "office_address":            extracted.get("office_address"),
        "services_supported":        extracted.get("services_supported") or [],
        "emergency_definition":      extracted.get("emergency_definition"),
        "emergency_routing_rules":   extracted.get("emergency_routing_rules"),
        "non_emergency_routing_rules": extracted.get("non_emergency_routing_rules"),
        "call_transfer_rules":       extracted.get("call_transfer_rules") or [],
        "integration_constraints":   extracted.get("integration_constraints") or [],
        "after_hours_flow_summary":  extracted.get("after_hours_flow_summary"),
        "office_hours_flow_summary": extracted.get("office_hours_flow_summary"),
        "questions_or_unknowns":     questions,
        "notes":                     notes,
    }

    return memo


def save_memo(memo: dict, version: str) -> str:
    """
    Write the memo to disk at:
        outputs/accounts/<account_id>/<version>/memo.json

    Returns the output file path.
    """
    account_id  = memo["account_id"]
    output_dir  = os.path.join(OUTPUT_PATH, account_id, version)
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, "memo.json")
    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(memo, fh, indent=2)

    print(f"[INFO] Memo saved → {output_path}")
    return output_path
