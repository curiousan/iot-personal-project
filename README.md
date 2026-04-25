# Smart Room Environment Monitor

**IOT Metropolia 2026 — Personal Project (Wokwi Simulation)**

A simple end-to-end IoT demo that monitors room conditions using sensors on a Raspberry Pi Pico W, publishes data over MQTT, and visualizes it on a live dashboard.

---

## Project Idea

A **Smart Room Environment Monitor** that reads temperature, humidity, and a simulated light level, displays status locally on an OLED screen with LED indicators, and streams all sensor data to a cloud MQTT broker. A Node-RED dashboard provides real-time graphs and alerts.

---

## Hardware Components (Wokwi Simulation)

| Component | Wokwi Part | GPIO Pins | Purpose |
|---|---|---|---|
| Raspberry Pi Pico W | `board-pi-pico-w` | — | Microcontroller with WiFi |
| DHT22 Sensor | `wokwi-dht22` | GP26 | Temperature & humidity (click to adjust in sim) |
| Potentiometer (Knob) | `wokwi-potentiometer` *(to add)* | GP27 (ADC1) | Simulates ambient light sensor |
| SSD1306 OLED | `board-ssd1306` | GP14 (SDA) / GP15 (SCL) | Local display of readings |
| LED — Green | `wokwi-led` (existing D1) | GP22 | Status: Comfortable |
| LED — Yellow | `wokwi-led` (existing D2) | GP21 | Status: Warning |
| LED — Red | `wokwi-led` (existing D3) | GP20 | Status: Alert |
| Push Button (SW2) | `wokwi-pushbutton` (existing) | GP7 | Toggle OLED: Temp/Humidity ↔ Light |

> **Note:** The potentiometer is the only new component to add. Everything else already exists in the current `diagram.json`.

---

## Software Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Raspberry Pi Pico W                    │
│                                                         │
│  ┌──────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ Sensors  │→ │  Main Loop   │→ │  OLED Display    │  │
│  │ DHT22    │  │  read_sensors│  │  show readings   │  │
│  │ Pot(ADC) │  │  evaluate    │  │  show status     │  │
│  └──────────┘  │  publish MQTT│  └──────────────────┘  │
│                │  update LEDs │                         │
│                └──────┬───────┘  ┌──────────────────┐  │
│                       │          │  LED Indicators   │  │
│                       │          │  G / Y / R        │  │
│                       │          └──────────────────┘  │
│                       │ WiFi                            │
└───────────────────────┼─────────────────────────────────┘
                        │ MQTT publish
                        ▼
              ┌─────────────────┐
              │  HiveMQ Cloud   │
              │  (Free Broker)  │
              └────────┬────────┘
                       │ MQTT subscribe
                       ▼
              ┌─────────────────┐
              │  Node-RED       │
              │  Dashboard      │
              │  (localhost)    │
              └─────────────────┘
