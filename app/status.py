from machine import Pin

led_green = Pin(22, Pin.OUT)
led_yellow = Pin(21, Pin.OUT)
led_red = Pin(20, Pin.OUT)


def evaluate(data):
    temp = data["temperature"]
    humidity = data["humidity"]

    if temp is None or humidity is None:
        led_green.off()
        led_yellow.off()
        led_red.off()
        return "unknown"

    if (18 <= temp <= 26) and (30 <= humidity <= 60):
        level = "comfortable"
    elif (15 <= temp <= 30) and (humidity <= 70):
        level = "warning"
    else:
        level = "alert"

    led_green.value(level == "comfortable")
    led_yellow.value(level == "warning")
    led_red.value(level == "alert")

    return level
