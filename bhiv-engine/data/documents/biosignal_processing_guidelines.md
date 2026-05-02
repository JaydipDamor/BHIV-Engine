# Biosignal Processing Guidelines — BHIV Signal Intelligence Framework

## Document ID: BHIV-SIG-003
## Version: 1.4 | Status: Approved

---

## Overview
This document defines the signal processing pipeline standards for all biosignal data acquired in BHIV HMI studies. All processing steps must be deterministic, reproducible, and logged. Non-deterministic processing (e.g., random seeds without fixation) is prohibited in clinical-grade pipelines.

---

## Signal Types and Processing Requirements

### 1. Local Field Potentials (LFP)

**Acquisition:** 1000 Hz, 24-bit ADC, referenced to mastoid electrode.

**Preprocessing pipeline (mandatory order):**
1. Notch filter: 50 Hz and harmonics (Q = 35).
2. Bandpass filter: 1–300 Hz (4th order Butterworth).
3. Artifact rejection: Remove epochs where amplitude > 500 µV (amplifier saturation).
4. Re-referencing: Common average reference (CAR).

**Feature extraction:**
- Beta band power (13–30 Hz): Primary biomarker for Parkinson's motor state.
- Gamma band power (30–100 Hz): Secondary biomarker.
- Phase-amplitude coupling (PAC): Beta phase × Gamma amplitude (Tort MI method).

**Clinical thresholds:**
- Beta power > 35 dB → Flag: ELEVATED_MOTOR_SIGNAL
- Beta power > 50 dB → Flag: CRITICAL_MOTOR_SIGNAL, trigger auto-suspend

### 2. Electromyography (EMG)

**Acquisition:** 500 Hz, referenced to bone landmark.

**Preprocessing:**
1. Bandpass: 20–450 Hz.
2. Full-wave rectification.
3. RMS envelope: 200 ms window, 50 ms step.

**Tremor index:** RMS amplitude of 3–7 Hz component (Parkinsonian tremor band).

**Thresholds:**
- Tremor index > 0.6 RMS → Alert clinician
- Tremor index > 0.9 RMS → Suspend drug delivery, alert immediately

### 3. Accelerometry

**Acquisition:** 100 Hz, 3-axis MEMS accelerometer.

**Processing:**
1. High-pass filter > 0.5 Hz (remove gravity component).
2. Compute resultant vector magnitude.
3. Detect tremor: power spectral density in 3–7 Hz band.

**Threshold:** Resultant > 2.5 m/s² → Alert. > 4.0 m/s² → Stop.

---

## Signal Quality Index (SQI)

Every processed signal epoch must have an SQI computed:

| SQI Score | Meaning | Action |
|-----------|---------|--------|
| 0.9–1.0 | High quality | Use for analysis |
| 0.7–0.9 | Acceptable | Use with caution flag |
| 0.5–0.7 | Poor | Flag for human review, exclude from auto-decisions |
| < 0.5 | Unusable | Discard, log reason, trigger recalibration check |

SQI is computed from: noise floor ratio, electrode impedance, clipping rate, and motion artifact index.

---

## Pipeline Reproducibility Requirements

All signal processing pipelines must:
1. Log software version, filter parameters, and random seed (if any) per session.
2. Produce identical output given identical input (determinism guarantee).
3. Be validated against reference dataset BHIV-REF-001 before clinical use.
4. Version-control all parameter files in the BHIV config repository.

**Prohibited in clinical pipelines:**
- Adaptive filters with unlogged parameter updates.
- ML models without frozen weights and versioned model files.
- Any processing step that produces different output on re-run with same input.

---

## Output Schema (Required)

Every signal processing result must conform to this schema:

```json
{
  "session_id": "string",
  "patient_id": "string (de-identified)",
  "timestamp_utc": "ISO 8601",
  "signal_type": "LFP | EMG | ACCEL",
  "sqi": 0.0–1.0,
  "features": { ... },
  "flags": ["ELEVATED_MOTOR_SIGNAL", ...],
  "requires_human_review": true | false,
  "pipeline_version": "string",
  "processing_log": [ ... ]
}
```

This schema is mandatory. Systems producing free-text signal summaries are not acceptable for clinical use.
