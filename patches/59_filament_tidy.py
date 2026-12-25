#!/usr/bin/env python3
# Patch 59: tidier Filament page (AMS slots as cards, slim Log a print bar, small Save button), no page titles on sub pages. Page only, no restart.
import os, shutil, sys
WP = os.path.expanduser("~/launcher_web.html")
w = open(WP).read()
if "/*p59*/" in w:
    print("already patched"); sys.exit(0)
ANCH_CSS = "</style></head><body>"
S = "body:is([data-v=clog],[data-v=cust],[data-v=dlink],[data-v=fil],[data-v=hist],[data-v=keys],[data-v=lfiles],[data-v=mget],[data-v=notes],[data-v=photos],[data-v=prt],[data-v=queue],[data-v=sec],[data-v=shot],[data-v=siri],[data-v=spag],[data-v=srch],[data-v=term],[data-v=tidy],[data-v=tl],[data-v=wid])"
CSS = r'''/*p59*/@media(min-width:760px){
@@S@@.wv #ttl{display:none}
@@S@@.wv header{min-height:0;padding-bottom:0}
body[data-v=fil].wv main>#ac{grid-column:1/-1}
body[data-v=fil].wv #ac>.group{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;background:none;border:0!important;overflow:visible}
body[data-v=fil].wv #ac>.group>.fil{flex-wrap:wrap;gap:8px 10px;padding:12px 14px;background:var(--s1);border-radius:14px;border:1px solid color-mix(in srgb,var(--ink) 8%,transparent)}
body[data-v=fil].wv #ac>.group>.fil+.fil{border-top:1px solid color-mix(in srgb,var(--ink) 8%,transparent)}
body[data-v=fil].wv #ac>.group>.fil .nm{flex:1 1 0;min-width:0}
body[data-v=fil].wv #ac>.group>.fil select{flex:0 0 100%!important;width:100%!important;max-width:none!important}
body[data-v=fil].wv main>.su.card{grid-column:1/-1;display:flex;flex-direction:row;align-items:center;justify-content:flex-start;gap:14px;padding:10px 14px;margin-top:0!important}
body[data-v=fil].wv main>.su.card>b{flex:none;font-size:16px}
body[data-v=fil].wv main>.su.card>div[style*="display:flex"]{flex:1 1 auto!important;min-width:0;margin:0!important}
body[data-v=fil].wv main>.su.card>.btn{flex:none!important;width:150px!important;margin:0!important}
.wv main>.savebar{display:flex;justify-content:flex-end;pointer-events:none;padding:0;bottom:16px}
.wv main>.savebar .btn{width:auto!important;flex:none!important;min-width:190px;padding:0 26px;pointer-events:auto;box-shadow:0 8px 24px rgba(0,0,0,.4)}
}
'''.replace("@@S@@", S)
if w.count(ANCH_CSS) != 1 or "patch 58: live search" not in w:
    print("COULD NOT PATCH: install update 58 first")
    sys.exit(1)
shutil.copy(WP, WP + ".bakhome59")
w = w.replace(ANCH_CSS, CSS + ANCH_CSS)
open(WP, "w").write(w)
print("patched. Reload the app.")
