"""
Central configuration for the Clara Agent Pipeline.
Adjust paths and thresholds here without touching pipeline logic.
"""

import os

# -- Paths ------------------------------------------------------------------
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH   = os.path.join(BASE_DIR, "data")
OUTPUT_PATH = os.path.join(BASE_DIR, "outputs", "accounts")
SCHEMA_PATH = os.path.join(BASE_DIR, "schemas")

DEMO_CALLS_DIR       = os.path.join(DATA_PATH, "demo_calls")
ONBOARDING_CALLS_DIR = os.path.join(DATA_PATH, "onboarding_calls")

# -- Pipeline behaviour -----------------------------------------------------
# If True, re-process accounts that already have a v1 output.
FORCE_REPROCESS = False

# Minimum confidence score (0-1) before a field is written vs. flagged unknown.
EXTRACTION_CONFIDENCE_THRESHOLD = 0.5

# -- Emergency keyword catalogue --------------------------------------------
# These drive the rule-based emergency detector in extractor.py.
EMERGENCY_KEYWORDS = [
    "fire", "smoke", "alarm", "sprinkler", "leak", "flooding", "flood",
    "gas", "electrical fault", "power out", "outage", "urgent", "emergency",
    "critical", "immediately", "right now", "burst pipe", "no heat",
    "carbon monoxide", "co alarm", "trip", "tripped",
]

# -- Business hours defaults ------------------------------------------------
# Used when transcripts are ambiguous. Flagged in questions_or_unknowns.
DEFAULT_BUSINESS_HOURS = "Monday–Friday 8 AM – 5 PM"

# -- Voice agent defaults ---------------------------------------------------
DEFAULT_VOICE_STYLE   = "professional, calm, empathetic"
DEFAULT_AGENT_VERSION = "1.0"
