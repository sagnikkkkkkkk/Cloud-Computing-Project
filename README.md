# Virtual Machine Resource Monitoring and Cloud Infrastructure Dashboard

A hybrid monitoring dashboard that compares the resource usage of a **local Ubuntu VM (Oracle VirtualBox)** and a **cloud Ubuntu instance (Amazon EC2)** in one web page.

Cloud Computing Project (Project Topic 2) · B.Tech CSE · School of Engineering & Technology, ADAMAS University, Kolkata · August 2026 – December 2026

**Live dashboard:** https://cloud-computing-project-2-k0jz.onrender.com/

> The live site may take up to a minute to load the first time if it has been idle.

---

## Overview

Lightweight Python agents run on each machine and read CPU, memory, root-disk and network statistics with `psutil`. Each agent sends its readings as JSON over HTTP to a central Flask REST API. A browser dashboard built with Chart.js plots both sources side by side.

The project demonstrates virtualization (VirtualBox), Infrastructure as a Service (Amazon EC2), remote access (SSH), a REST API, and cloud infrastructure monitoring in one working prototype.

## Features

- Dual-source monitoring: local VirtualBox VM (`local_vm`) and AWS EC2 instance (`aws_ec2`)
- Independent telemetry agents that collect host metrics at regular intervals
- Central ingestion through a REST API
- Rolling history of the latest 20 samples per source
- Four comparison charts: CPU Utilization (%), Memory (RAM) Usage (%), Disk Space Used (%), Network Received (MB)
- Optional CPU load test with the Linux `stress` tool

## Architecture

```mermaid
flowchart LR
    A["Local VirtualBox VM<br/>agent.py (local_vm)"] -- "POST /api/metrics (JSON)" --> C["Flask backend<br/>app.py (port 5000)"]
    B["AWS EC2 instance<br/>agent.py (aws_ec2)"] -- "POST /api/metrics (JSON)" --> C
    D["Browser dashboard<br/>index.html + Chart.js"] -- "GET /api/metrics/latest" --> C
```

## Tech Stack

| Technology | Role |
|---|---|
| Python 3 | Agent and backend |
| Flask | Web app and REST API |
| psutil | CPU, memory, disk and network statistics |
| requests | HTTP communication from the agents |
| HTML5, CSS3, JavaScript | Dashboard page |
| Chart.js | Time-series charts |
| Amazon EC2 | Cloud host for the backend and cloud agent |
| Oracle VirtualBox + Ubuntu | Local virtualization environment |

## Project Structure

```
.
├── app.py                 # Flask backend and REST API
├── agent.py               # Telemetry agent (runs on each machine)
├── templates/
│   └── index.html         # Dashboard page (Chart.js)
├── requirements.txt       # Python dependencies
├── docs/
│   ├── Cloud_Computing_Project_Report_Minor_Project_Format.pdf
│   ├── Cloud_Computing_Project_Report_Minor_Project_Format.docx
│   └── screenshots/       # Dashboard screenshots
└── README.md
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Serves the dashboard page |
| POST | `/api/metrics` | Receives JSON telemetry and stores recent samples |
| GET | `/api/metrics/latest` | Returns the rolling history for `local_vm` and `aws_ec2` |

Example telemetry message sent by an agent:

```json
{
  "source": "local_vm",
  "cpu": 24.5,
  "ram": 46.8,
  "disk": 34.0,
  "net_sent_mb": 12.3,
  "net_recv_mb": 113.4
}
```

## Getting Started

### Prerequisites

- Python 3 on every machine that runs the backend or an agent
- An Ubuntu VM in VirtualBox (local source)
- An Ubuntu EC2 instance with SSH access (cloud source and backend host)

### 1. Install dependencies

```bash
git clone <your-repository-url>
cd <your-repository-folder>
pip install -r requirements.txt
```

### 2. Start the backend (on the EC2 instance)

```bash
python app.py
```

The dashboard and API are served on port **5000**. Allow this port in the EC2 security group only for the clients that need it.

### 3. Start the agents

Run `agent.py` on both the local VM and the EC2 instance. In each copy, set the source label (`local_vm` or `aws_ec2`) and the backend URL, as defined in `agent.py`:

```bash
python agent.py
```

### 4. Open the dashboard

Open `http://<backend-address>:5000/` in a browser. Both sources should appear on the charts within a few seconds.

### Optional: CPU load test

```bash
sudo apt install stress
stress --cpu 2 --timeout 30
```

Run it on one machine while watching the CPU chart.

## Screenshots

Add your dashboard screenshots to `docs/screenshots/` and reference them here:

```markdown
![Dashboard capture 1](docs/screenshots/capture1.png)
![Dashboard capture 2](docs/screenshots/capture2.png)
![Dashboard capture 3](docs/screenshots/capture3.png)
```

## Sample Observations

From the captured dashboards (approximate readings from the charts):

| Metric | Local VirtualBox VM | AWS EC2 instance |
|---|---|---|
| CPU Utilization (%) | about 18–34 | about 4–12 |
| Memory (RAM) Usage (%) | about 45–49 | about 27.5–30 |
| Disk Space Used (%) | about 34 | about 18.5 |
| Network Received (MB) | rises steadily | rises steadily |

These readings describe only a few captured minutes and are not a formal performance benchmark. The two machines may differ in size and workload.

## Security Notes

- Restrict SSH (port 22) to your own IP address or a trusted network.
- Limit TCP port 5000 to intended clients, and do not leave the Flask development server openly exposed.
- Use a production WSGI server and HTTPS for any long-running or public deployment.
- Never commit private keys, tokens, credentials or private IP addresses to this repository.

## Limitations and Future Work

- This is a demonstration prototype. Authentication, encryption, alerting and long-term storage are not included.
- Only the latest 20 samples per source are kept.

Planned improvements:

- Production WSGI server with HTTPS
- Authentication and role-based access control
- Configurable sampling interval and long-term metric storage
- Threshold-based alerts for high CPU, memory or disk usage
- Support for more cloud instances and virtualization platforms
- Report export, dashboard filters, and clearer labels for cumulative network counters

## Project Report

The full project report is in the [`docs/`](docs) folder.

## Team

| Name | Roll Number |
|---|---|
| Subhadip Mandal | UG/02/BTCSE/2023/005 |
| Aman Srivastava | UG/02/BTCSE/2023/016 |
| Jishnu Paul | UG/02/BTCSE/2023/018 |
| Debraj Ghosh | UG/02/BTCSE/2023/042 |
| Sougata Manna | UG/02/BTCSE/2023/003 |
| Sagnik Bachhar | UG/02/BTCSE/2023/062 |

**Guide and Project Coordinator:** Anusuya Bera, Assistant Professor

## Acknowledgements

Thanks to the open-source communities behind Python, Flask, psutil, Chart.js and Ubuntu.
