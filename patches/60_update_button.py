#!/usr/bin/env python3
# Patch 60: "Update app" row on the More page. Runs the update check on the NAS. Page only, no restart.
import os, shutil, sys
WP = os.path.expanduser("~/launcher_web.html")
w = open(WP).read()
if "patch 60: update button" in w:
    print("already patched"); sys.exit(0)
ANCH_JS = "\nstart();\n</script>"
JS = r'''
/* patch 60: update button */
{const f=V.more;V.more=()=>{f();const g=main.querySelector('[data-go="srch"]');
  if(g&&g.parentNode&&!g.parentNode.querySelector('[data-up]'))g.parentNode.insertAdjacentHTML('beforeend',
   rowb({icon:'restart',tile:'c c-teal',title:'Update app',sub:'Check for new changes and apply them',data:' data-up="1"'}))}}
if(!window._hbUp){window._hbUp=1;document.addEventListener('click',async e=>{const b=e.target.closest('[data-up]');if(!b||b._busy)return;
  b._busy=1;toast('Checking for updates...',0);
  const r=await api('/api/exec',{cmd:'bash ~/hb-update.sh',host:'nas',big:1});b._busy=0;
  const o=(r&&(r.out||r.msg))||'';
  if(/HB_RESULT applied=[1-9]/.test(o)){toast('Updated. Reloading...',0);setTimeout(()=>location.reload(),1200)}
  else if(/HB_RESULT applied=0/.test(o))toast('Already up to date',0);
  else toast('Update check failed. See ~/hb-update.log on the NAS',1)},true)}
'''
if w.count(ANCH_JS) != 1 or "/*p59*/" not in w:
    print("COULD NOT PATCH: patch 59 first")
    sys.exit(1)
shutil.copy(WP, WP + ".bakhome60")
w = w.replace(ANCH_JS, "\n" + JS.strip("\n") + ANCH_JS)
open(WP, "w").write(w)
print("patched. Reload the app.")
