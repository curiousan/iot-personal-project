import dht
from machine import Pin, ADC

dht_sensor = dht.DHT22(Pin(26))
light_adc = ADC(Pin(27))


def read_sensors():
    try:
        dht_sensor.measure()
        temp = dht_sensor.temperature()
        humidity = dht_sensor.humidity()
    except OSError:
        temp = None
        humidity = None

    light = light_adc.read_u16()
    light = (light * 100) // 65535
    return {"temperature": temp, "humidity": humidity, "light": light}
