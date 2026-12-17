# Operations and troubleshooting

## Useful service commands

```bash
sudo systemctl status cloudops-monitor
sudo systemctl restart cloudops-monitor
sudo systemctl stop cloudops-monitor
sudo systemctl enable cloudops-monitor
sudo journalctl -u cloudops-monitor -n 50 --no-pager
sudo journalctl -u cloudops-monitor -f
```

## Nginx commands

```bash
sudo systemctl status nginx
sudo systemctl restart nginx
sudo nginx -t
sudo journalctl -u nginx -n 50 --no-pager
```

## Endpoint checks

```bash
curl http://127.0.0.1:5000/health
curl http://127.0.0.1:5000/metrics
curl http://localhost/health
curl http://localhost/metrics
```

## Check whether port 5000 is already occupied

```bash
sudo ss -tlnp | grep ':5000'
```

If another process is using port 5000, identify it before stopping it. Avoid killing an
unknown process. Ensure only the systemd-managed application instance is running.

## Common issues encountered during the build

### 1. SSH connection fails

- Confirm the instance is running and both EC2 status checks pass.
- Confirm you are using the current public IPv4 address.
- Confirm inbound SSH TCP/22 source matches the current public IP of your laptop/network
  in `/32` format.
- A mobile hotspot or a different Wi-Fi network may have a different public IP.
- Confirm the instance is in a public subnet with a default route to the Internet Gateway.
- Ping failure alone does not prove SSH is unavailable; test TCP port 22.

PowerShell test:

```powershell
Test-NetConnection YOUR-EC2-PUBLIC-IP -Port 22
```

### 2. systemd service fails with address already in use

A second manually started Flask process may already be listening on port 5000.

```bash
sudo ss -tlnp | grep ':5000'
sudo systemctl status cloudops-monitor
```

Stop the duplicate process only after identifying it, then:

```bash
sudo systemctl restart cloudops-monitor
sudo systemctl status cloudops-monitor
```

### 3. Nginx returns 404 or the default page

Check that the reverse-proxy file exists and has the intended `server` block:

```bash
sudo cat /etc/nginx/conf.d/cloudops-monitor.conf
sudo nginx -t
```

Also confirm Flask is healthy locally:

```bash
curl http://127.0.0.1:5000/health
```

### 4. Nginx configuration test reports duplicate directives

During troubleshooting, Nginx reported a duplicate `log_format main` directive and invalid
placement of directives such as `listen` and `server_name`. Avoid adding duplicate global
directives to `nginx.conf`. Keep the site-specific `server` block in
`/etc/nginx/conf.d/cloudops-monitor.conf`, then run `sudo nginx -t` before restarting Nginx.

### 5. `crontab` command is not found

The attempted cron scheduling step could not be completed because the `crontab` command
was unavailable on the instance at that point. Therefore, this repository does **not**
claim that scheduled cron backups were successfully configured. Do not describe automated
nightly backups as a completed feature unless you later install/configure cron and verify it.

## Logs to inspect

```bash
sudo journalctl -u cloudops-monitor -n 100 --no-pager
sudo journalctl -u nginx -n 100 --no-pager
sudo tail -n 100 /var/log/nginx/error.log
sudo tail -n 100 /var/log/nginx/access.log
```
