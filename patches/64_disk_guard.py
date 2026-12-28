#!/usr/bin/env python3
# Patch 64: disk guard. Every minute, checks the data SSD is mounted from the right device and readable;
# if it dropped off USB and came back, it remounts it and restarts Plex, Samba and the containers.
import os, subprocess, sys, tempfile
SCRIPT = r'''#!/bin/bash
# Home Base disk guard: if the data SSD drops off USB and comes back, remount it and restart what uses it.
UUID=800e9be7-ea61-4dcd-a1fc-2908cff5859d
MP=/srv/dev-disk-by-uuid-$UUID
LOG=${LOG:-/var/log/hb-disk-guard.log}
RUN=${HB_RUN:-/run}
DRY=${HB_DRY:-0}
exec 9>"$RUN/hb-disk-guard.lock"; flock -n 9 || exit 0
say(){ echo "$(date '+%F %T') $*" >> "$LOG"; }
act(){ if [ "$DRY" = 1 ]; then echo "DRY: $*"; else "$@"; fi; }
alert(){ [ "$DRY" = 1 ] && { echo "DRY ALERT: $1"; return; }
  T=$(grep -oP '^NTFY_TOPIC\s*=\s*"\K[^"]+' /home/pi/launcher_relay.py 2>/dev/null)
  [ -n "$T" ] && curl -s -m 8 -H "Title: NAS disk guard" -d "$1" "https://ntfy.sh/$T" >/dev/null 2>&1; }
getdev(){ [ -n "${FAKE_DEV+x}" ] && { echo "$FAKE_DEV"; return; }; readlink -f "/dev/disk/by-uuid/$UUID" 2>/dev/null; }
getsrc(){ [ -n "${FAKE_SRC+x}" ] && { echo "$FAKE_SRC"; return; }; findmnt -n -o SOURCE "$MP" 2>/dev/null; }
canread(){ [ -n "${FAKE_READ+x}" ] && return "$FAKE_READ"; timeout 8 ls "$MP" >/dev/null 2>&1; }
dev=$(getdev); src=$(getsrc)
if [ -z "$dev" ] || { [ -z "${FAKE_DEV+x}" ] && [ ! -b "$dev" ]; }; then
  # disk not present at all: nothing to remount yet
  n=$(( $(cat "$RUN/hb-guard.gone" 2>/dev/null || echo 0) + 1 )); echo $n > "$RUN/hb-guard.gone"
  [ "$n" = 3 ] && { say "disk missing"; alert "NAS disk is not on the USB bus. Check the cable."; }
  exit 0
fi
echo 0 > "$RUN/hb-guard.gone"
if [ "$src" = "$dev" ] && canread; then echo 0 > "$RUN/hb-guard.strikes"; exit 0; fi
s=$(( $(cat "$RUN/hb-guard.strikes" 2>/dev/null || echo 0) + 1 )); echo $s > "$RUN/hb-guard.strikes"
[ "$s" -lt 2 ] && exit 0
echo 0 > "$RUN/hb-guard.strikes"
last=$(cat "$RUN/hb-guard.last" 2>/dev/null || echo 0)
[ $(( $(date +%s) - last )) -lt 300 ] && exit 0
date +%s > "$RUN/hb-guard.last"
say "stale or unreadable mount (mounted=$src now=$dev). Repairing."
alert "NAS disk dropped. Remounting and restarting services."
ids=$(docker ps -q 2>/dev/null); echo "$ids" > "$RUN/hb-guard.containers"
[ -n "$ids" ] && act timeout 90 docker stop $ids
for u in plexmediaserver smbd nmbd; do act systemctl stop $u 2>/dev/null; done
for t in $(findmnt -rn -o TARGET 2>/dev/null | grep -E "^$MP(/|$)" | sort -r); do act umount -l "$t"; done
act mount "$MP" || act mount "$dev" "$MP"
if [ "$DRY" = 1 ] || canread; then
  for u in smbd nmbd plexmediaserver; do act systemctl start $u 2>/dev/null; done
  [ -n "$ids" ] && act docker start $ids
  say "repaired"; alert "NAS disk is back and services are running again."
else
  say "repair failed"; alert "NAS disk repair FAILED. Needs a look (try a reboot)."
fi
'''
UNIT = """[Unit]
Description=Home Base disk guard
[Service]
Type=oneshot
ExecStart=/usr/local/sbin/hb-disk-guard
"""
TIMER = """[Unit]
Description=Home Base disk guard every minute
[Timer]
OnBootSec=3min
OnUnitActiveSec=60s
AccuracySec=5s
[Install]
WantedBy=timers.target
"""
def sh(*a):
    return subprocess.run(["sudo", "-n"] + list(a), capture_output=True, text=True)
cur = ""
try: cur = open("/usr/local/sbin/hb-disk-guard").read()
except Exception: pass
if cur == SCRIPT and os.path.exists("/etc/systemd/system/hb-disk-guard.timer"):
    print("already patched"); sys.exit(0)
d = tempfile.mkdtemp()
for n, c in (("hb-disk-guard", SCRIPT), ("hb-disk-guard.service", UNIT), ("hb-disk-guard.timer", TIMER)):
    open(os.path.join(d, n), "w").write(c)
r = sh("install", "-m", "755", os.path.join(d, "hb-disk-guard"), "/usr/local/sbin/hb-disk-guard")
if r.returncode:
    print("COULD NOT PATCH: sudo not allowed: " + r.stderr.strip()[:80]); sys.exit(1)
sh("install", "-m", "644", os.path.join(d, "hb-disk-guard.service"), "/etc/systemd/system/hb-disk-guard.service")
sh("install", "-m", "644", os.path.join(d, "hb-disk-guard.timer"), "/etc/systemd/system/hb-disk-guard.timer")
sh("systemctl", "daemon-reload")
r = sh("systemctl", "enable", "--now", "hb-disk-guard.timer")
print("patched. Disk guard running every minute." if r.returncode == 0 else "COULD NOT PATCH: " + r.stderr.strip()[:80])
sys.exit(r.returncode)
