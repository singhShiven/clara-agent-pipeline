# Changelog — account_005

Generated: 2026-03-06 07:42 UTC
Comparing: **v1** (demo call) → **v2** (onboarding call)

**4 field(s) changed.**

---

### `services_supported`

| | Value |
|---|---|
| **Before (v1)** | fire alarm inspection, HVAC maintenance, emergency response |
| **After (v2)**  | fire alarm inspection, HVAC maintenance, emergency response, fire extinguisher service |

**Reason:** Additional items confirmed during onboarding: fire extinguisher service.

---

### `emergency_definition`

| | Value |
|---|---|
| **Before (v1)** | Rep: What qualifies as an emergency in your world? |
| **After (v2)**  | The agent should say "I have a caller reporting a fire safety emergency at [address], connecting you now."
Rep: Transfer failure for emergencies? |

**Reason:** `emergency_definition` was refined with more detail during the onboarding call.

---

### `call_transfer_rules`

| | Value |
|---|---|
| **Before (v1)** | That's the one we want the AI to transfer to. |
| **After (v2)**  | That's the one we want the AI to transfer to., Rep: Transfer protocol?, Client: Warm transfer for emergencies., The agent should say "I have a caller reporting a fire safety emergency at [address], connecting you now."
Rep: Transfer failure for emergencies? |

**Reason:** Additional items confirmed during onboarding: Rep: Transfer protocol?, Client: Warm transfer for emergencies., The agent should say "I have a caller reporting a fire safety emergency at [address], connecting you now."
Rep: Transfer failure for emergencies?.

---

### `integration_constraints`

| | Value |
|---|---|
| **Before (v1)** | Client: We're on FieldEdge for dispatch and service management. |
| **After (v2)**  | Client: We're on FieldEdge for dispatch and service management., How can I help you today?"
Rep: For FieldEdge integration — what fields are required per call? |

**Reason:** Additional items confirmed during onboarding: How can I help you today?"
Rep: For FieldEdge integration — what fields are required per call?.

---
