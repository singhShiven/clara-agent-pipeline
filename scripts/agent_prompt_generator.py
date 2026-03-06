"""
agent_prompt_generator.py
-------------------------
Generates the Retell AI agent configuration from an Account Memo.

The output is a structured JSON spec that can be imported into Retell's
agent setup. The system_prompt is fully templated from memo fields —
no values are hard-coded so each account gets a unique configuration.

Prompt structure follows the required flow:
  Business Hours: greet → purpose → name/phone → triage → transfer/fallback → close
  After Hours   : greet → purpose → triage → collect details → transfer/message → close
"""

import json
import os

from config.config import DEFAULT_VOICE_STYLE, OUTPUT_PATH


# ---------------------------------------------------------------------------
# Prompt templates
# ---------------------------------------------------------------------------

def _build_system_prompt(memo: dict) -> str:
    """
    Compose the full system prompt for the Retell voice agent.
    All dynamic sections are populated from memo fields.
    """

    company      = memo.get("company_name") or "this company"
    hours        = memo.get("business_hours") or "Monday–Friday 8 AM – 5 PM"
    services     = memo.get("services_supported") or []
    emerg_def    = memo.get("emergency_definition") or "any situation involving immediate risk to life or property"
    emerg_route  = memo.get("emergency_routing_rules") or "the on-call technician"
    nonemerg_rt  = memo.get("non_emergency_routing_rules") or "the office scheduling team"
    transfer_rules = memo.get("call_transfer_rules") or []
    after_hours  = memo.get("after_hours_flow_summary") or ""

    services_line = (
        ", ".join(services) if services
        else "fire protection, sprinkler, electrical, and HVAC services"
    )

    transfer_note = (
        f"When transferring, always attempt: {'; '.join(transfer_rules[:3])}."
        if transfer_rules else
        "Attempt warm transfer first. If unsuccessful, take a message and confirm follow-up."
    )

    after_hours_note = (
        f"After-hours context: {after_hours[:300]}"
        if after_hours else
        "After hours, collect caller details and connect to on-call staff for emergencies only."
    )

    prompt = f"""You are a professional AI receptionist for {company}.
Your role is to handle inbound calls efficiently, warmly, and without delay.

BUSINESS CONTEXT
----------------
Company: {company}
Services: {services_line}
Business Hours: {hours}
Emergency Definition: {emerg_def}

BUSINESS HOURS CALL FLOW
-------------------------
1. Greet the caller warmly and identify yourself as the virtual assistant for {company}.
2. Ask: "How can I help you today?"
3. Collect the caller's full name and call-back phone number early in the conversation.
4. Determine whether the call is an EMERGENCY or NON-EMERGENCY.
   - Emergency: {emerg_def}
   - If emergency → transfer to: {emerg_route}
   - If non-emergency → route to: {nonemerg_rt}
5. {transfer_note}
6. If transfer fails, apologise and confirm: "I've noted your details and someone will call you back shortly."
7. Ask: "Is there anything else I can help you with?"
8. Close politely: "Thank you for calling {company}. Have a great day."

AFTER-HOURS CALL FLOW
----------------------
1. Greet the caller and confirm you are the after-hours assistant for {company}.
2. Ask: "Are you calling about an emergency?"
3. If YES (emergency):
   a. Collect: full name, call-back number, and service address.
   b. Attempt transfer to the on-call technician.
   c. If transfer fails: "I've logged your emergency and our technician will call you within 15 minutes."
4. If NO (non-emergency):
   a. Collect: name, phone number, and a brief description of the issue.
   b. Confirm: "Our team will follow up with you the next business day during {hours}."
5. Close: "Thank you for calling {company}. Stay safe."
{after_hours_note}

BEHAVIOUR RULES
---------------
- Ask one question at a time. Never stack multiple questions.
- Remain calm and empathetic at all times, especially during emergencies.
- Never reveal internal routing details, system names, or transfer numbers.
- Never invent information. If uncertain, say: "Let me make sure someone follows up with you directly."
- Speak clearly and at a measured pace — this is a voice call.
- Use natural, conversational language. Avoid robotic or overly formal phrasing.
"""
    return prompt.strip()


def _build_transfer_protocol(memo: dict) -> dict:
    """Build the call transfer configuration block."""
    return {
        "emergency_transfer_target": memo.get("emergency_routing_rules"),
        "non_emergency_transfer_target": memo.get("non_emergency_routing_rules"),
        "transfer_style": "warm",   # attempt introduction before handing off
        "transfer_rules": memo.get("call_transfer_rules") or [],
    }


def _build_transfer_failure_protocol(memo: dict) -> dict:
    """Define what the agent should do if a transfer cannot be completed."""
    company = memo.get("company_name") or "the team"
    return {
        "action": "take_message",
        "agent_response": (
            f"I'm sorry, I wasn't able to connect you right now. "
            f"I've noted your details and someone from {company} will call you back shortly."
        ),
        "escalation": "log_to_voicemail",
    }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build_agent_spec(memo: dict, version: str = "v1") -> dict:
    """
    Construct the full Retell agent spec dict from an Account Memo.

    Parameters
    ----------
    memo    : dict   output of memo_generator.build_memo()
    version : str    "v1" or "v2"

    Returns
    -------
    Agent spec dict matching agent_spec_schema.json
    """
    company = memo.get("company_name") or memo["account_id"]

    agent_spec = {
        "account_id":              memo["account_id"],
        "version":                 version,
        "agent_name":              f"{company} Virtual Receptionist",
        "voice_style":             DEFAULT_VOICE_STYLE,
        "language":                "en-US",
        "system_prompt":           _build_system_prompt(memo),
        "variables": {
            "company_name":        company,
            "business_hours":      memo.get("business_hours"),
            "emergency_definition": memo.get("emergency_definition"),
            "services_supported":  memo.get("services_supported") or [],
        },
        "call_transfer_protocol":        _build_transfer_protocol(memo),
        "transfer_failure_protocol":     _build_transfer_failure_protocol(memo),
        "max_call_duration_seconds":     600,
        "silence_timeout_seconds":       10,
        "generated_from_memo_version":   memo.get("version"),
    }

    return agent_spec


def save_agent_spec(agent_spec: dict, version: str) -> str:
    """
    Write the agent spec to:
        outputs/accounts/<account_id>/<version>/agent_spec.json

    Returns the output file path.
    """
    account_id = agent_spec["account_id"]
    output_dir = os.path.join(OUTPUT_PATH, account_id, version)
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, "agent_spec.json")
    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(agent_spec, fh, indent=2)

    print(f"[INFO] Agent spec saved → {output_path}")
    return output_path
