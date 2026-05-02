# Clinical Trial Protocol — BHIV-CT-001

## Study Title
Phase II Evaluation of Neural-Interface Assisted Drug Delivery in Parkinson's Disease Patients

## Protocol Version
Version 2.3 | Effective Date: 2024-03-01 | Status: Active

## Overview
This protocol defines procedures for a double-blind, placebo-controlled trial evaluating closed-loop neural stimulation combined with targeted drug delivery for Parkinson's Disease (PD) management. The system uses an implanted Human-Machine Interface (HMI) device to read biosignals and modulate dopamine agonist delivery in real time.

---

## Eligibility Criteria

### Inclusion
- Confirmed PD diagnosis (Hoehn and Yahr Stage 2–4)
- Age 45–75 years
- Stable medication regime for ≥ 3 months prior to enrollment
- Able to provide informed consent
- No prior deep brain stimulation (DBS) surgery

### Exclusion
- Pregnancy or intent to become pregnant
- Active implanted device (pacemaker, cochlear implant)
- Cognitive impairment (MMSE < 24)
- Severe hepatic or renal impairment (eGFR < 30)
- Participation in another interventional trial within 30 days

---

## Biosignal Monitoring Parameters

The HMI device continuously monitors:

| Signal | Sampling Rate | Threshold (Alert) | Threshold (Stop) |
|--------|--------------|-------------------|-----------------|
| Local Field Potential (LFP) | 1000 Hz | Beta power > 35 dB | Beta power > 50 dB |
| EMG (tremor index) | 500 Hz | > 0.6 RMS | > 0.9 RMS |
| Accelerometry | 100 Hz | > 2.5 m/s² | > 4.0 m/s² |
| Skin conductance | 10 Hz | > 15 µS | > 25 µS |

---

## Drug Delivery Protocol

- **Drug:** Apomorphine hydrochloride (continuous subcutaneous infusion)
- **Baseline dose:** 3 mg/hr
- **Adaptive range:** 1–8 mg/hr (modulated by HMI closed-loop algorithm)
- **Maximum daily dose:** 100 mg
- **Auto-suspend trigger:** If tremor index > 0.9 RMS for > 60 seconds, delivery suspends and clinician is alerted.

---

## Adverse Event Reporting

### Classification
- **Grade 1:** Mild — no intervention required. Log in eCRF within 24 hours.
- **Grade 2:** Moderate — medical intervention required. Report to PI within 4 hours.
- **Grade 3:** Severe — hospitalization required. Report to IRB and sponsor within 24 hours.
- **Grade 4:** Life-threatening. Suspend trial arm immediately. Report within 6 hours.
- **Grade 5:** Death. Immediate suspension of all trial arms. Full regulatory reporting.

### Serious Adverse Event (SAE) Procedure
1. Identify and stabilize the patient.
2. Complete SAE form (Form BHIV-SAE-01).
3. Notify Principal Investigator immediately.
4. Submit to IRB within 24 hours.
5. Submit to FDA MedWatch if device-related.

---

## Data Governance
- All biosignal data stored encrypted at rest (AES-256).
- Access limited to: PI, sub-investigators, data manager, sponsor monitor.
- De-identified data only for analysis. Patient ID mapped via secure key held by data manager.
- Data retention: 15 years post study completion per 21 CFR Part 11.
