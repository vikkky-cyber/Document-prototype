# Task 4: Prototype Validation Report

Automated checks verifying `virtual_wiring.json` against `practice-data.csv` and synthetic fault cases.

## Summary Table

| Case | Check | Expected | Observed | Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Virtual pin uniqueness & ADC1 safety | 6 unique pins, 0 conflicts, all analog pins on ADC1 | 6 unique pins, 0 conflicts, 0 non-ADC1 | **PASS** |
| 2 | CSV schema & sensor coverage | 0 missing columns, sensors=['current', 'temperature', 'voltage'] | 0 missing columns, wired=['current', 'temperature', 'voltage'] | **PASS** |
| 3 | 12-bit ADC scaling (values & thresholds) | 24/24 rows within 0.0-3.3V, 0 faults | 24 rows checked, 0 faults | **PASS** |
| 4 | Synthetic over/under-voltage & unmapped sensor | 3/3 synthetic faults caught | 3/3 caught (ADC_OVER_VOLTAGE, ADC_UNDER_VOLTAGE, UNMAPPED_SENSOR) | **PASS** |

## Console Evidence

```text
========================================================================
PROTOTYPE DOCUMENTATION & VIRTUAL WIRING VALIDATION REPORT
========================================================================

[CASE 1] Virtual Pin Uniqueness & ADC1 Safety (virtual_wiring.json)
  Expected : 6 unique pins, 0 conflicts, all 3 analog channels on ADC1
  Observed : 6 total | 6 unique | 0 conflicts | non-ADC1: []
  Result   : PASS

[CASE 2] CSV Schema & Sensor Coverage (practice-data.csv)
  Expected : 0 missing columns | wired sensors match CSV ['current', 'temperature', 'voltage']
  Observed : 0 missing columns [] | wired sensors ['current', 'temperature', 'voltage']
  Result   : PASS

[CASE 3] 12-bit ADC Scaling Bounds (0.0-3.3V | 0-4095 counts)
  Expected : 24/24 rows (values & thresholds) within 0.0-3.3V, 0 faults
  Observed : 24 rows checked | 0 faults
    - current    : 0.297V to 2.376V (raw 369-2948)
    - temperature: 0.920V to 2.640V (raw 1142-3276)
    - voltage    : 0.627V to 2.871V (raw 778-3563)
  Result   : PASS

[CASE 4] Synthetic Hardware-Limit & Unmapped Sensor Faults
  Expected : [('SYN-401', 'ADC_OVER_VOLTAGE'), ('SYN-402', 'ADC_UNDER_VOLTAGE'), ('SYN-403', 'UNMAPPED_SENSOR')]
  Observed : [('SYN-401', 'ADC_OVER_VOLTAGE'), ('SYN-402', 'ADC_UNDER_VOLTAGE'), ('SYN-403', 'UNMAPPED_SENSOR')]
  Result   : PASS

========================================================================
OVERALL STATUS: ALL 4 VALIDATION CASES PASSED
========================================================================
```
