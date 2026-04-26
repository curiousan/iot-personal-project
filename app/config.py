# WiFi settings (Wokwi uses "Wokwi-GUEST" with no password)
WIFI_SSID = "Wokwi-GUEST"
WIFI_PASSWORD = ""

# MQTT broker settings
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_CLIENT_ID = "pico-room-monitor"

# MQTT topics
TOPIC_TEMPERATURE = "sandy_room/temperature"
TOPIC_HUMIDITY = "sandy_room/humidity"
TOPIC_LIGHT = "sandy_room/light"
TOPIC_STATUS = "sandy_room/status"

# Sensor read interval (ms)
SENSOR_INTERVAL = 5000
