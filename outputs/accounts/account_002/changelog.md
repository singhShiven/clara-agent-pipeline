# Changelog — account_002

Generated: 2026-03-06 07:42 UTC
Comparing: **v1** (demo call) → **v2** (onboarding call)

**8 field(s) changed.**

---

### `business_hours`

| | Value |
|---|---|
| **Before (v1)** | Monday through Friday 7:30 AM to 6 PM |
| **After (v2)**  | Monday through Thursday 7:30 AM to 6 PM |

**Reason:** `business_hours` was refined with more detail during the onboarding call.

---

### `emergency_definition`

| | Value |
|---|---|
| **Before (v1)** | The no-heat ones especially we treat as urgent if there are elderly people or children in the home. |
| **After (v2)**  | Client: So our official policy is: no heat when outdoor temps are below 40 degrees, or AC failure when temps are above 95 degrees. |

**Reason:** `emergency_definition` was refined with more detail during the onboarding call.

---

### `emergency_routing_rules`

| | Value |
|---|---|
| **Before (v1)** | _not set_ |
| **After (v2)**  | 512-555-0231 |

**Reason:** `emergency_routing_rules` was unknown after the demo call and has now been confirmed during onboarding.

---

### `call_transfer_rules`

| | Value |
|---|---|
| **Before (v1)** | _empty list_ |
| **After (v2)**  | How can I help you today?"
Rep: For call transfers, warm or cold?, For emergencies, say "I have a customer with a heating or cooling emergency, transferring you now."
Rep: And transfer failure? |

**Reason:** Additional items confirmed during onboarding: How can I help you today?"
Rep: For call transfers, warm or cold?, For emergencies, say "I have a customer with a heating or cooling emergency, transferring you now."
Rep: And transfer failure?.

---

### `integration_constraints`

| | Value |
|---|---|
| **Before (v1)** | Client: We use Housecall Pro for scheduling and invoicing. |
| **After (v2)**  | Client: We use Housecall Pro for scheduling and invoicing., Rep: What data should we collect for Housecall Pro logging? |

**Reason:** Additional items confirmed during onboarding: Rep: What data should we collect for Housecall Pro logging?.

---

### `after_hours_flow_summary`

| | Value |
|---|---|
| **Before (v1)** | Client: We have a technician on call. Rep: After hours for non-emergencies? |
| **After (v2)**  | Client: On-call tech number is still 512-555-0231. Client: Tell them our on-call dispatcher will call back within 20 minutes. Any restrictions on call types the AI shouldn't handle? |

**Reason:** `after_hours_flow_summary` was refined with more detail during the onboarding call.

---

### `office_hours_flow_summary`

| | Value |
|---|---|
| **Before (v1)** | _not set_ |
| **After (v2)**  | Rep: Office hours, any updates? |

**Reason:** `office_hours_flow_summary` was unknown after the demo call and has now been confirmed during onboarding.

---

### `questions_or_unknowns`

| | Value |
|---|---|
| **Before (v1)** | Missing: emergency_routing_rules — not found in transcript. Please confirm. |
| **After (v2)**  | _empty list_ |

**Reason:** `questions_or_unknowns` changed between demo and onboarding.

---
