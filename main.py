import sys
import os

# Add lib/ folder to module search path
sys.path.insert(0, os.getcwd() + "/lib")

import time
from machine import Pin
from app.sensors import read_sensors
from app.display import show_temp_humidity, show_light
from app.status import evaluate
from app.config import SENSOR_INTERVAL
from app.mqtt_client import connect_wifi, connect_mqtt, publish_sensor_data

# sleep 0.1 seconds for the WiFi module to initialize
time.sleep(0.1)

# Connect WiFi and MQTT on boot
print("Smart Room Monitor starting...")
wlan = connect_wifi()
mqtt = connect_mqtt() if wlan.isconnected() else None

# Button on GP7 toggles OLED between temp/humidity and light
btn = Pin(7, Pin.IN, Pin.PULL_UP)
display_mode = 0
btn_prev = 1

last_read = 0
data = {"temperature": None, "humidity": None, "light": 0}
level = "unknown"

while True:
    # Poll button — detect falling edge (1 -> 0)
    btn_now = btn.value()
    if btn_prev == 1 and btn_now == 0:
        display_mode = 1 - display_mode
        data = read_sensors()
        level, tips = evaluate(data)
        last_read = time.ticks_ms()
        print("View:", "Temp/Hum" if display_mode == 0 else "Light")
    btn_prev = btn_now

    # Read sensors every 5 seconds
    now = time.ticks_ms()
    if time.ticks_diff(now, last_read) >= SENSOR_INTERVAL:
        data = read_sensors()
        level, tips = evaluate(data)
        print("--- Sensor Reading ---")
        print("  Temp:     {:.1f} C".format(data["temperature"] or 0))
        print("  Humidity: {:.1f} %".format(data["humidity"] or 0))
        print("  Light:    {}%".format(data["light"]))
        print("  Status:   {}".format(level.upper()))
        if tips:
            print("  Recommendations:")
            for tip in tips:
                print("    -> {}".format(tip))
        else:
            print("  All readings within comfortable range.")

        # Publish to MQTT
        if mqtt:
            try:
                publish_sensor_data(mqtt, data, level)
                print("  MQTT: Published")
            except OSError as e:
                print("  MQTT: Error -", e, "-> reconnecting...")
                try:
                    mqtt = connect_mqtt()
                except Exception:
                    print("  MQTT: Reconnect failed, will retry next cycle")
                    mqtt = None
        print("")
        last_read = now

    # Update display
    if display_mode == 0:
        show_temp_humidity(data, level)
    else:
        show_light(data, level)

    time.sleep_ms(100)