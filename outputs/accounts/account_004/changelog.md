# Changelog — account_004

Generated: 2026-03-06 07:42 UTC
Comparing: **v1** (demo call) → **v2** (onboarding call)

**7 field(s) changed.**

---

### `company_name`

| | Value |
|---|---|
| **Before (v1)** | AquaGuard Sprinkler Systems |
| **After (v2)**  | adding half-day Saturday now |

**Reason:** `company_name` was refined with more detail during the onboarding call.

---

### `services_supported`

| | Value |
|---|---|
| **Before (v1)** | sprinkler inspection, sprinkler repair, emergency response, new installation |
| **After (v2)**  | sprinkler inspection, sprinkler repair, emergency response, new installation, monitoring |

**Reason:** Additional items confirmed during onboarding: monitoring.

---

### `emergency_definition`

| | Value |
|---|---|
| **Before (v1)** | Client: Active sprinkler leak, a suppression system that's showing a fault, or a system that's been physically damaged. |
| **After (v2)**  | Client: Tell the caller our emergency tech will call back within 15 minutes and to stay on the property if it's a leak situation. |

**Reason:** `emergency_definition` was refined with more detail during the onboarding call.

---

### `call_transfer_rules`

| | Value |
|---|---|
| **Before (v1)** | _empty list_ |
| **After (v2)**  | Rep: Warm or cold transfer for emergencies?, Tell the on-call tech the address before connecting., Rep: Transfer failure?, Client: Thank you, looking forward to going live. |

**Reason:** Additional items confirmed during onboarding: Rep: Warm or cold transfer for emergencies?, Tell the on-call tech the address before connecting., Rep: Transfer failure?, Client: Thank you, looking forward to going live..

---

### `integration_constraints`

| | Value |
|---|---|
| **Before (v1)** | Client: We're looking at Jobber but haven't committed yet., Right now it's mostly spreadsheets and a shared calendar. |
| **After (v2)**  | Client: We're looking at Jobber but haven't committed yet., Right now it's mostly spreadsheets and a shared calendar., We also decided on Jobber — went live last week actually., Rep: Great, so we'll add Jobber as your integration., Is this about an emergency or can I help you schedule a service?"
Rep: For Jobber integration, what data do you need per call?, For after-hours inspection requests specifically, the AI should ask which day of the week they prefer so we can pre-fill the Jobber calendar. |

**Reason:** Additional items confirmed during onboarding: We also decided on Jobber — went live last week actually., Rep: Great, so we'll add Jobber as your integration., Is this about an emergency or can I help you schedule a service?"
Rep: For Jobber integration, what data do you need per call?, For after-hours inspection requests specifically, the AI should ask which day of the week they prefer so we can pre-fill the Jobber calendar..

---

### `after_hours_flow_summary`

| | Value |
|---|---|
| **Before (v1)** | Client: We miss a lot of after-hours calls. Commercial properties have issues outside business hours and they can't reach us fast enough. After-hours non-emergency? |
| **After (v2)**  | Tell the on-call tech the address before connecting. Rep: Any updates to how after-hours non-emergency should be handled? For after-hours inspection requests specifically, the AI should ask which day of the week they prefer so we can pre-fill the Jobber calendar. |

**Reason:** `after_hours_flow_summary` was refined with more detail during the onboarding call.

---

### `office_hours_flow_summary`

| | Value |
|---|---|
| **Before (v1)** | _not set_ |
| **After (v2)**  | Rep: Office hours — still Monday through Friday 7 AM to 4 PM? |

**Reason:** `office_hours_flow_summary` was unknown after the demo call and has now been confirmed during onboarding.

---
