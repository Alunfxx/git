# -*- coding: utf-8 -*-
"""Keep a working GitHub IP in the Windows hosts file.

Steam++ used to hijack github.com to 127.0.0.1. With it disabled, the IP
returned by the local DNS is sometimes blocked while other GitHub edge IPs
still answer. This guard probes a pool of known GitHub edge IPs (TLS
handshake only -- no HTTP request) and, when the currently configured IP
stops answering, rewrites the GitHub lines in the hosts file to a reachable
one, then flushes the DNS cache.

Run as Administrator (hosts file write).  Exit codes:
  0 = healthy or successfully repaired / nothing to do
  1 = no candidate reachable (nothing changed)
  2 = fatal configuration error
"""
import os
import socket
import ssl
import subprocess
import sys
import time

HOSTS = r"C:\Windows\System32\drivers\etc\hosts"
# GitHub edge IPs (github.com A records seen over time on this network).
GITHUB_POOL = [
    "140.82.112.3", "140.82.113.4", "140.82.114.4", "140.82.116.4",
    "140.82.121.3", "140.82.121.4",
    "20.26.156.215", "20.27.177.113", "20.27.177.114", "20.200.245.247",
    "20.205.243.166", "20.207.73.82", "20.233.83.145",
]
API_IP = "20.205.243.168"
TAG_START = "# GitHub direct IPs (managed by github_hosts_guard)"
TAG_END = "# GitHub direct IPs end"
PROBE_TIMEOUT = 4.0


def _log(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    try:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "github_hosts_guard.log")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def tls_ok(ip, timeout=PROBE_TIMEOUT):
    """Reachable when the TCP connect and TLS handshake both succeed."""
    ctx = ssl.create_default_context()
    ctx.load_verify_locations(r"E:/应用/Git/ucrt64/etc/ssl/certs/ca-bundle.crt")
    try:
        sock = socket.create_connection((ip, 443), timeout=timeout)
    except OSError:
        return False
    try:
        sock.settimeout(timeout)
        tls = ctx.wrap_socket(sock, server_hostname="github.com")
        tls.close()
        return True
    except (OSError, ssl.SSLError):
        return False
    finally:
        try:
            sock.close()
        except OSError:
            pass


def read_hosts():
    with open(HOSTS, "rb") as fh:
        return fh.read().decode("utf-8", errors="replace")


def write_hosts(text):
    data = text.encode("utf-8")
    try:
        with open(HOSTS, "wb") as fh:
            fh.write(data)
        return True
    except PermissionError:
        return _elevated_write(data)


def _elevated_write(data):
    """Fallback: write via an elevated PowerShell when not running as admin."""
    tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hosts.new")
    with open(tmp, "wb") as fh:
        fh.write(data)
    helper = (
        "$src = '" + tmp.replace("'", "''") + "';"
        "$dst = '" + HOSTS.replace("'", "''") + "';"
        "$data = [System.IO.File]::ReadAllBytes($src);"
        "[System.IO.File]::WriteAllBytes($dst, $data);"
    )
    try:
        r = subprocess.run(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", helper],
            capture_output=True, text=True, timeout=30,
        )
        return r.returncode == 0
    except Exception:
        return False


def parse_current(text):
    """Return the github.com IP currently in hosts (first match), if any."""
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1].lower() == "github.com" and ":" not in parts[0]:
            return parts[0]
    return None


def replace_github_block(text, github_ip, api_ip):
    lines = text.splitlines()
    out = []
    skip = False
    for line in lines:
        if line.strip() == TAG_START:
            skip = True
            continue
        if line.strip() == TAG_END:
            skip = False
            continue
        if skip:
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[1].lower() in ("github.com", "api.github.com"):
            continue
        out.append(line)
    while out and not out[-1].strip():
        out.pop()
    out += [TAG_START, f"{github_ip} github.com", f"{api_ip} api.github.com", TAG_END]
    return "\r\n".join(out) + "\r\n"


def flush_dns():
    try:
        subprocess.run(["ipconfig", "/flushdns"], capture_output=True, timeout=15)
    except Exception:
        pass


def main():
    text = read_hosts()
    current = parse_current(text)
    if current and tls_ok(current):
        return 0
    _log(f"current github.com IP {current!r} is not usable; probing candidates")
    chosen = None
    for ip in GITHUB_POOL:
        if ip == current:
            continue
        if tls_ok(ip):
            chosen = ip
            break
    if not chosen:
        _log("no reachable GitHub IP found in candidate pool")
        return 1
    new_text = replace_github_block(text, chosen, API_IP)
    if write_hosts(new_text):
        flush_dns()
        _log(f"switched github.com -> {chosen}")
        return 0
    _log("failed to update hosts file (need Administrator)")
    return 2


if __name__ == "__main__":
    sys.exit(main())
