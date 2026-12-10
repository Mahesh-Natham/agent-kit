---
name: embedded-hardware-and-iot
description: Use when building or modifying ESP32/STM32 firmware, replacing Blynk or cloud IoT, integrating Modbus/LabVIEW hardware, or building MATLAB/Simulink/Simscape digital twins.
metadata:
  category: technique
  triggers: esp32 firmware, replace blynk, ocpp website, offline-first mcu, udp auto-discovery, arduino ide error, modbus nextion, stm32cubeide, simulink digital twin
---

# Embedded Hardware & IoT Firmware Craft (Living Skill)

> **Purpose:** Nail reliable, offline-safe hardware firmware and PC/web bridges on the **first attempt** by inspecting the actual codebase first, asking key architecture questions upfront, and avoiding known MCU toolchain pitfalls.
> **Continuous Improvement:** As new sessions cover BMS, Modbus, LabVIEW, or other controllers, merge those hardware patterns into new sections here instead of creating separate firmware skills.

---

## Step 1: Codebase Inspection & Upfront Intake Questions
Before proposing or editing firmware:
1. **Inspect All Versions First:** Check if `V1` and `V2` (or multiple branches/sketches) exist, read `include/globals.h` to get exact variable names, and check pinouts/phase count.
2. **Ask Only What's Ambiguous (`ask_question`):**
   - Which firmware version (`V1` vs `V2`) is active?
   - **Protocol Depth:** Full standard protocol compliance (e.g., OCPP 1.6J/2.0.1) **vs.** lean JSON communication replicating existing controls? *(Default to lean JSON/WebSocket when Mahesh says "basic communication, good website".)*
   - **Connectivity & Discovery:** Separate Node/PC server (works across network/remotely) vs. ESP32-hosted AP/local page? Flash-once **UDP Auto-Discovery** vs. static IP?
   - **Hardware Configurability:** Which COM ports, Modbus register addresses, scaling factors, and power/V/I caps must be externalized in `.ini`/JSON config?
   - **Offline Fallback:** What safe behavior should happen if WiFi/server or GUI-to-engine TCP link drops?

---

## Step 2: Proven Architecture Patterns

### Pattern A: Offline-First ESP32-WROOM-32 + Lean WebSocket Bridge (Blynk Replacement)
*Distilled from `EV_Charger_V2` migration:*
1. **Strict Non-Blocking Boot & Loop:**
   - **Never** block `setup()` or `loop()` with `while (WiFi.status() != WL_CONNECTED)` retry loops, long `delay()` waits, or blocking `Blynk.begin()`.
   - Call `WiFi.mode(WIFI_STA); WiFi.begin(SSID, PASS);` and immediately attach hardware timers and enter `loop()`.
   - Real-time safety/control tasks (10 kHz ADC sampling, CP PWM, EVSE state machine, relay switching, Modbus RTU, Nextion display updates) MUST execute unconditionally whether WiFi or the remote server is connected or not.
   - Guard all network/socket logic with `if (!isWiFiConnected()) { ... return; }` and non-blocking `millis()` reconnect intervals.
2. **Lean JSON-over-WebSocket Bridge:**
   - Use a lightweight Node.js (`express` + `ws`) bridge with `/ws/charger` (MCU) and `/ws/ui` (browser) rather than heavy protocol stacks when only basic telemetry & control are needed.
   - Map legacy virtual pins cleanly to JSON keys (e.g., `ocppEnabled`, `relayControlSwitch`, `currentLimit` server→MCU; `voltage`, `current`, `frequency`, `energy`, `status`, `relayOn` MCU→server).
3. **Flash-Once UDP Auto-Discovery (Zero Hardcoded IPs):**
   - Never require re-flashing the ESP32 when moving between laptops/WiFi routers.
   - Pair a UDP broadcast responder on the server (e.g., port `3001`, replying `EVSE_SERVER:<port>` to `DISCOVER_EVSE_SERVER`) with non-blocking `WiFiUDP` discovery on the ESP32 before `webSocket.begin(discoveredHost, ...)`.

### Pattern B: PC/LabVIEW Power Electronics Control & Config-Driven Hardware
*Distilled from `PV_Emulator_v2` (QMH engine + programmable DC-DC converter + desktop GUI):*
1. **Never Hardcode Registers, Ports, or Ratings:**
   - Externalize COM port, baud rate, Modbus register addresses, scaling (`×100` / `/100`), and converter voltage/current/power safety limits into an editable config file (e.g., `PVEmulator.ini`), so swapping converters or scaling from 1 kW → 2 kW+ requires zero code changes.
   - Enforce conservative hardware safety margins (e.g., `2%` headroom + `Vin >= Voc + headroom`, watchdog auto-`OUTPUT OFF` on TCP disconnect or `MaxCommErrors`).
