#!/usr/bin/env bash
# health_check.sh - quick health report for a Linux server.
# Exit codes follow the Nagios convention so it can be used as a monitoring check:
#   0 = OK, 1 = WARNING, 2 = CRITICAL
#
# Usage: ./health_check.sh [-w disk_warn%] [-c disk_crit%] [-s "service1 service2"]
set -euo pipefail

DISK_WARN=80
DISK_CRIT=90
SERVICES="ssh"

while getopts "w:c:s:h" opt; do
  case "$opt" in
    w) DISK_WARN="$OPTARG" ;;
    c) DISK_CRIT="$OPTARG" ;;
    s) SERVICES="$OPTARG" ;;
    *) echo "Usage: $0 [-w warn%] [-c crit%] [-s \"svc1 svc2\"]"; exit 3 ;;
  esac
done

status=0   # worst status found so far
messages=()

raise() {  # raise <level> <message>: keep the highest level seen
  local level="$1"; shift
  messages+=("$*")
  if (( level > status )); then status=$level; fi
}

# 1) Disk usage of every real filesystem
while read -r usage mount; do
  pct="${usage%\%}"
  if (( pct >= DISK_CRIT )); then
    raise 2 "CRITICAL: disk $mount at ${pct}%"
  elif (( pct >= DISK_WARN )); then
    raise 1 "WARNING: disk $mount at ${pct}%"
  fi
done < <(df -P -x tmpfs -x devtmpfs -x overlay | awk 'NR>1 {print $5, $6}')

# 2) Memory: warn when less than 10% is available
mem_avail_pct=$(awk '/MemTotal/ {t=$2} /MemAvailable/ {a=$2} END {printf "%d", a*100/t}' /proc/meminfo)
if (( mem_avail_pct < 10 )); then
  raise 1 "WARNING: only ${mem_avail_pct}% memory available"
fi

# 3) Load average compared with the number of CPUs
cpus=$(nproc)
load1=$(cut -d' ' -f1 /proc/loadavg)
if awk -v l="$load1" -v c="$cpus" 'BEGIN {exit !(l > c * 2)}'; then
  raise 1 "WARNING: load $load1 is high for $cpus CPU(s)"
fi

# 4) Required services must be active
for svc in $SERVICES; do
  if ! systemctl is-active --quiet "$svc"; then
    raise 2 "CRITICAL: service $svc is not running"
  fi
done

case $status in
  0) echo "OK - disk, memory, load and services ($SERVICES) look healthy" ;;
  *) printf '%s\n' "${messages[@]}" ;;
esac
exit "$status"
