#!/usr/bin/env python3
# restart: yes
# Patch 63: clearer laptop error messages (off vs. SSH service not answering). Needs a relay restart (done automatically by the updater).
import os, shutil, sys
RP = os.path.expanduser("~/launcher_relay.py")
r = open(RP).read()
if "# patch 63: laptop errors" in r:
    print("already patched"); sys.exit(0)
OLD = '''        if "timed out" in err or "refused" in err or "No route" in err:
            return False, "Laptop not reachable (is it on?)"
'''
NEW = '''        # patch 63: laptop errors
        if "timed out" in err or "refused" in err or "No route" in err:
            if state.get("laptop"):
                return False, "Laptop is on but its SSH service is not answering (check OpenSSH Server on the laptop)"
            return False, "Laptop is asleep or off - wake it first"
        if "Permission denied" in err or "publickey" in err:
            return False, "Laptop refused the Pi's key (re-add launcher_key on the laptop)"
        if "IDENTIFICATION HAS CHANGED" in err:
            return False, "Laptop identity changed - run ssh-keygen -R 192.168.1.180 on the Pi"
'''
if r.count(OLD) != 1:
    print("COULD NOT PATCH: relay code not recognised"); sys.exit(1)
shutil.copy(RP, RP + ".bakhome63")
open(RP, "w").write(r.replace(OLD, NEW))
print("patched. Relay restarts shortly.")