2. **Prove Core Control Loop Before Logging or Extras:**
   - Verify the core physics/control loop on live hardware (e.g., I-V curve, load-line intersection, CV/CC `Mode Select` preventing `I_set = 0 A` open-circuit lockup and transient voltage dips) **before** building CSV logging or secondary UI features.
3. **LabVIEW Honesty & Visual Screenshot Coaching:**
   - **Never** generate dummy/stub `.vi` binaries or leave unlinked `.lvproj` entries ("Not Loaded" / empty block diagrams with only `error in`/`error out`).
   - When guiding Mahesh directly in LabVIEW from uploaded screenshots, trace dataflow **left to right with concrete numeric examples**, explicitly naming Formula Node variables, shift-register edge wiring, True/False case branches, and Connector Pane terminals.
4. **Efficiency Rule (No Throwaway Script Spam):**
   - Never write repetitive one-off check scripts every turn; build **one parameterized verification script** when repeated validation is needed.

### Pattern C: STM32CubeIDE Firmware & Live Expressions Debugging
*Distilled from `EV-Emulator` (`NUCLEO-L476RG` Control Pilot):*
- **Verify CubeMX Wiring:** Check immediately whether `Core/Src/main.c` actually initializes and calls custom modules (fresh `.ioc` projects often leave `cp_controller.c` unwired). Remove unused scaffolding cleanly rather than leaving dead hooks.
- **Single-Struct Live Expressions:** Group control inputs, ADC/PWM measurements, and loop execution timing into one global struct (e.g., `g_cp`) so the user can inspect and tune everything in STM32CubeIDE **Live Expressions** from one watch item.

### Pattern D: MATLAB / Simulink / Simscape Digital Twins
*Distilled from `HYDROSYS_4812_Simulink` & `ECE 560` Simulink models:*
1. **Use Official Skills & Clean Bus Routing:** Check/install MathWorks skills when needed. Keep the top-level Simulink canvas uncluttered using **`Mux`/`Demux` command & telemetry buses**, **color-coded local `Goto`/`From` tags**, **shaded Simulink Areas**, and **enlarged vector-masked subsystems** (`IconUnits = 'normalized'`) with generous spacing so text never overlaps ports or borders.
2. **Pre-Flight Simulink Sanity Checks (Zero Broken Builds):**
   - Verify **zero duplicate `Goto` tags** across the model (including stray disconnected blocks).
   - Verify every mask parameter (`baud_rate`, `Ts_mppt`, etc.) exists in the workspace `init_*_params.m` struct (`params.rates.*`).
   - Verify `Controlled Current Source` polarities, **zero algebraic loops**, and run multi-scenario verification before handoff.
3. **Visual Canvas Inspection + Direct Operation Guide:** Export and inspect the Simulink block diagram PNG for touching `Goto`/`From` tags or clipped labels, build a **MATLAB Supervisory Dashboard**, and always explain how to **operate & tune directly from the Simulink Editor canvas**.

---

## Step 3: ESP32-WROOM-32 Arduino IDE Guardrails
- **No `SoftwareSerial.h`:** AVR `SoftwareSerial` fails to compile on ESP32. Use hardware `Serial2.begin(baud, SERIAL_8E1, RX_PIN, TX_PIN)` (e.g., GPIO16/17).
- **Explicit `#include <WiFi.h>`:** Include `<WiFi.h>` in every `.cpp` file using `WiFi.RSSI()` / `WiFi.status()`, not just `WiFiManager.cpp`.
- **Safe Raw HTML Strings:** Use `R"rawliteral(...)rawliteral"` instead of `R"(...)"` when embedding HTML/JS containing `)"` (such as `onclick="toggleRelay()"`).
- **Exact Global Identifiers:** Always read `include/globals.h` before referencing globals (e.g., `userCurrentLimit`, `measuredFrequency` — never guess V1 names).
- **New-Laptop Arduino Handoff:** Always list:
  1. Board package (`esp32` by Espressif → `ESP32 Dev Module`),
  2. Exact libraries + direct GitHub `.zip` URLs (`Links2004/arduinoWebSockets`, `bblanchon/ArduinoJson`, `4-20ma/ModbusMaster`, `Seithan/EasyNextionLibrary`) for **Add .ZIP Library...**, and
  3. Clarify that `src/` and `include/` inside the sketch folder are already picked up by Arduino IDE.
