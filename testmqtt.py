import paho.mqtt.client as mqtt
import ssl

def on_connect(client, userdata, flags, rc):
    print("CONNECTED rc =", rc)
    client.subscribe("#")

def on_message(client, userdata, msg):
    print("RECEIVED:", msg.topic, msg.payload.decode())

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

# ❌ ห้ามมี client.tls_set()
client.connect("broker.hivemq.com", 1883)

client.loop_forever()

