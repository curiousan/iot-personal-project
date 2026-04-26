# Smart Room Environment Monitor

**IoT Metropolia 2026 — Personal Project (Wokwi Simulation)**

An end-to-end IoT system that monitors room temperature, humidity, and light using a Raspberry Pi Pico W. Sensor data is displayed locally on an OLED with LED status indicators and published over MQTT to a Node-RED dashboard for real-time visualization.

![Node-RED Dashboard](assets/room-monitor-dashboard-rednode.png)

---

## Architecture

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
                        │ MQTT publish (every 5 s)
                        ▼
              ┌─────────────────┐
              │  Public MQTT    │
              │  Broker         │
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

## Hardware Components (Wokwi Simulation)

| Component | GPIO | Purpose |
|---|---|---|
| Raspberry Pi Pico W | — | Microcontroller with WiFi |
| DHT22 Sensor | GP26 | Temperature & humidity |
| Potentiometer | GP27 (ADC1) | Simulates ambient light sensor |
| SSD1306 OLED (128x64) | GP14 (SDA) / GP15 (SCL) | Local display |
| Green LED | GP22 | Comfortable status |
| Yellow LED | GP21 | Warning status |
| Red LED | GP20 | Alert status |
| Push Button | GP7 | Toggle OLED view |

---

## MQTT Topics

All data is published as JSON to a public broker (default: `broker.hivemq.com:1883`).

| Topic | Payload Example | Frequency |
|---|---|---|
| `sandy_room/temperature` | `{"value": 23.5, "unit": "C"}` | Every 5 s |
| `sandy_room/humidity` | `{"value": 55.2, "unit": "%"}` | Every 5 s |
| `sandy_room/light` | `{"value": 45, "unit": "%"}` | Every 5 s |
| `sandy_room/status` | `{"level": "comfortable"}` | Every 5 s |

---

## LED Status Logic

| Condition | LED | Level |
|---|---|---|
| Temp 18–26 °C **AND** Humidity 30–60% **AND** Light 30–70% | 🟢 Green | Comfortable |
| All values within extended range (Temp 15–30, Hum 20–70, Light 15–90) | 🟡 Yellow | Warning |
| Any value outside extended range | 🔴 Red | Alert |

When status is **Warning** or **Alert**, the system prints actionable recommendations (e.g., "Raise temp to 18–26 C").

---

## Node-RED Dashboard

The dashboard subscribes to the same MQTT topics and displays:

- **Temperature Gauge** — 0–50 °C with blue/green/red zones
- **Humidity Gauge** — 0–100% with color zones
- **Light Level Gauge** — 0–100% with color zones
- **Room Status** — color-coded text (green/orange/red)
- **History Charts** — temperature, humidity, and light trends over 5 minutes

### Dashboard Setup

1. Install Node-RED: `npm install -g node-red`
2. Start it: `node-red`
3. Open `http://localhost:1880`
4. Install `node-red-dashboard` via **Menu → Manage palette → Install**
5. Import `node-red-flow.json` via **Menu → Import → select file**
6. Click **Deploy**
7. View dashboard at `http://localhost:1880/ui`

---

## Project Structure

```
├── main.py                 # Entry point: WiFi → sensor loop → MQTT publish
├── app/
│   ├── __init__.py
│   ├── config.py           # WiFi & MQTT settings, thresholds
│   ├── config_example.py   # Template config (copy to config.py)
│   ├── sensors.py          # Read DHT22 (temp/humidity) and ADC (light)
│   ├── display.py          # OLED rendering (two views)
│   ├── status.py           # Evaluate comfort level, drive LEDs
│   └── mqtt_client.py      # WiFi connect, MQTT connect/publish
├── lib/
│   ├── dht.py              # DHT sensor driver
│   ├── ssd1306.py          # SSD1306 OLED driver
│   └── umqtt_simple.py     # MQTT client library
├── diagram.json            # Wokwi circuit definition
├── wokwi.toml              # Wokwi simulator config
├── node-red-flow.json      # Importable Node-RED dashboard flow
├── assets/
│   └── room-monitor-dashboard-rednode.png
└── README.md
```

---

## Getting Started

### Prerequisites

- [VS Code](https://code.visualstudio.com/) with the [Wokwi extension](https://marketplace.visualstudio.com/items?itemName=Wokwi.wokwi-vscode)
- [Node.js](https://nodejs.org/) (for Node-RED)
- Python 3.x with `mpremote` (`pip install mpremote`)

### 1. Configure

Copy `app/config_example.py` to `app/config.py` and set your MQTT broker/client ID:

```python
WIFI_SSID = "Wokwi-GUEST"
WIFI_PASSWORD = ""
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_CLIENT_ID = ""
```

### 2. Run the Simulation

Start the Wokwi simulation in VS Code, then connect:

```bash
python -m mpremote connect port:rfc2217://localhost:4000 mount . exec "import main"
```

### 3. Run the Dashboard

```bash
node-red
```

Import `node-red-flow.json` in the Node-RED editor and deploy. Open `http://localhost:1880/ui`.

---

## Key Features

- **Auto-reconnect** — MQTT connection self-heals on broker disconnect
- **Keepalive ping** — prevents broker from dropping idle connections
- **Button toggle** — switch OLED between Temp/Humidity and Light views
- **Actionable tips** — console prints recommendations when readings are outside comfort range
- **Modular design** — sensors, display, status, and MQTT logic in separate modules

---

## Tools & Dependencies

| Tool | Purpose |
|---|---|
| VS Code + Wokwi Extension | Simulate Pico W circuit |
| MicroPython v1.24.1 | Firmware on Pico W |
| `umqtt_simple.py` | MQTT client library |
| `ssd1306.py` | SSD1306 OLED driver |
| `dht.py` | DHT22 sensor driver |
| Node-RED + `node-red-dashboard` | Real-time dashboard |
| HiveMQ public broker | Free MQTT broker (no signup) |
