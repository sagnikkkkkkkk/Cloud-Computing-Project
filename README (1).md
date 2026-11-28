# Virtualization & Cloud Infrastructure Dashboard

A real-time hybrid infrastructure monitoring system that collects,
aggregates, and visualizes system metrics from a local VirtualBox Ubuntu
VM and an Amazon EC2 Ubuntu instance.

## Overview

The dashboard compares these metrics:

-   CPU utilization (%)
-   RAM usage (%)
-   Root disk usage (%)
-   Network data sent and received (MB)

Telemetry agents use Python and `psutil` to collect metrics and send
them to a Flask REST API. The web dashboard displays comparative charts
using Chart.js.

## System Architecture

``` text
┌───────────────────────────┐       ┌───────────────────────────┐
│ Local VirtualBox VM       │       │ AWS EC2 Instance          │
│ Ubuntu                    │       │ Ubuntu                    │
│                           │       │                           │
│ agent.py                  │       │ agent.py                  │
│ source = "local_vm"       │       │ source = "aws_ec2"         │
└─────────────┬─────────────┘       └─────────────┬─────────────┘
              │ HTTP POST /api/metrics           │
              └──────────────────┬───────────────┘
                                 ▼
              ┌─────────────────────────────────────┐
              │ Flask Backend (app.py)              │
              │ Hosted on EC2, port 5000            │
              │ Keeps the latest 20 points/source   │
              └──────────────────┬──────────────────┘
                                 │ HTTP GET /api/metrics/latest
                                 ▼
              ┌─────────────────────────────────────┐
              │ Web Dashboard (templates/index.html)│
              │ Live comparative charts             │
              └─────────────────────────────────────┘
```

## Features

-   **Dual-environment monitoring:** Compare a local virtual machine
    with a cloud instance.
-   **Periodic telemetry:** Collect CPU, RAM, disk, and network metrics
    every few seconds.
-   **REST API:** Receive JSON metrics and serve recent time-series
    data.
-   **Live visualization:** View side-by-side charts for both
    environments.
-   **Load testing:** Use a short CPU workload to check whether
    utilization spikes appear in the dashboard.

## Technology Stack

  Component              Technology
  ---------------------- -----------------------------------
  Backend and API        Python 3, Flask
  Telemetry agent        Python, `psutil`, `requests`
  Dashboard              HTML5, CSS3, JavaScript, Chart.js
  Cloud infrastructure   AWS EC2
  Local virtualization   Oracle VirtualBox, Ubuntu
  Optional load test     Linux `stress` utility

## Project Structure

``` text
dashboard/
├── app.py                 # Flask server and REST API
├── agent.py               # Metrics collection agent
├── templates/
│   └── index.html         # Dashboard interface
└── README.md              # Project documentation
```

## Setup and Installation

### 1. Launch the EC2 instance

Create an Ubuntu EC2 instance. This project uses a small instance such
as `t3.micro`; choose an instance size appropriate for your workload and
AWS account.

In the EC2 security group, allow:

-   **SSH (22):** Restrict the source to your own IP address.
-   **TCP (5000):** For a classroom/demo setup, restrict the source to
    the IP addresses that need to access the dashboard and send
    telemetry. Avoid exposing the Flask development server publicly.

Connect to the instance:

``` bash
ssh -i "my-key.pem" ubuntu@<YOUR_EC2_PUBLIC_IP>
```

### 2. Install dependencies on EC2

``` bash
sudo apt update
sudo apt install -y python3 python3-pip python3-flask python3-psutil python3-requests
```

Copy the project files to the EC2 instance and move into the project
directory:

``` bash
cd ~/dashboard
```

### 3. Start the Flask dashboard

Configure the Flask app to listen on the instance's network interface so
permitted clients can reach it. For a demo, the app may use port `5000`.

``` bash
python3 app.py
```

Keep this process running while using the dashboard. For a more secure
or persistent deployment, use a production WSGI server and HTTPS rather
than the Flask development server.

### 4. Configure and run the EC2 telemetry agent

In `agent.py`, set the cloud agent values:

``` python
SOURCE_NAME = "aws_ec2"
DASHBOARD_URL = "http://<YOUR_EC2_PUBLIC_IP>:5000/api/metrics"
```

Run the agent in a second terminal:

``` bash
python3 agent.py
```

### 5. Set up the local VirtualBox VM

1.  Install VirtualBox and create an Ubuntu VM.
2.  Configure the VM network so it has outbound connectivity to the EC2
    dashboard. Bridged networking is one option, but availability
    depends on the host network.
3.  Install the agent dependencies inside Ubuntu:

``` bash
sudo apt update
sudo apt install -y python3 python3-psutil python3-requests
```

Copy `agent.py` to the VM and configure:

``` python
SOURCE_NAME = "local_vm"
DASHBOARD_URL = "http://<YOUR_EC2_PUBLIC_IP>:5000/api/metrics"
```

Run the local agent:

``` bash
python3 agent.py
```

Both agents should now send telemetry to the same Flask backend.

## Access the Dashboard

Open this address in a browser that can reach the EC2 instance:

``` text
http://<YOUR_EC2_PUBLIC_IP>:5000
```

Replace `<YOUR_EC2_PUBLIC_IP>` with the instance's public IPv4 address
or DNS name.

## Optional CPU Load Test

To generate a brief CPU workload on a test machine, install the `stress`
utility and run:

``` bash
stress --cpu 2 --timeout 40s
```

Run load tests only on systems you own or are authorized to test. A
`t3.micro` has limited CPU capacity; use a modest workload and monitor
AWS costs and instance performance.

## API Reference

  -----------------------------------------------------------------------
  Method                  Endpoint                Description
  ----------------------- ----------------------- -----------------------
  `GET`                   `/`                     Serves the dashboard
                                                  page.

  `POST`                  `/api/metrics`          Accepts a JSON
                                                  telemetry payload and
                                                  stores recent samples.

  `GET`                   `/api/metrics/latest`   Returns the stored
                                                  rolling history for
                                                  `local_vm` and
                                                  `aws_ec2`.
  -----------------------------------------------------------------------

The telemetry payload contains `source`, `cpu`, `ram`, `disk`,
`net_sent_mb`, and `net_recv_mb`. The backend keeps the latest 20
samples per source.

## Notes and Troubleshooting

-   Confirm both agents use the correct EC2 address and API path.
-   Confirm the EC2 security group and host firewall allow traffic from
    the intended clients on port `5000`.
-   Make sure the Flask app is running before starting the agents.
-   Ensure the frontend polls `/api/metrics/latest` and uses the same
    source names as the agents.
-   The project uses Ubuntu versions available in your environment;
    verify the selected AMI and local VM release before installation.

## Author

**Sagnik Bachhar**\
Cloud Computing & Virtualization Project
