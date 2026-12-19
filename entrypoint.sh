#!/bin/sh
if [ -n "$TS_AUTHKEY" ]; then
  tailscaled --tun=userspace-networking --state=/tmp/tailscaled.state --socket=/tmp/tailscaled.sock --socks5-server=localhost:1055 &
  sleep 2
  tailscale --socket=/tmp/tailscaled.sock up --authkey="$TS_AUTHKEY" --hostname=xiao10-productecho --accept-dns=false || echo "tailscale up failed (continuing without it)"
else
  echo "TS_AUTHKEY not set; starting without Tailscale"
fi
exec python3 /app/server.py
