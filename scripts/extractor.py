"""
extractor.py
------------
Rule-based extraction of structured fields from raw call transcripts.

Strategy
--------
We use regex patterns and keyword lists rather than an LLM, keeping the
pipeline fully offline and zero-cost. Each extractor function targets one
logical field. If extraction yields no confident result, the function
returns None so the memo generator can flag it as an unknown.

All patterns are intentionally permissive — we prefer to surface a rough
match (which humans can verify) over silently dropping data.
"""

import re
from typing import Optional

from config.config import EMERGENCY_KEYWORDS


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------

def _search(pattern: str, text: str, flags: int = re.IGNORECASE) -> Optional[str]:
    """Return the first capture group of a regex match, or None."""
    match = re.search(pattern, text, flags)
    return match.group(1).strip() if match else None


def _find_all(pattern: str, text: str, flags: int = re.IGNORECASE) -> list[str]:
    """Return all non-overlapping matches for a pattern."""
    return [m.strip() for m in re.findall(pattern, text, flags)]


def _sentences_containing(keywords: list[str], text: str) -> list[str]:
    """Return sentences that contain any of the given keywords."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    keyword_pattern = re.compile("|".join(re.escape(k) for k in keywords), re.IGNORECASE)
    return [s for s in sentences if keyword_pattern.search(s)]


# ---------------------------------------------------------------------------
# Field extractors
# ---------------------------------------------------------------------------

def extract_company_name(text: str) -> Optional[str]:
    """
    Look for explicit company name mentions near common framing phrases.
    Example: "we are ProFire Solutions" or "company is Apex HVAC"
    """
    patterns = [
        r"(?:we are|we're|company is|company name is|called|known as|this is)\s+([A-Z][A-Za-z0-9\s&,\.'-]{2,40}?)(?:\.|,|\n|$)",
        r"(?:welcome to|you've reached|thanks for calling)\s+([A-Z][A-Za-z0-9\s&,\.'-]{2,40}?)(?:\.|,|\n|$)",
        r"([A-Z][A-Za-z0-9\s&,\.'-]{2,35}?)\s+(?:Inc\.|LLC|Corp\.|Ltd\.)",
    ]
    for p in patterns:
        result = _search(p, text)
        if result:
            return result.strip(".,")
    return None


def extract_business_hours(text: str) -> Optional[str]:
    """
    Extract operating hours stated in the transcript.
    Handles common variants: '8am to 5pm', '8 AM – 5 PM', '8:00-17:00', etc.
    """
    patterns = [
        # "Monday to Friday, 8am to 5pm"
        r"((?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Mon|Tue|Wed|Thu|Fri|Sat|Sun)"
        r"(?:\s*(?:to|through|–|-)\s*"
        r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Mon|Tue|Wed|Thu|Fri|Sat|Sun))?"
        r"[,\s]+\d{1,2}(?::\d{2})?\s*(?:AM|PM|am|pm)?\s*(?:to|through|–|-)\s*\d{1,2}(?::\d{2})?\s*(?:AM|PM|am|pm))",
        # "open 8 to 5 Monday through Friday"
        r"open\s+(\d{1,2}(?::\d{2})?\s*(?:AM|PM|am|pm)?\s*(?:to|through|–|-)\s*\d{1,2}(?::\d{2})?\s*(?:AM|PM|am|pm)"
        r"(?:[,\s]+(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Mon|Tue|Wed|Thu|Fri|Sat|Sun)"
        r"(?:\s*(?:to|through|–|-)\s*"
        r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Mon|Tue|Wed|Thu|Fri|Sat|Sun))?)?)",
    ]
    for p in patterns:
        result = _search(p, text)
        if result:
            return result
    return None


def extract_office_address(text: str) -> Optional[str]:
    """
    Detect street addresses using a broad US address pattern.
    Example: "123 Main Street, Chicago, IL 60601"
    """
    pattern = (
        r"\b(\d{1,5}\s+[A-Za-z0-9\s]{3,40}?"
        r"(?:Street|St|Avenue|Ave|Boulevard|Blvd|Road|Rd|Drive|Dr|Lane|Ln|Way|Court|Ct|Place|Pl)"
        r"[.,]?\s*[A-Za-z\s]{2,30}?,?\s*[A-Z]{2}\s+\d{5}(?:-\d{4})?)"
    )
    return _search(pattern, text)


def extract_services(text: str) -> list[str]:
    """
    Identify service types mentioned in the transcript from a curated keyword list.
    Returns a deduplicated list of matched service categories.
    """
    service_map = {
        "fire alarm inspection":     ["fire alarm", "alarm inspection", "alarm testing"],
        "sprinkler inspection":      ["sprinkler inspection", "sprinkler test", "sprinkler system"],
        "sprinkler repair":          ["sprinkler repair", "sprinkler leak", "broken sprinkler"],
        "HVAC maintenance":          ["hvac", "heating", "cooling", "air conditioning", "ac unit", "furnace"],
        "electrical inspection":     ["electrical inspection", "electrical test"],
        "electrical repair":         ["electrical repair", "wiring", "circuit", "panel"],
        "emergency response":        ["emergency", "urgent call", "after hours emergency"],
        "backflow testing":          ["backflow", "backflow test", "backflow prevention"],
        "fire extinguisher service": ["extinguisher", "fire extinguisher"],
        "monitoring":                ["monitoring", "monitored system"],
        "new installation":          ["installation", "new system", "install"],
    }
    text_lower = text.lower()
    found = []
    for service, keywords in service_map.items():
        if any(kw in text_lower for kw in keywords):
            found.append(service)
    return found


def extract_emergency_definition(text: str) -> Optional[str]:
    """
    Find sentences where the client or rep explicitly defines what counts
    as an emergency for their business.
    """
    definition_triggers = [
        "emergency is", "we consider", "emergency means",
        "counts as emergency", "qualifies as", "treat as urgent",
        "immediately", "right away", "life safety",
    ]
    sentences = _sentences_containing(definition_triggers, text)
    emergency_sentences = _sentences_containing(EMERGENCY_KEYWORDS, " ".join(sentences) if sentences else text)
    if emergency_sentences:
        # Return the most informative single sentence (longest)
        return max(emergency_sentences, key=len)
    return None


def extract_emergency_routing(text: str) -> Optional[str]:
    """
    Extract how emergency calls should be routed — phone number, on-call pager, etc.
    """
    patterns = [
        r"emergency[^.]*?(?:call|transfer|route|forward|send)[^.]*?(\d[\d\s\-().]{6,15}\d)",
        r"on.call[^.]*?(\d[\d\s\-().]{6,15}\d)",
        r"after.hours[^.]*?(\d[\d\s\-().]{6,15}\d)",
        r"urgent[^.]*?(?:call|ring)[^.]*?(\d[\d\s\-().]{6,15}\d)",
    ]
    for p in patterns:
        result = _search(p, text)
        if result:
            return result.strip()

    # Fallback: find any phone-number-like string near emergency language
    emergency_context = " ".join(_sentences_containing(["emergency", "urgent", "on-call"], text))
    phone = _search(r"(\(?\d{3}\)?[\s\-.]?\d{3}[\s\-.]?\d{4})", emergency_context)
    return phone


def extract_non_emergency_routing(text: str) -> Optional[str]:
    """
    Extract how routine / non-emergency calls should be routed.
    """
    patterns = [
        r"(?:non.emergency|routine|regular|normal|schedule|booking)[^.]*?(\d[\d\s\-().]{6,15}\d)",
        r"(?:office|main line|front desk)[^.]*?(\d[\d\s\-().]{6,15}\d)",
        r"(?:call|contact|reach)[^.]*?(?:office|dispatch|scheduler)[^.]*?(\d[\d\s\-().]{6,15}\d)",
    ]
    for p in patterns:
        result = _search(p, text)
        if result:
            return result.strip()
    return None


def extract_transfer_rules(text: str) -> list[str]:
    """
    Collect any explicit call-transfer instructions mentioned in the transcript.
    """
    trigger_phrases = [
        "transfer", "forward", "route to", "patch through",
        "connect", "warm transfer", "cold transfer",
    ]
    matches = _sentences_containing(trigger_phrases, text)
    # Deduplicate while preserving order
    seen = set()
    unique = []
    for s in matches:
        key = s.lower().strip()
        if key not in seen:
            seen.add(key)
            unique.append(s.strip())
    return unique


def extract_integration_constraints(text: str) -> list[str]:
    """
    Pull out mentions of existing software systems, CRMs, or restrictions.
    """
    system_keywords = [
        "crm", "servicetitan", "jobber", "housecall pro", "fieldedge",
        "connectwise", "salesforce", "calendar", "dispatch software",
        "ticketing", "scheduling system", "database", "portal",
    ]
    sentences = _sentences_containing(system_keywords, text)
    return [s.strip() for s in sentences]


def extract_after_hours_flow(text: str) -> Optional[str]:
    """
    Summarise any after-hours call handling described in the transcript.
    """
    trigger_phrases = [
        "after hours", "after-hours", "outside business hours", "overnight",
        "weekend", "on call", "on-call", "24/7", "24 hours",
    ]
    sentences = _sentences_containing(trigger_phrases, text)
    return " ".join(sentences) if sentences else None


def extract_office_hours_flow(text: str) -> Optional[str]:
    """
    Summarise any in-hours call handling described in the transcript.
    """
    trigger_phrases = [
        "during business hours", "during the day", "office hours",
        "when the office is open", "daytime", "normal hours",
    ]
    sentences = _sentences_containing(trigger_phrases, text)
    return " ".join(sentences) if sentences else None


# ---------------------------------------------------------------------------
# Master extraction function
# ---------------------------------------------------------------------------

def extract_all_fields(transcript: dict) -> dict:
    """
    Run every field extractor against a loaded transcript dict and return
    a raw field dict. Fields that cannot be extracted are set to None.

    Parameters
    ----------
    transcript : dict
        Output of transcript_loader.load_transcript()

    Returns
    -------
    dict of extracted field values (pre-memo format)
    """
    text = transcript["raw_text"]

    print(f"[INFO] Extracting fields for {transcript['account_id']} ({transcript['call_type']})")

    return {
        "company_name":               extract_company_name(text),
        "business_hours":             extract_business_hours(text),
        "office_address":             extract_office_address(text),
        "services_supported":         extract_services(text),
        "emergency_definition":       extract_emergency_definition(text),
        "emergency_routing_rules":    extract_emergency_routing(text),
        "non_emergency_routing_rules":extract_non_emergency_routing(text),
        "call_transfer_rules":        extract_transfer_rules(text),
        "integration_constraints":    extract_integration_constraints(text),
        "after_hours_flow_summary":   extract_after_hours_flow(text),
        "office_hours_flow_summary":  extract_office_hours_flow(text),
    }
