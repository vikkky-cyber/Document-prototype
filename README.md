# Task 4: Prototype Documentation (Virtual Wiring & Limitations)

This repository contains the prototype documentation, virtual pin map, and automated wiring validation for Task 4 of the simulated sensor monitor project. Everything is documented and tested offline without physical hardware deployment.

## Files Included
* `practice-data.csv` – Supplied 24-row practice dataset.
* `data-dictionary.csv` – Supplied column reference.
* `virtual_wiring.json` – Virtual ESP32 pin map (3 analog inputs, 3 digital status outputs, and 12-bit ADC reference).
* `prototype_documentation.md` – Main deliverable covering the workflow, ASCII wiring diagram, pin table, assumptions, and non-deployment limitations.
* `validate_prototype.py` – Automated Python script (standard library only) that runs 4 validation cases against the virtual wiring and dataset.

## How to Run
Requires Python 3.8+ (no external packages needed).

1. Keep `practice-data.csv`, `virtual_wiring.json`, and `validate_prototype.py` in the same folder.
2. Run:
   ```bash
   python validate_prototype.py