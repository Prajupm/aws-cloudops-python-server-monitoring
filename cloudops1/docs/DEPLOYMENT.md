# Deployment runbook — HTTP version

This runbook describes the HTTP deployment path only. It does not include HTTPS, CloudFront,
ACM certificates, DNS, or domain setup.

## 1. Create the AWS network

The project used a dedicated VPC-based network design:

- VPC: `CloudOps-VPC` — `10.0.0.0/16`
- Public subnet: `CloudOps-Public-Subnet` — `10.0.1.0/24`
- Internet Gateway: `CloudOps-IGW`
- Public route table: `CloudOps-Public-RT`
- Security Group: `CloudOps-Web-SG`

In the AWS VPC console:

1. Create the VPC and public subnet (or verify the existing project resources).
2. Attach the Internet Gateway to the VPC.
3. Add a route `0.0.0.0/0` targeting the Internet Gateway in the public route table.
4. Associate the route table with the public subnet.
5. Associate the Security Group with the EC2 instance.

### Security Group inbound rules

| Type | Protocol | Port | Source | Purpose |
|---|---|---:|---|---|
| SSH | TCP | 22 | Your current public IP `/32` | Administrative access |
| HTTP | TCP | 80 | `0.0.0.0/0` | Public dashboard access |

Keep outbound traffic allowed as required for package installation and AWS connectivity.
Do not expose SSH to `0.0.0.0/0`. The SSH source IP must be updated when your network's
public IP changes. EC2 Instance Connect may require its own region-specific network access
depending on the connection method; do not add an unverified prefix list.

## 2. Launch the EC2 instance

Launch an EC2 instance using:

- Name: `CloudOps-Web-Server`
- AMI: Amazon Linux 2023
- Instance type: the project plan used a small Free Tier-eligible instance where available.
  Confirm current AWS Free Tier eligibility and pricing for your account/region.
- Network: the project VPC and public subnet
- Auto-assign public IPv4: enabled
- Security Group: `CloudOps-Web-SG`
- Key pair: select/create a key pair and store its private key securely.

The instance was observed with hostname `ip-10-0-1-183`. Public IPv4 addresses can change
after stop/start unless an Elastic IP is assigned; use the current address shown in EC2.

## 3. Connect and prepare Amazon Linux 2023

Connect using SSH or EC2 Instance Connect when the network and access configuration permit.

Update packages:

```bash
sudo dnf update -y
```

Install the required system packages:

```bash
sudo dnf install -y python3 python3-pip nginx
```

Create the application directory and assign ownership:

```bash
sudo mkdir -p /opt/cloudops-monitor
sudo chown -R ec2-user:ec2-user /opt/cloudops-monitor
cd /opt/cloudops-monitor
```

## 4. Create the Python application environment

Create and activate a virtual environment:

```bash
python3 -m venv /opt/cloudops-monitor/venv
source /opt/cloudops-monitor/venv/bin/activate
```

Install dependencies:

```bash
pip install --upgrade pip
pip install flask psutil
```

Create `/opt/cloudops-monitor/app.py` using the reference implementation in `app/app.py`.
If copying from this repository, upload/copy the file to the EC2 application directory.

## 5. Test Flask locally on the EC2 instance

Start the application for an initial test:

```bash
cd /opt/cloudops-monitor
source venv/bin/activate
python app.py
```

From a second terminal/SSH session, test:

```bash
curl http://127.0.0.1:5000/health
curl http://127.0.0.1:5000/metrics
```

Expected result: `/health` returns a healthy JSON response. `/metrics` returns CPU,
memory, disk, and uptime values. Stop the foreground process with `Ctrl+C` before
starting the managed service.

## 6. Configure systemd

Copy `config/cloudops-monitor.service` to:

`/etc/systemd/system/cloudops-monitor.service`

Then run:

```bash
sudo systemctl daemon-reload
sudo systemctl enable cloudops-monitor
sudo systemctl start cloudops-monitor
sudo systemctl status cloudops-monitor
```

The project service ran the application from:

`/opt/cloudops-monitor/venv/bin/python /opt/cloudops-monitor/app.py`

It used `ec2-user`, the application working directory, and `Restart=always`.

Verify the endpoints again:

```bash
curl http://127.0.0.1:5000/health
curl http://127.0.0.1:5000/metrics
```

**Important troubleshooting note:** during the build, systemd initially failed because
another manually started process was already using port 5000. Stop the duplicate process
before restarting the systemd service. Do not run two copies of the Flask application on
the same port.

## 7. Configure Nginx as the HTTP reverse proxy

Copy `config/cloudops-monitor.conf` to:

`/etc/nginx/conf.d/cloudops-monitor.conf`

Check the Nginx configuration:

```bash
sudo nginx -t
```

If the test succeeds, enable and start Nginx:

```bash
sudo systemctl enable nginx
sudo systemctl restart nginx
sudo systemctl status nginx
```

Test through Nginx from the EC2 instance:

```bash
curl http://localhost/health
curl http://localhost/metrics
```

Nginx listens on port 80 and forwards requests to Flask at `127.0.0.1:5000`.
The Flask port does not need to be publicly exposed in the EC2 Security Group.

## 8. Open the dashboard over HTTP

1. In EC2, copy the instance's current **Public IPv4 address**.
2. Confirm the Security Group has inbound HTTP TCP port 80 from `0.0.0.0/0`.
3. Open this address in a browser:

   `http://YOUR-EC2-PUBLIC-IP/`

The completed project was verified by opening the dashboard through the EC2 public IPv4
address over HTTP.

## 9. CloudWatch alarms and SNS notifications

CloudWatch alarms and SNS email notifications were included in the project monitoring setup.

At a high level:

1. Use CloudWatch metrics to monitor the EC2 instance.
2. Create the required alarm(s) using the metric and threshold selected in your AWS account.
3. Configure an SNS topic and email subscription as the notification target.
4. Confirm the SNS subscription from the email inbox.
5. Verify alarm state and notification delivery using the actual alarm configuration.

The precise alarm metric, threshold, topic name, and email address are deliberately not
hard-coded in this repository because they are account-specific and were not reliably
preserved in the project notes. Add a screenshot or exact values from your AWS console
before publishing those specifics.

## 10. Project validation checklist

- [ ] EC2 instance is running and status checks pass.
- [ ] `/health` responds on `127.0.0.1:5000`.
- [ ] `/metrics` returns CPU, memory, disk, and uptime data.
- [ ] `cloudops-monitor.service` is enabled and active.
- [ ] Nginx configuration passes `nginx -t`.
- [ ] Nginx is active and serves `/health` on port 80.
- [ ] Browser can open `http://YOUR-EC2-PUBLIC-IP/`.
- [ ] CloudWatch alarm configuration and SNS subscription are verified in the AWS console.
