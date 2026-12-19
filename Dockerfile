FROM python:3.12-alpine
RUN apk add --no-cache curl ca-certificates && curl -fsSL https://pkgs.tailscale.com/stable/tailscale_latest_amd64.tgz -o /tmp/ts.tgz && tar xzf /tmp/ts.tgz -C /tmp && mv /tmp/tailscale_*/tailscale /tmp/tailscale_*/tailscaled /usr/local/bin/ && rm -rf /tmp/ts.tgz /tmp/tailscale_*
WORKDIR /app
COPY server.py entrypoint.sh /app/
RUN chmod +x /app/entrypoint.sh
EXPOSE 8080
ENTRYPOINT ["/app/entrypoint.sh"]
