"""
version_manager.py
------------------
Handles the v1 → v2 upgrade cycle.

When an onboarding transcript is processed, this module:
1. Loads the existing v1 memo.
2. Merges new extracted fields into it, preferring non-empty values from v2.
3. Returns a v2 memo dict ready for saving.

The merge strategy is conservative: existing v1 values are only overwritten
when the v2 extraction yields a non-empty result for the same field.
"""

import json
import os
from typing import Optional

from config.config import OUTPUT_PATH


def load_memo(account_id: str, version: str) -> Optional[dict]:
    """
    Load a saved memo from disk for the given account and version.

    Returns None if the file does not exist yet.
    """
    memo_path = os.path.join(OUTPUT_PATH, account_id, version, "memo.json")
    if not os.path.exists(memo_path):
        return None
    with open(memo_path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _is_richer(new_value, old_value) -> bool:
    """
    Return True if new_value carries more information than old_value.
    Lists: new is richer if it has more items.
    Strings: new is richer if it is longer.
    None/empty: never richer.
    """
    if new_value is None:
        return False
    if isinstance(new_value, list) and isinstance(old_value, list):
        return len(new_value) > len(old_value)
    if isinstance(new_value, str) and isinstance(old_value, str):
        return len(new_value.strip()) > len(old_value.strip())
    # For None old values, anything non-None is richer
    if old_value is None and new_value:
        return True
    return False


def merge_memos(v1_memo: dict, v2_extracted: dict) -> dict:
    """
    Produce a v2 memo by merging v2 extracted fields into the v1 memo.

    Rules
    -----
    - Scalar fields: use v2 value if non-empty, otherwise keep v1.
    - List fields:   union of v1 and v2 items (deduplicated).
    - questions_or_unknowns: carry forward any unresolved v1 questions,
      remove items that are now answered in v2.

    Parameters
    ----------
    v1_memo      : dict  the saved v1 memo
    v2_extracted : dict  output of extractor.extract_all_fields() on the onboarding transcript

    Returns
    -------
    Updated memo dict (not yet tagged as v2 — caller sets version field)
    """
    v2_memo = dict(v1_memo)  # shallow copy — we'll replace individual values

    scalar_fields = [
        "company_name", "business_hours", "office_address",
        "emergency_definition", "emergency_routing_rules",
        "non_emergency_routing_rules", "after_hours_flow_summary",
        "office_hours_flow_summary",
    ]

    list_fields = [
        "services_supported", "call_transfer_rules", "integration_constraints",
    ]

    # -- Scalars: prefer v2 when it adds or improves information
    for field in scalar_fields:
        v2_val = v2_extracted.get(field)
        v1_val = v1_memo.get(field)
        if _is_richer(v2_val, v1_val):
            v2_memo[field] = v2_val

    # -- Lists: merge and deduplicate
    for field in list_fields:
        v1_list = v1_memo.get(field) or []
        v2_list = v2_extracted.get(field) or []
        # Use a set on lowercased strings to deduplicate
        seen   = set()
        merged = []
        for item in v1_list + v2_list:
            key = item.lower().strip() if isinstance(item, str) else str(item)
            if key not in seen:
                seen.add(key)
                merged.append(item)
        v2_memo[field] = merged

    # -- Carry forward any unresolved questions
    # A question is considered resolved if its field now has a value
    resolved_fields = {
        f for f in scalar_fields
        if v2_memo.get(f) is not None and v2_memo.get(f) != ""
    }
    old_questions = v1_memo.get("questions_or_unknowns") or []
    still_open = [
        q for q in old_questions
        if not any(field in q for field in resolved_fields)
    ]
    v2_memo["questions_or_unknowns"] = still_open

    return v2_memo
