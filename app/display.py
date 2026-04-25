from machine import I2C, Pin
from ssd1306 import SSD1306_I2C

i2c = I2C(1, scl=Pin(15), sda=Pin(14))
oled = SSD1306_I2C(128, 64, i2c)


def show_temp_humidity(data, status):
    oled.fill(0)
    oled.text("Room Monitor", 0, 0)
    oled.text("----------------", 0, 10)

    if data["temperature"] is not None:
        oled.text("Temp: {:.1f} C".format(data["temperature"]), 0, 24)
        oled.text("Hum:  {:.1f} %".format(data["humidity"]), 0, 36)
    else:
        oled.text("Sensor error", 0, 24)

    oled.text("Status: " + status, 0, 52)
    oled.show()


def show_light(data, status):
    oled.fill(0)
    oled.text("Room Monitor", 0, 0)
    oled.text("----------------", 0, 10)

    oled.text("Light: {}".format(data["light"]), 0, 24)
    pct = int(data["light"] / 65535 * 100)
    oled.text("Level: {}%".format(pct), 0, 36)

    oled.text("Status: " + status, 0, 52)
    oled.show()
