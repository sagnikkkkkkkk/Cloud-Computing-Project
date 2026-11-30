import time
import psutil
import requests

# 1. On your Local VM, set this to: "local_vm"
#    On your AWS EC2, set this to: "aws_ec2"
SOURCE_NAME = "local_vm"

# 2. Put the Public IP of your EC2 Server here
DASHBOARD_URL = "http://<YOUR_EC2_PUBLIC_IP>:5000/api/metrics"

print(f"Starting agent for [{SOURCE_NAME}] sending to {DASHBOARD_URL}...")

while True:
    try:
        net = psutil.net_io_counters()
        payload = {
            "source": SOURCE_NAME,
            "cpu": psutil.cpu_percent(interval=1),
            "ram": psutil.virtual_memory().percent,
            "disk": psutil.disk_usage('/').percent,
            "net_sent_mb": round(net.bytes_sent / (1024 * 1024), 2),
            "net_recv_mb": round(net.bytes_recv / (1024 * 1024), 2)
        }
        res = requests.post(DASHBOARD_URL, json=payload, timeout=3)
        print(f"Sent: CPU={payload['cpu']}%, RAM={payload['ram']}% - Status {res.status_code}")
    except Exception as e:
        print(f"Error sending metrics: {e}")
    
    time.sleep(3)