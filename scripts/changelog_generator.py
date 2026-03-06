"""
changelog_generator.py
-----------------------
Compares v1 and v2 memos and produces a human-readable changelog.

The changelog is written as a Markdown file at:
    outputs/accounts/<account_id>/changelog.md

Each changed field is recorded with its old value, new value, and a
plain-English reason inferred from the change type.
"""

import os
from datetime import datetime

from config.config import OUTPUT_PATH


def _value_summary(value) -> str:
    """Render a field value as a readable string for the changelog."""
    if value is None:
        return "_not set_"
    if isinstance(value, list):
        return ", ".join(str(v) for v in value) if value else "_empty list_"
    return str(value).strip() or "_empty_"


def _infer_reason(field: str, old_val, new_val) -> str:
    """
    Produce a plain-English reason for why a field changed.
    This is a heuristic — it covers the most common cases.
    """
    if old_val is None and new_val is not None:
        return f"`{field}` was unknown after the demo call and has now been confirmed during onboarding."
    if isinstance(new_val, list) and isinstance(old_val, list):
        added = [v for v in new_val if v not in old_val]
        if added:
            return f"Additional items confirmed during onboarding: {', '.join(str(a) for a in added)}."
    if isinstance(new_val, str) and isinstance(old_val, str):
        if len(new_val) > len(old_val):
            return f"`{field}` was refined with more detail during the onboarding call."
        return f"`{field}` was updated based on onboarding information."
    return f"`{field}` changed between demo and onboarding."


def _values_differ(v1, v2) -> bool:
    """Return True if the two values represent a meaningful change."""
    if type(v1) != type(v2):
        return True
    if isinstance(v1, list):
        return sorted(str(x) for x in v1) != sorted(str(x) for x in v2)
    return v1 != v2


# Fields to track in the changelog (metadata fields are excluded)
TRACKED_FIELDS = [
    "company_name", "business_hours", "office_address",
    "services_supported", "emergency_definition",
    "emergency_routing_rules", "non_emergency_routing_rules",
    "call_transfer_rules", "integration_constraints",
    "after_hours_flow_summary", "office_hours_flow_summary",
    "questions_or_unknowns",
]


def generate_changelog(account_id: str, v1_memo: dict, v2_memo: dict) -> str:
    """
    Compare v1 and v2 memos field by field and write a Markdown changelog.

    Parameters
    ----------
    account_id : str
    v1_memo    : dict
    v2_memo    : dict

    Returns
    -------
    Path to the written changelog file.
    """
    changes = []
    for field in TRACKED_FIELDS:
        v1_val = v1_memo.get(field)
        v2_val = v2_memo.get(field)
        if _values_differ(v1_val, v2_val):
            changes.append({
                "field":     field,
                "old_value": v1_val,
                "new_value": v2_val,
                "reason":    _infer_reason(field, v1_val, v2_val),
            })

    lines = [
        f"# Changelog — {account_id}",
        "",
        f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
        f"Comparing: **v1** (demo call) → **v2** (onboarding call)",
        "",
        f"**{len(changes)} field(s) changed.**",
        "",
    ]

    if not changes:
        lines.append("No changes detected between v1 and v2.")
    else:
        lines.append("---")
        lines.append("")
        for change in changes:
            lines.append(f"### `{change['field']}`")
            lines.append("")
            lines.append(f"| | Value |")
            lines.append(f"|---|---|")
            lines.append(f"| **Before (v1)** | {_value_summary(change['old_value'])} |")
            lines.append(f"| **After (v2)**  | {_value_summary(change['new_value'])} |")
            lines.append("")
            lines.append(f"**Reason:** {change['reason']}")
            lines.append("")
            lines.append("---")
            lines.append("")

    output_dir  = os.path.join(OUTPUT_PATH, account_id)
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "changelog.md")

    with open(output_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    print(f"[INFO] Changelog saved → {output_path}")
    return output_path
