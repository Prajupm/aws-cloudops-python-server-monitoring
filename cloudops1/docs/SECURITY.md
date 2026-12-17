# Security and publication notes

- Do not commit AWS access keys, secret keys, SSH private keys, passwords, or session tokens.
- Do not commit `.pem` files, `.env` files, or account-specific secrets.
- Restrict SSH TCP/22 to your current trusted public IP in `/32` notation.
- Allow public HTTP TCP/80 only because this documented version intentionally serves the
  dashboard over HTTP.
- Keep Flask bound to `127.0.0.1:5000`; expose Nginx port 80, not the Flask development port.
- Treat the dashboard as a learning/portfolio project, not a hardened production monitoring
  platform. The reference app does not implement authentication or authorization.
- Do not publish an active EC2 public IP as a permanent endpoint. Public IPv4 addresses may
  change and can expose the instance.
- Check current AWS pricing and Free Tier eligibility before creating or leaving resources running.
- Remove or sanitize screenshots that reveal account IDs, email addresses, public IPs,
  key-pair names, or other personal/account information.
