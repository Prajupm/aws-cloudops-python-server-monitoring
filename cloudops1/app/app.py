from datetime import datetime, timezone
import os
import socket
import time

import psutil
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)
START_TIME = time.time()

DASHBOARD = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CloudOps Server Monitor</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 0; background: #f3f6fa; color: #172033; }
    header { background: #172b4d; color: white; padding: 24px; }
    main { max-width: 900px; margin: 28px auto; padding: 0 18px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit,minmax(180px,1fr)); gap: 16px; }
    .card { background: white; border-radius: 10px; padding: 20px; box-shadow: 0 2px 10px #0001; }
    .value { font-size: 28px; font-weight: bold; margin-top: 10px; }
    .muted { color: #64748b; font-size: 13px; }
    a { color: #1d4ed8; }
  </style>
</head>
<body>
<header>
  <h1>CloudOps Server Monitoring</h1>
  <div>Host: {{ hostname }} | Status: <strong>Healthy</strong></div>
</header>
<main>
  <p class="muted">Live host metrics from the EC2 instance. Refresh the page to update.</p>
  <section class="grid">
    <div class="card">CPU usage<div class="value">{{ metrics.cpu_percent }}%</div></div>
    <div class="card">Memory usage<div class="value">{{ metrics.memory_percent }}%</div></div>
    <div class="card">Disk usage<div class="value">{{ metrics.disk_percent }}%</div></div>
    <div class="card">Uptime<div class="value">{{ metrics.uptime }}</div></div>
  </section>
  <p><a href="/health">Health endpoint</a> · <a href="/metrics">Metrics JSON</a></p>
</main>
</body>
</html>
"""

def collect_metrics():
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    uptime_seconds = int(time.time() - psutil.boot_time())
    days, remainder = divmod(uptime_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, _ = divmod(remainder, 60)
    return {
        "cpu_percent": psutil.cpu_percent(interval=0.5),
        "memory_percent": round(memory.percent, 1),
        "memory_used_mb": round(memory.used / (1024 * 1024), 1),
        "memory_total_mb": round(memory.total / (1024 * 1024), 1),
        "disk_percent": round(disk.percent, 1),
        "disk_used_gb": round(disk.used / (1024 ** 3), 2),
        "disk_total_gb": round(disk.total / (1024 ** 3), 2),
        "uptime_seconds": uptime_seconds,
        "uptime": f"{days}d {hours}h {minutes}m",
    }

@app.get("/")
def dashboard():
    return render_template_string(
        DASHBOARD,
        hostname=socket.gethostname(),
        metrics=collect_metrics(),
    )

@app.get("/health")
def health():
    return jsonify({
        "status": "healthy",
        "hostname": socket.gethostname(),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    })

@app.get("/metrics")
def metrics():
    return jsonify({
        "hostname": socket.gethostname(),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        **collect_metrics(),
    })

if __name__ == "__main__":
    # Bind only to localhost; Nginx is the public HTTP entry point.
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")))
