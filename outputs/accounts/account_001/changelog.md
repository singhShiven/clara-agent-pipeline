# Changelog — account_001

Generated: 2026-03-06 07:42 UTC
Comparing: **v1** (demo call) → **v2** (onboarding call)

**6 field(s) changed.**

---

### `company_name`

| | Value |
|---|---|
| **Before (v1)** | ProFire Solutions |
| **After (v2)**  | the onboarding call for ProFire Solutions |

**Reason:** `company_name` was refined with more detail during the onboarding call.

---

### `services_supported`

| | Value |
|---|---|
| **Before (v1)** | fire alarm inspection, emergency response |
| **After (v2)**  | fire alarm inspection, emergency response, backflow testing, fire extinguisher service |

**Reason:** Additional items confirmed during onboarding: backflow testing, fire extinguisher service.

---

### `emergency_definition`

| | Value |
|---|---|
| **Before (v1)** | Those we treat as life safety issues immediately. |
| **After (v2)**  | Client: Something like — "Thank you for calling ProFire Solutions, your fire and life safety partner. |

**Reason:** `emergency_definition` was refined with more detail during the onboarding call.

---

### `call_transfer_rules`

| | Value |
|---|---|
| **Before (v1)** | _empty list_ |
| **After (v2)**  | Rep: For warm transfers — do you want the agent to announce the caller before connecting?, Client: Yes, always a warm transfer., The agent should say something like "I have a customer with an emergency, connecting you now" before patching through., Rep: And if the transfer fails? |

**Reason:** Additional items confirmed during onboarding: Rep: For warm transfers — do you want the agent to announce the caller before connecting?, Client: Yes, always a warm transfer., The agent should say something like "I have a customer with an emergency, connecting you now" before patching through., Rep: And if the transfer fails?.

---

### `integration_constraints`

| | Value |
|---|---|
| **Before (v1)** | Client: We're on ServiceTitan., We'd want anything integrated to push data into ServiceTitan. |
| **After (v2)**  | Client: We're on ServiceTitan., We'd want anything integrated to push data into ServiceTitan., Rep: What about your ServiceTitan integration — any specific fields you need captured?, Those four go into ServiceTitan for every call. |

**Reason:** Additional items confirmed during onboarding: Rep: What about your ServiceTitan integration — any specific fields you need captured?, Those four go into ServiceTitan for every call..

---

### `after_hours_flow_summary`

| | Value |
|---|---|
| **Before (v1)** | Client: We have an on-call dispatcher at 312-555-0174. And for after-hours non-emergency calls, what should happen? We don't need the AI handling anything complex after hours. |
| **After (v2)**  | We're closed weekends entirely except for emergencies. The new on-call number is 312-555-0188. Any changes to the after-hours flow? If someone calls after hours about a non-emergency inspection, the AI should collect the property address too, not just name and phone. |

**Reason:** `after_hours_flow_summary` was refined with more detail during the onboarding call.

---
