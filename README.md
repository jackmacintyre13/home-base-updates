# home-base-updates
Private. Patches for the Home Base app on the Pi NAS.
- `patches/NN_name.py` run once, in order, by `hb-update.sh` (cron every minute, or the Update app button).
- A patch that needs a relay restart has `# restart: yes` in its first 5 lines.
- Applied patches are listed in `~/.hb_applied` on the Pi, log in `~/hb-update.log`.
- Patches 47 to 58 were installed by hand before this repo existed.
