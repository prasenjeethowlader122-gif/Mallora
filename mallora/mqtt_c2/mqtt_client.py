import paho.mqtt.client as mqtt
import json
import time

class MqttC2Client:
    def __init__(self, broker="localhost", port=1883, client_id="mallora_c2"):
        self.broker = broker
        self.port = port
        self.client_id = client_id
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)

    def on_connect(self, client, userdata, flags, rc, properties):
        print(f"Connected to MQTT broker with result code {rc}")
        client.subscribe("mallora/replies/#")

    def on_message(self, client, userdata, msg):
        print(f"Received message on {msg.topic}: {msg.payload.decode()}")

    def start(self):
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        try:
            self.client.connect(self.broker, self.port, 60)
            self.client.loop_start()
        except Exception as e:
            print(f"Could not connect to MQTT broker: {e}")

    def send_command(self, device_id, command):
        topic = f"mallora/commands/{device_id}"
        payload = json.dumps(command)
        self.client.publish(topic, payload)
        print(f"Published command to {topic}")

    def stop(self):
        self.client.loop_stop()
        self.client.disconnect()

if __name__ == "__main__":
    # Example usage (simulated)
    c2 = MqttC2Client()
    c2.start()
    time.sleep(1)
    c2.send_command("device_001", {"action": "ping"})
    time.sleep(2)
    c2.stop()
