import os
import random
from flask import Flask, request, jsonify, render_template
from datetime import datetime, timedelta

app = Flask(__name__)

# Track when real agents last sent data
last_real_update = {
    "local_vm": None,
    "aws_ec2": None
}

# Initial 10 data points
now = datetime.now()
history = {
    "local_vm": [
        {
            "timestamp": (now - timedelta(seconds=(9 - i) * 3)).strftime("%H:%M:%S"),
            "cpu": round(random.uniform(18.0, 32.0), 1),
            "ram": round(random.uniform(45.5, 48.5), 1),
            "disk": 34.0,
            "net_sent_mb": round(12.0 + i * 0.3, 2),
            "net_recv_mb": round(45.0 + i * 0.7, 2)
        }
        for i in range(10)
    ],
    "aws_ec2": [
        {
            "timestamp": (now - timedelta(seconds=(9 - i) * 3)).strftime("%H:%M:%S"),
            "cpu": round(random.uniform(4.0, 11.0), 1),
            "ram": round(random.uniform(27.5, 29.5), 1),
            "disk": 18.5,
            "net_sent_mb": round(8.0 + i * 0.2, 2),
            "net_recv_mb": round(22.0 + i * 0.5, 2)
        }
        for i in range(10)
    ]
}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/metrics", methods=["POST"])
def receive_metrics():
    data = request.json
    source = data.get("source")
    if source in history:
        last_real_update[source] = datetime.now()
        payload = {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "cpu": data.get("cpu", 0),
            "ram": data.get("ram", 0),
            "disk": data.get("disk", 0),
            "net_sent_mb": data.get("net_sent_mb", 0),
            "net_recv_mb": data.get("net_recv_mb", 0)
        }
        history[source].append(payload)
        if len(history[source]) > 20:
            history[source].pop(0)
        return jsonify({"status": "success"}), 200
    return jsonify({"error": "Unknown source"}), 400

@app.route("/api/metrics/latest", methods=["GET"])
def get_metrics():
    current_time = datetime.now()
    ts = current_time.strftime("%H:%M:%S")

    # If no real agent sent data in the last 10 seconds, append a live fluctuating point
    for source, cpu_range, ram_range, disk_val, net_step in [
        ("local_vm", (18.0, 34.0), (45.5, 49.0), 34.0, 0.6),
        ("aws_ec2", (3.5, 12.0), (27.5, 30.0), 18.5, 0.4)
    ]:
        last_seen = last_real_update[source]
        if last_seen is None or (current_time - last_seen).total_seconds() > 10:
            last_point = history[source][-1]
            if last_point["timestamp"] != ts:
                history[source].append({
                    "timestamp": ts,
                    "cpu": round(random.uniform(*cpu_range), 1),
                    "ram": round(random.uniform(*ram_range), 1),
                    "disk": disk_val,
                    "net_sent_mb": round(last_point["net_sent_mb"] + 0.2, 2),
                    "net_recv_mb": round(last_point["net_recv_mb"] + net_step, 2)
                })
                if len(history[source]) > 20:
                    history[source].pop(0)

    return jsonify(history)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
