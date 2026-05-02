# SOP-LAB-007: Biosignal Acquisition System Calibration

## Purpose
To define the standard operating procedure for calibrating the BioAcq-9000 biosignal acquisition system used in the BHIV-CT-001 trial and all related HMI laboratory studies.

## Scope
Applies to all laboratory staff operating the BioAcq-9000 at BHIV Research Sites 1–4.

## Frequency
- **Full calibration:** Monthly and after any hardware repair or firmware update.
- **Quick verification:** Before each recording session.
- **Emergency recalibration:** If signal drift > 2% detected mid-session.

---

## Equipment Required
- BioAcq-9000 unit (serial number logged in calibration record)
- Calibration signal generator (BHIV-CAL-001)
- Reference electrode set (Ag/AgCl, impedance < 5 kΩ)
- Oscilloscope (Tektronix TDS2024C or equivalent)
- Calibration log sheet (Form BHIV-CAL-007)

---

## Pre-Calibration Checks
1. Verify BioAcq-9000 firmware version ≥ 4.2.1.
2. Confirm calibration signal generator battery level > 80%.
3. Check electrode impedance — must be < 5 kΩ on all channels. Replace if > 10 kΩ.
4. Ensure ambient temperature is 18–25°C. Do not calibrate outside this range.
5. Confirm no electromagnetic interference sources (MRI, high-voltage equipment) within 5 meters.

---

## Full Calibration Procedure

### Step 1: Baseline Noise Floor
1. Connect all channels to calibration load resistors (10 kΩ).
2. Record 60 seconds of signal with no input.
3. Acceptable noise floor: < 0.5 µV RMS per channel.
4. If any channel exceeds 0.5 µV RMS: isolate channel, check shielding, re-test.

### Step 2: Gain Calibration
1. Apply 1 mV peak-to-peak sine wave at 10 Hz from calibration generator.
2. Verify recorded amplitude is 1.00 ± 0.02 mV on all channels.
3. If deviation > 2%: adjust gain trim (see BioAcq-9000 Service Manual §4.3).

### Step 3: Frequency Response
1. Apply sine waves at: 1 Hz, 10 Hz, 100 Hz, 500 Hz, 1000 Hz.
2. Verify amplitude roll-off matches specification (< 3 dB at 1000 Hz).
3. Any channel failing frequency response: flag for service, do not use in trial.

### Step 4: Timing Accuracy
1. Apply 1-second pulse from calibration generator.
2. Measure recorded pulse duration.
3. Acceptable: 1000 ± 1 ms. If outside range: recalibrate internal clock.

### Step 5: Channel Cross-Talk
1. Apply 1 mV signal to Channel 1 only.
2. Measure signal on all other channels.
3. Acceptable cross-talk: < 0.1% (-60 dB). Fail: isolate affected channel pair.

---

## Post-Calibration
1. Complete Form BHIV-CAL-007 with: date, technician ID, serial numbers, all measured values, pass/fail per step.
2. Affix calibration sticker to unit: date, technician initials, next due date.
3. Upload signed form to BHIV document management system within 24 hours.
4. If any step fails: unit must not be used. Tag with "OUT OF SERVICE — CALIBRATION FAILURE" and notify lab manager.

---

## Acceptance Criteria Summary

| Parameter | Specification | Action if Failed |
|-----------|-------------|-----------------|
| Noise floor | < 0.5 µV RMS | Check shielding |
| Gain accuracy | ±2% | Adjust trim |
| Frequency response | < 3 dB at 1 kHz | Service required |
| Timing accuracy | ±1 ms | Recalibrate clock |
| Cross-talk | < -60 dB | Isolate channel |

---

## References
- BioAcq-9000 User Manual v4.2
- 21 CFR Part 820 (Quality System Regulation)
- ISO 13485:2016 §7.6 (Control of Monitoring and Measuring Equipment)
