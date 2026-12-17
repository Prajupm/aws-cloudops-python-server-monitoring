# CloudOps Python Server Monitoring Application

A lightweight server-monitoring dashboard deployed on **Amazon EC2 (Amazon Linux 2023)**.
The application collects basic host metrics with Python and `psutil`, exposes health and
metrics endpoints through Flask, runs as a `systemd` service, and is published through
Nginx over **HTTP**.

> **Scope:** This repository documents the working HTTP deployment. HTTPS, CloudFront,
> domain configuration, and certificate setup are intentionally excluded.
>
> **Accuracy note:** Resource names and paths below reflect the project notes. AWS account
> IDs, public IP addresses, SSH source IPs, alarm thresholds, and other account-specific
> values are intentionally not hard-coded. The source files in `app/` and `config/` are a
> clean, reproducible reference implementation of the deployed design; compare them with
> the live EC2 files before claiming they are byte-for-byte identical to the original VM.

## Project overview

- **Cloud:** AWS
- **Compute:** Amazon EC2, Amazon Linux 2023
- **Application:** Python + Flask
- **Host metrics:** `psutil` (CPU, memory, disk, uptime)
- **Web server / reverse proxy:** Nginx
- **Process management:** `systemd`
- **AWS monitoring/notifications:** CloudWatch alarms and SNS email notifications were part
  of the project setup. Alarm names, thresholds, and notification destination are account-specific.

## Architecture

```mermaid
flowchart TD
    U[User browser] -->|HTTP :80| SG[EC2 Security Group]
    SG --> N[Nginx]
    N -->|Reverse proxy to 127.0.0.1:5000| F[Flask monitoring app]
    F --> P[psutil host metrics]
    SD[systemd cloudops-monitor.service] --> F
    CW[Amazon CloudWatch] --> SNS[Amazon SNS email notification]
    EC2[EC2 instance metrics] --> CW
```

The browser reaches Nginx on port 80. Nginx forwards application requests to Flask on
`127.0.0.1:5000`. Flask uses `psutil` to read host-level metrics. `systemd` keeps the
application process managed independently of an interactive SSH session.

## Confirmed project identifiers

| Item | Value |
|---|---|
| EC2 operating system | Amazon Linux 2023 |
| EC2 instance name used in project | `CloudOps-Web-Server` (verify in your account) |
| EC2 host name observed | `ip-10-0-1-183` |
| VPC name used in project plan | `CloudOps-VPC` |
| VPC CIDR in project plan | `10.0.0.0/16` |
| Public subnet name used in project plan | `CloudOps-Public-Subnet` |
| Subnet CIDR in project plan | `10.0.1.0/24` |
| Internet Gateway name used in project plan | `CloudOps-IGW` |
| Route table name used in project plan | `CloudOps-Public-RT` |
| Security Group | `CloudOps-Web-SG` |
| Application directory | `/opt/cloudops-monitor` |
| Python virtual environment | `/opt/cloudops-monitor/venv` |
| Flask application | `/opt/cloudops-monitor/app.py` |
| Flask bind address / port | `127.0.0.1:5000` |
| systemd service | `cloudops-monitor.service` |
| Nginx site configuration | `/etc/nginx/conf.d/cloudops-monitor.conf` |
| Public web port | TCP `80` |

Some network resource names/CIDRs originated in the project build plan. Confirm them in the
AWS console before treating them as live account values.

## Repository contents

- `app/app.py` — reproducible Flask + psutil monitoring application.
- `app/requirements.txt` — Python dependencies.
- `config/cloudops-monitor.service` — systemd unit template.
- `config/cloudops-monitor.conf` — Nginx reverse-proxy configuration.
- `docs/DEPLOYMENT.md` — end-to-end HTTP deployment runbook.
- `docs/OPERATIONS.md` — verification, logs, and troubleshooting commands.
- `docs/SECURITY.md` — safe portfolio and AWS configuration notes.

## Quick local run (optional)

```bash
cd app
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000/`. The health endpoint is `/health` and the metrics endpoint
is `/metrics`.

## Portfolio summary

Designed and deployed a Python-based server monitoring dashboard on AWS EC2. Implemented
Flask health/metrics endpoints, host metric collection using `psutil`, `systemd` service
management, and Nginx HTTP reverse proxying. Configured AWS CloudWatch alarms and SNS
email notifications as part of the monitoring workflow. Validated application health
locally and accessed the dashboard through the EC2 public IPv4 address over HTTP.