```

---

## MQTT Topics

| Topic | Payload (JSON) | Frequency |
|---|---|---|
| `room/temperature` | `{"value": 23.5, "unit": "C"}` | Every 5 s |
| `room/humidity` | `{"value": 55.2, "unit": "%"}` | Every 5 s |
| `room/light` | `{"value": 720, "unit": "raw"}` | Every 5 s |
| `room/status` | `{"level": "comfortable"}` | On change |

---

## WiFi & MQTT in Wokwi

Wokwi's Pico W simulation supports **real WiFi** — the simulated board connects through the host machine's internet connection.

- **WiFi SSID/Password:** Use `Wokwi-GUEST` with an empty password (Wokwi's built-in open network).
- **MQTT Broker:** Use a free public broker such as:
  - `broker.hivemq.com` (port 1883, no auth) — simplest for demo
  - OR HiveMQ Cloud free tier (TLS, with credentials) — more realistic
- The existing `umqtt_simple.py` library handles the MQTT connection.

---

## LED Status Logic

| Condition | LED | Meaning |
|---|---|---|
| Temp 18–26 °C AND Humidity 30–60% | 🟢 Green (GP22) | Comfortable |
| Temp 15–18 or 26–30 °C OR Humidity 60–70% | 🟡 Yellow (GP21) | Warning |
| Temp < 15 or > 30 °C OR Humidity > 70% | 🔴 Red (GP20) | Alert |

---

## Dashboard Plan (Node-RED)

Node-RED runs locally on the PC and subscribes to the same MQTT topics.

**Dashboard widgets:**
1. **Temperature Gauge** — circular gauge (0–50 °C) with color zones
2. **Humidity Gauge** — circular gauge (0–100 %) with color zones
3. **Light Level Chart** — line chart showing light over time
4. **Status Indicator** — text node showing "Comfortable / Warning / Alert"
5. **History Graph** — combined line chart of temperature + humidity over last 5 minutes

**Setup steps (planned):**
1. Install Node.js and Node-RED (`npm install -g node-red`)
2. Install dashboard nodes (`node-red-dashboard` or `@flowfuse/node-red-dashboard`)
3. Add MQTT-in nodes subscribing to `room/#`
4. Wire to gauge, chart, and text dashboard widgets
5. Access dashboard at `http://localhost:1880/ui`

---

## File Structure (Planned)

```
├── main.py                     # Entry point: WiFi connect → sensor loop → MQTT publish
├── app/                        # Project modules
│   ├── __init__.py
│   ├── sensors.py              # Read DHT22 and potentiometer, return dict
│   ├── display.py              # OLED rendering functions
│   ├── status.py               # Evaluate sensor data → comfort level + LED control
│   ├── config.py               # WiFi credentials, MQTT broker settings, thresholds
│   └── mqtt_client.py          # MQTT connect, publish helper
├── lib/                        # External libraries
│   ├── dht.py                  # DHT sensor driver
│   ├── ssd1306.py              # OLED display driver
│   └── umqtt_simple.py         # MQTT client library
├── diagram.json                # Wokwi circuit
├── wokwi.toml                  # Wokwi config
├── node-red-flow.json          # Exportable Node-RED flow for the dashboard
└── README.md                   # This file
```

---

## Implementation Steps

### Phase 1 — Sensor Reading & Local Display
1. Add a potentiometer to `diagram.json` on GP27
2. Create `sensors.py` — read DHT22 (temp, humidity) and ADC (light)
3. Create `display.py` — show readings on OLED
4. Create `status.py` — evaluate comfort level, drive LEDs
5. Wire it all in `main.py` with a 5-second loop

### Phase 2 — WiFi & MQTT
6. Create `config.py` with WiFi and MQTT settings
7. Create `mqtt_client.py` — connect to broker, publish JSON messages
8. Extend `main.py` — connect WiFi on boot, publish sensor data each cycle

### Phase 3 — Dashboard
9. Create Node-RED flow with MQTT subscriber nodes
10. Add gauge, chart, and status widgets
11. Export flow as `node-red-flow.json` for reproducibility

### Phase 4 — Polish & Demo
12. Add button (SW2) to toggle OLED between Temp/Humidity view and Light view
13. Test full end-to-end: Wokwi → MQTT broker → Node-RED dashboard
14. Record or screenshot the demo

---

## Tools & Dependencies

| Tool | Purpose |
|---|---|
| VS Code + Wokwi Extension | Simulate Pico W circuit |
| MicroPython v1.27.0 | Firmware on Pico W |
| `umqtt_simple.py` | MQTT client library (already in repo) |
| `ssd1306.py` | OLED display driver (already in repo) |
| Node-RED | Dashboard (local install via npm) |
| HiveMQ public broker | Free MQTT broker (no signup needed) |

## Running project in wokwi extension in vs code
`` python -m mpremote connect port:rfc2217://localhost:4000 mount . exec "import main" ``
