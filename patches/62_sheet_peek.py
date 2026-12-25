#!/usr/bin/env python3
# Patch 62: stop a closed bottom sheet peeking out under the tab bar on iPhone. Page only, no restart.
import os, shutil, sys
WP = os.path.expanduser("~/launcher_web.html")
w = open(WP).read()
if "/*p62*/" in w:
    print("already patched"); sys.exit(0)
ANCH_CSS = "</style></head><body>"
CSS = "/*p62*/#sheet:not(.show) .pn,#msheet:not(.show) .pn{transform:translateY(calc(100% + 160px));visibility:hidden}#sheet.show .pn,#msheet.show .pn{visibility:visible}\n"
if w.count(ANCH_CSS) != 1:
    print("COULD NOT PATCH: page layout not recognised")
    sys.exit(1)
shutil.copy(WP, WP + ".bakhome62")
w = w.replace(ANCH_CSS, CSS + ANCH_CSS)
open(WP, "w").write(w)
print("patched. Reload the app.")
