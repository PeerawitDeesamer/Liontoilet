from flask import Flask, jsonify, render_template
import paho.mqtt.client as mqtt
import json
import threading

# -----------------
# Flask
# -----------------
app = Flask(__name__)

latest_data = {
    "A1": None,
    "A2": None
}
 # เก็บข้อมูลล่าสุดจาก MQTT

@app.route("/")
def home():
    return "MQTT Web Server is running 🚀"

@app.route("/data")
def get_data():
    return jsonify(latest_data)
@app.route("/dashboard")
def dashboard():
    return """
    <!DOCTYPE html>
<html>
<head>
    <title>LionToilet Dashboard</title>
    <style>
        body {
            font-family: Arial;
            text-align: center;
            margin-top: 50px;
        }
        .container {
            display: flex;
            justify-content: center;
            gap: 30px;
        }
        .box {
            padding: 30px;
            border-radius: 10px;
            font-size: 24px;
            min-width: 200px;
        }
        .available {
            background-color: #8aff8a;
        }
        .not {
            background-color: #ff8a8a;
        }
        .unknown {
            background-color: #ddd;
        }
    </style>
</head>

<body>
    <h1>Toilet Status</h1>

    <div class="container">
        <div id="roomA1" class="box unknown">Loading...</div>
        <div id="roomA2" class="box unknown">Loading...</div>
        <div id="roomA3" class="box unknown">Loading...</div>
    </div>

    <script>
    async function loadData() {
        const res = await fetch('/data');
        const data = await res.json();

        updateRoom("A1", data.A1);
        updateRoom("A2", data.A2);
    }

    function updateRoom(room, status) {
        const box = document.getElementById("room" + room);

        if (!status) {
            box.innerHTML = `Room ${room}<br>Unknown`;
            box.className = "box unknown";
            return;
        }

        box.innerHTML = `
            Room ${room}<br>
            Status ${status}
        `;

        if (status.toLowerCase().includes("available")) {
            box.className = "box available";
        } else {
            box.className = "box not";
        }
    }

    setInterval(loadData, 1000);
    loadData();
</script>
</body>
</html>
"""
    


# -----------------
# MQTT
# -----------------
def on_connect(client, userdata, flags, rc):
    print("Connected to HiveMQ")
    client.subscribe("Search/Toilet/Switch")


def on_message(client, userdata, msg):
    global latest_data
    try:
        payload = json.loads(msg.payload.decode())
        room = payload.get("toilet")
        status = payload.get("status")

        if room in latest_data:
            latest_data[room] = status

        print("Updated:", latest_data)

    except Exception as e:
        print("Invalid JSON", e)

def mqtt_thread():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect("broker.hivemq.com", 1883)
    client.loop_forever()


# -----------------
# Run everything
# -----------------
if __name__ == "__main__":
    threading.Thread(target=mqtt_thread).start()
    app.run(host="0.0.0.0", port=5000, debug=True)
