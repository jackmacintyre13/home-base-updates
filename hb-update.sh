#!/bin/bash
# Home Base updater: pulls the private updates repo and applies any new patches in order.
R="$HOME/home-base-updates"; STATE="$HOME/.hb_applied"; LOG="$HOME/hb-update.log"
exec 9>/tmp/hb-update.lock; flock -n 9 || { echo "HB_RESULT busy"; exit 0; }
cd "$R" || { echo "HB_RESULT error no repo"; exit 1; }
if ! git fetch -q origin main 2>>"$LOG" || ! git reset -q --hard origin/main 2>>"$LOG"; then echo "HB_RESULT error fetch"; exit 1; fi
touch "$STATE"; n=0
for f in $(ls patches/*.py 2>/dev/null | sort); do
  b=$(basename "$f"); grep -qx "$b" "$STATE" && continue
  out=$(python3 "$f" 2>&1); rc=$?
  echo "$(date '+%F %T') $b rc=$rc $out" >> "$LOG"
  if [ $rc -ne 0 ]; then echo "HB_RESULT error $b"; exit 1; fi
  echo "$b" >> "$STATE"
  case "$out" in *"already patched"*) ;; *) n=$((n+1));; esac
  if head -5 "$f" | grep -q "restart: yes"; then nohup bash -c 'sleep 3; sudo -n systemctl restart launcher-relay' >/dev/null 2>&1 & fi
done
echo "HB_RESULT applied=$n"
