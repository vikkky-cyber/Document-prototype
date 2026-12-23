# Task 4: Simulated Sensor Monitor — Prototype Documentation

## 1. Overview
This document describes the virtual prototype architecture, pin mapping, data flow, and system limitations for the simulated sensor monitor. All inputs and wiring are simulated locally using `practice-data.csv`—no physical hardware is deployed or powered.

## 2. Original-to-Output Workflow
`practice-data.csv` -> `Virtual Sensor Front-End (virtual_wiring.json)` -> `12-bit ADC Scaling Model` -> `Firmware State Logic (NORMAL / ALERT / FAULT)` -> `Validation Report (validate_prototype.py)`

## 3. Virtual Wiring Diagram (ASCII)
```text
                         +-------------------------------+
  [Voltage Sensor] ----->| GPIO34 (ADC1_CH6)             |
  (0-100 V scaled)       |                               |-----> GPIO2  [NORMAL LED]
                         |      Virtual ESP32 MCU        |
  [Current Sensor] ----->| GPIO35 (ADC1_CH7)             |-----> GPIO4  [ALERT Buzzer]
  (0-100 A scaled)       |   (Simulated in Python)       |
                         |                               |-----> GPIO5  [FAULT LED]
  [Temp Sensor]    ----->| GPIO32 (ADC1_CH4)             |
  (-40 to 125 °C)        +-------------------------------+
                                    |
                             Common GND / 3.3V