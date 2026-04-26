import network
import json
import time
from umqtt_simple import MQTTClient
from app.config import (
    WIFI_SSID, WIFI_PASSWORD,
    MQTT_BROKER, MQTT_PORT, MQTT_CLIENT_ID,
    TOPIC_TEMPERATURE, TOPIC_HUMIDITY, TOPIC_LIGHT, TOPIC_STATUS,
)


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if wlan.isconnected():
        print("WiFi: Already connected")
        print("  IP:", wlan.ifconfig()[0])
        return wlan

    print("WiFi: Connecting to '{}'...".format(WIFI_SSID))
    wlan.connect(WIFI_SSID, WIFI_PASSWORD)

    timeout = 20
    while not wlan.isconnected() and timeout > 0:
        time.sleep(1)
        timeout -= 1

    if wlan.isconnected():
        print("WiFi: Connected")
        print("  IP:", wlan.ifconfig()[0])
    else:
        print("WiFi: Connection failed!")
    return wlan


def connect_mqtt():
    print("MQTT: Connecting to {}:{}...".format(MQTT_BROKER, MQTT_PORT))
    client = MQTTClient(MQTT_CLIENT_ID, MQTT_BROKER, port=MQTT_PORT)
    client.connect(timeout=10)
    print("MQTT: Connected")
    return client


def publish_sensor_data(client, data, level):
    try:
        client.publish(TOPIC_TEMPERATURE,
                       json.dumps({"value": data["temperature"], "unit": "C"}))
        client.publish(TOPIC_HUMIDITY,
                       json.dumps({"value": data["humidity"], "unit": "%"}))
        client.publish(TOPIC_LIGHT,
                       json.dumps({"value": data["light"], "unit": "%"}))
        client.publish(TOPIC_STATUS,
                       json.dumps({"level": level}))
    except OSError as e:
        print("MQTT: Publish failed -", e)
