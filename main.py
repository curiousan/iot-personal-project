import sys
import os

# Add lib/ folder to module search path
sys.path.insert(0, os.getcwd() + "/lib")

import time
from machine import Pin
from app.sensors import read_sensors
from app.display import show_temp_humidity, show_light
from app.status import evaluate

# Button on GP7 toggles OLED between temp/humidity and light
btn = Pin(7, Pin.IN, Pin.PULL_UP)
display_mode = 0
last_press = 0


def btn_handler(pin):
    global display_mode, last_press
    now = time.ticks_ms()
    if time.ticks_diff(now, last_press) > 200:
        display_mode = 1 - display_mode
        last_press = now


btn.irq(trigger=Pin.IRQ_FALLING, handler=btn_handler)

print("Smart Room Monitor starting...")

while True:
    data = read_sensors()
    level = evaluate(data)

    if display_mode == 0:
        show_temp_humidity(data, level)
    else:
        show_light(data, level)

    print("T={} H={} L={} S={}".format(
        data["temperature"], data["humidity"], data["light"], level))
    time.sleep(5)