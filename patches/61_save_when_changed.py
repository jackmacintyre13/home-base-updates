#!/usr/bin/env python3
# Patch 61: Filament "Save changes" only shows once something has been edited. Page only, no restart.
import os, shutil, sys
WP = os.path.expanduser("~/launcher_web.html")
w = open(WP).read()
if "patch 61: save when changed" in w:
    print("already patched"); sys.exit(0)
ANCH_JS = "\nstart();\n</script>"
ANCH_CSS = "</style></head><body>"
CSS = "/*p61*/body[data-v=fil] .savebar:not(.dirty){display:none!important}\n"
JS = r'''
/* patch 61: save when changed */
if(!window._hbDirty){window._hbDirty=1;
 const mark=()=>{const s=document.querySelector('.savebar');if(s)s.classList.add('dirty')};
 ['input','change'].forEach(ev=>document.addEventListener(ev,e=>{if(cur!=='fil'||!e.target.closest||!e.target.closest('main'))return;
  if(e.target.dataset&&e.target.dataset.k)mark()},true));
 document.addEventListener('click',e=>{if(cur!=='fil')return;
  if(e.target.closest('button[data-x]'))mark();
  if(e.target.closest('#fs'))setTimeout(()=>{const s=document.querySelector('.savebar');if(s)s.classList.remove('dirty')},700)},true)}
'''
if w.count(ANCH_JS) != 1 or w.count(ANCH_CSS) != 1 or "/*p59*/" not in w:
    print("COULD NOT PATCH: patch 59 first")
    sys.exit(1)
shutil.copy(WP, WP + ".bakhome61")
w = w.replace(ANCH_CSS, CSS + ANCH_CSS).replace(ANCH_JS, "\n" + JS.strip("\n") + ANCH_JS)
open(WP, "w").write(w)
print("patched. Reload the app.")
