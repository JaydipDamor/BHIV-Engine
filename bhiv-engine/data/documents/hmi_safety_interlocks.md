# HMI Safety Interlock Specification — BHIV-HMI-SAFETY-001

## Version: 2.1 | Status: Approved | Owner: Hardware Safety Team

---

## Purpose
Defines all safety interlocks for the BHIV Human-Machine Interface (HMI) device. An interlock is a hardware or software mechanism that automatically halts or limits system operation when a defined unsafe condition is detected. All interlocks listed here are **mandatory and non-bypassable** except by authorized service personnel with a physical hardware key.

---

## Interlock Hierarchy

```
LEVEL 0 — Hardware kill switch (physical, always overrides software)
LEVEL 1 — Firmware-level interlocks (interrupt-driven, < 1 ms response)
LEVEL 2 — Application-level interlocks (software, < 100 ms response)
LEVEL 3 — Clinical decision support alerts (advisory, requires human action)
```

---

## Level 1 Interlocks (Firmware — Automatic, Immediate)

### IL-1.1: Overcurrent Protection
- **Condition:** Stimulation current > 6 mA on any channel
- **Action:** Immediate open-circuit on all stimulation channels
- **Recovery:** Requires hardware reset by authorized technician
- **Rationale:** Prevents tissue damage from excessive current

### IL-1.2: Charge Density Limit
- **Condition:** Charge density > 30 µC/cm² per phase
- **Action:** Suspend stimulation, log event, alert application layer
- **Recovery:** Automatic after 30 seconds if condition resolves
- **Rationale:** IEC 60601-1 compliance; prevents irreversible electrolysis

### IL-1.3: Battery Critical
- **Condition:** Battery voltage < 3.2V
- **Action:** Suspend non-essential functions, alert clinician, initiate safe shutdown sequence
- **Recovery:** Charge device

### IL-1.4: Temperature Exceeded
- **Condition:** Device surface temperature > 41°C
- **Action:** Suspend all stimulation, log thermal event
- **Recovery:** Automatic when temperature drops below 38°C
- **Rationale:** ISO 14708-1; prevent thermal injury to tissue

---

## Level 2 Interlocks (Application Software)

### IL-2.1: Signal Loss
- **Condition:** No valid biosignal received for > 5 seconds
- **Action:** Suspend closed-loop control, switch to fixed baseline dose, alert clinician
- **Recovery:** Automatic when signal resumes with SQI > 0.7

### IL-2.2: Tremor Threshold Exceeded
- **Condition:** Tremor index > 0.9 RMS sustained for > 60 seconds
- **Action:** Suspend drug delivery, log event with full signal snapshot, notify clinician
- **Recovery:** Requires clinician acknowledgment via HMI dashboard

### IL-2.3: Drug Delivery Limit
- **Condition:** Cumulative daily dose approaches 90 mg (warning) or 100 mg (hard stop)
- **Action (warning):** Alert clinician at 90 mg
- **Action (stop):** Hard suspend at 100 mg. Cannot resume until next calendar day.
- **Recovery:** Automatic at 00:00 UTC

### IL-2.4: Communication Watchdog
- **Condition:** HMI device not reachable by monitoring system for > 2 minutes
- **Action:** Escalate alert to on-call clinician, log communication gap
- **Recovery:** Automatic when communication restored

---

## Level 3 Alerts (Advisory — Requires Human Decision)

| Alert ID | Condition | Message | Required Action |
|----------|-----------|---------|----------------|
| AL-3.1 | Beta power > 35 dB | ELEVATED_MOTOR_SIGNAL | Review LFP trace. Adjust stimulation if needed. |
| AL-3.2 | SQI < 0.7 | SIGNAL_QUALITY_LOW | Check electrode impedance. Recalibrate if > 10 kΩ. |
| AL-3.3 | Adverse event Grade ≥ 2 | ADVERSE_EVENT_DETECTED | Complete SAE form. Notify PI. |
| AL-3.4 | Algorithm confidence < 0.6 | LOW_CONFIDENCE_DECISION | Do not rely on automated recommendation. Manual assessment required. |

---

## Interlock Audit Trail

Every interlock activation must be logged with:
- Timestamp (UTC, millisecond precision)
- Interlock ID
- Trigger value (the exact measured value that triggered it)
- Action taken
- Recovery timestamp and method
- Clinician ID who acknowledged (if applicable)

Audit logs are tamper-evident (cryptographic hash chain) and retained for 15 years per 21 CFR Part 11.

---

## Testing Requirements

All interlocks must be tested:
- On initial device commissioning
- After any firmware update
- Monthly during active trials
- After any interlock activation event

Test results logged in Form BHIV-ILK-TEST-001.
