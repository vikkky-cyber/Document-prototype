import csv
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WIRING_FILE = BASE_DIR / "virtual_wiring.json"
DATA_FILE = BASE_DIR / "practice-data.csv"
REPORT_FILE = BASE_DIR / "validation_report.md"

REQUIRED_COLUMNS = {"sample_id", "timestamp", "sensor", "value", "threshold", "status"}


def load_wiring(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing '{path.name}' in {path.parent}")
    with path.open(mode="r", encoding="utf-8") as f:
        return json.load(f)


def load_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing '{path.name}' in {path.parent}")
    with path.open(mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        columns = set(reader.fieldnames or [])
        rows = list(reader)
    return columns, rows


def scale_to_adc(reading, spec, vref, adc_max):
    """Map an engineering reading to virtual pin voltage and raw ADC count."""
    span = spec["max_val"] - spec["min_val"]
    ratio = (reading - spec["min_val"]) / span
    return ratio * vref, round(ratio * adc_max)


def save_report(cases, console_text):
    lines = [
        "# Task 4: Prototype Validation Report",
        "",
        "Automated checks verifying `virtual_wiring.json` against `practice-data.csv` and synthetic fault cases.",
        "",
        "## Summary Table",
        "",
        "| Case | Check | Expected | Observed | Result |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for c in cases:
        lines.append(f"| {c['id']} | {c['name']} | {c['expected']} | {c['observed']} | **{c['status']}** |")

    lines.extend([
        "",
        "## Console Evidence",
        "",
        "```text",
        console_text.strip(),
        "```",
        "",
    ])
    REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")


def main():
    try:
        wiring = load_wiring(WIRING_FILE)
        csv_columns, rows = load_csv(DATA_FILE)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}")
        print("Put virtual_wiring.json, practice-data.csv, and validate_prototype.py in the same folder.")
        sys.exit(1)

    channels = wiring["channels"]
    outputs = wiring["outputs"]
    limits = {ch["sensor"]: ch for ch in channels}
    vref = float(wiring["adc_vref_volts"])
    adc_bits = int(wiring["adc_resolution_bits"])
    adc_max = (2 ** adc_bits) - 1

    output_lines = []

    def log(text=""):
        print(text)
        output_lines.append(text)

    log("=" * 72)
    log("PROTOTYPE DOCUMENTATION & VIRTUAL WIRING VALIDATION REPORT")
    log("=" * 72)

    # Case 1: Unique GPIO pins and ADC1-only analog inputs
    all_pins = [ch["pin"] for ch in channels] + [out["pin"] for out in outputs]
    unique_pins = set(all_pins)
    conflicts = len(all_pins) - len(unique_pins)
    non_adc1 = [ch["pin"] for ch in channels if "ADC1" not in ch["pin"]]
    c1_pass = (len(all_pins) == 6 and conflicts == 0 and len(non_adc1) == 0)

    log("\n[CASE 1] Virtual Pin Uniqueness & ADC1 Safety (virtual_wiring.json)")
    log("  Expected : 6 unique pins, 0 conflicts, all 3 analog channels on ADC1")
    log(f"  Observed : {len(all_pins)} total | {len(unique_pins)} unique | {conflicts} conflicts | non-ADC1: {non_adc1}")
    log(f"  Result   : {'PASS' if c1_pass else 'FAIL'}")

    # Case 2: Required CSV columns and sensor-to-pin coverage
    missing_cols = sorted(REQUIRED_COLUMNS - csv_columns)
    csv_sensors = sorted({(r.get("sensor") or "").strip() for r in rows if (r.get("sensor") or "").strip()})
    wired_sensors = sorted(limits.keys())
    c2_pass = (len(missing_cols) == 0 and csv_sensors == wired_sensors)

    log("\n[CASE 2] CSV Schema & Sensor Coverage (practice-data.csv)")
    log(f"  Expected : 0 missing columns | wired sensors match CSV {csv_sensors}")
    log(f"  Observed : {len(missing_cols)} missing columns {missing_cols} | wired sensors {wired_sensors}")
    log(f"  Result   : {'PASS' if c2_pass else 'FAIL'}")

    # Case 3: 12-bit ADC voltage & raw count bounds across values and thresholds
    faults = []
    sensor_stats = {}

    for r in rows:
        sid = (r.get("sample_id") or "").strip()
        sensor = (r.get("sensor") or "").strip()
        if sensor not in limits:
            faults.append((sid, "UNMAPPED_SENSOR"))
            continue

        spec = limits[sensor]
        try:
            val = float(r["value"])
            thr = float(r["threshold"])
        except (TypeError, ValueError):
            faults.append((sid, "INVALID_NUMBER"))
            continue

        pin_v, raw_cnt = scale_to_adc(val, spec, vref, adc_max)
        thr_v, _ = scale_to_adc(thr, spec, vref, adc_max)

        if not (0.0 <= pin_v <= vref) or not (0.0 <= thr_v <= vref):
            faults.append((sid, "ADC_OUT_OF_RANGE"))
            continue

        sensor_stats.setdefault(sensor, []).append((pin_v, raw_cnt))

    c3_pass = (len(rows) == 24 and len(faults) == 0)

    log(f"\n[CASE 3] {adc_bits}-bit ADC Scaling Bounds (0.0-{vref}V | 0-{adc_max} counts)")
    log("  Expected : 24/24 rows (values & thresholds) within 0.0-3.3V, 0 faults")
    log(f"  Observed : {len(rows)} rows checked | {len(faults)} faults")
    for sensor in sorted(sensor_stats):
        voltages = [item[0] for item in sensor_stats[sensor]]
        counts = [item[1] for item in sensor_stats[sensor]]
        log(f"    - {sensor:<11}: {min(voltages):.3f}V to {max(voltages):.3f}V (raw {min(counts)}-{max(counts)})")
    log(f"  Result   : {'PASS' if c3_pass else 'FAIL'}")

    # Case 4: Synthetic over-voltage, under-voltage, and unmapped sensor checks
    synthetic_rows = [
        {"sample_id": "SYN-401", "sensor": "voltage", "value": "125"},
        {"sample_id": "SYN-402", "sensor": "temperature", "value": "-55"},
        {"sample_id": "SYN-403", "sensor": "pressure", "value": "50"},
    ]
    detected = []
    for sr in synthetic_rows:
        sensor = sr["sensor"]
        if sensor not in limits:
            detected.append((sr["sample_id"], "UNMAPPED_SENSOR"))
            continue
        pin_v, _ = scale_to_adc(float(sr["value"]), limits[sensor], vref, adc_max)
        if pin_v > vref:
            detected.append((sr["sample_id"], "ADC_OVER_VOLTAGE"))
        elif pin_v < 0.0:
            detected.append((sr["sample_id"], "ADC_UNDER_VOLTAGE"))

    expected_syn = [
        ("SYN-401", "ADC_OVER_VOLTAGE"),
        ("SYN-402", "ADC_UNDER_VOLTAGE"),
        ("SYN-403", "UNMAPPED_SENSOR"),
    ]
    c4_pass = (detected == expected_syn)

    log("\n[CASE 4] Synthetic Hardware-Limit & Unmapped Sensor Faults")
    log(f"  Expected : {expected_syn}")
    log(f"  Observed : {detected}")
    log(f"  Result   : {'PASS' if c4_pass else 'FAIL'}")

    all_passed = all([c1_pass, c2_pass, c3_pass, c4_pass])
    log("\n" + "=" * 72)
    log(f"OVERALL STATUS: {'ALL 4 VALIDATION CASES PASSED' if all_passed else 'SOME CASES FAILED'}")
    log("=" * 72)

    summary = [
        {
            "id": 1,
            "name": "Virtual pin uniqueness & ADC1 safety",
            "expected": "6 unique pins, 0 conflicts, all analog pins on ADC1",
            "observed": f"{len(unique_pins)} unique pins, {conflicts} conflicts, {len(non_adc1)} non-ADC1",
            "status": "PASS" if c1_pass else "FAIL",
        },
        {
            "id": 2,
            "name": "CSV schema & sensor coverage",
            "expected": f"0 missing columns, sensors={csv_sensors}",
            "observed": f"{len(missing_cols)} missing columns, wired={wired_sensors}",
            "status": "PASS" if c2_pass else "FAIL",
        },
        {
            "id": 3,
            "name": f"{adc_bits}-bit ADC scaling (values & thresholds)",
            "expected": "24/24 rows within 0.0-3.3V, 0 faults",
            "observed": f"{len(rows)} rows checked, {len(faults)} faults",
            "status": "PASS" if c3_pass else "FAIL",
        },
        {
            "id": 4,
            "name": "Synthetic over/under-voltage & unmapped sensor",
            "expected": "3/3 synthetic faults caught",
            "observed": f"{len(detected)}/3 caught ({', '.join(d[1] for d in detected)})",
            "status": "PASS" if c4_pass else "FAIL",
        },
    ]

    save_report(summary, "\n".join(output_lines))
    print(f"\nSaved deliverable: {REPORT_FILE.name}")


if __name__ == "__main__":
    main()