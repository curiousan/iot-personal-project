from machine import Pin

led_green = Pin(22, Pin.OUT)
led_yellow = Pin(21, Pin.OUT)
led_red = Pin(20, Pin.OUT)

# Comfort thresholds
TEMP_OK = (18, 26)
TEMP_WARN = (15, 30)
HUM_OK = (30, 60)
HUM_WARN = (20, 70)
LIGHT_OK = (30, 70)     # ~30–75% of ADC range
LIGHT_WARN = (15, 90)    # ~15–90% of ADC range


def evaluate(data):
    temp = data["temperature"]
    humidity = data["humidity"]
    light = data["light"]

    if temp is None or humidity is None:
        _set_leds("unknown")
        return "unknown", ["Sensor error — check DHT22 connection"]

    tips = []

    # Temperature check
    temp_ok = TEMP_OK[0] <= temp <= TEMP_OK[1]
    temp_warn = TEMP_WARN[0] <= temp <= TEMP_WARN[1]
    if not temp_ok:
        if temp < TEMP_OK[0]:
            tips.append("Raise temp to {}-{} C (now {:.1f} C)".format(TEMP_OK[0], TEMP_OK[1], temp))
        else:
            tips.append("Lower temp to {}-{} C (now {:.1f} C)".format(TEMP_OK[0], TEMP_OK[1], temp))

    # Humidity check
    hum_ok = HUM_OK[0] <= humidity <= HUM_OK[1]
    hum_warn = HUM_WARN[0] <= humidity <= HUM_WARN[1]
    if not hum_ok:
        if humidity < HUM_OK[0]:
            tips.append("Increase humidity to {}-{}% (now {:.1f}%)".format(HUM_OK[0], HUM_OK[1], humidity))
        else:
            tips.append("Reduce humidity to {}-{}% (now {:.1f}%)".format(HUM_OK[0], HUM_OK[1], humidity))

    # Light check
    light_ok = LIGHT_OK[0] <= light <= LIGHT_OK[1]
    light_warn = LIGHT_WARN[0] <= light <= LIGHT_WARN[1]
    if not light_ok:
        if light < LIGHT_OK[0]:
            tips.append("Increase light to {}-{}% (now {}%)".format(LIGHT_OK[0], LIGHT_OK[1], light))
        else:
            tips.append("Lower light to {}-{}% (now {}%)".format(LIGHT_OK[0], LIGHT_OK[1], light))

    if temp_ok and hum_ok and light_ok:
        level = "comfortable"
    elif temp_warn and hum_warn and light_warn:
        level = "warning"
    else:
        level = "alert"

    _set_leds(level)
    return level, tips


def _set_leds(level):
    led_green.value(level == "comfortable")
    led_yellow.value(level == "warning")
    led_red.value(level == "alert")
