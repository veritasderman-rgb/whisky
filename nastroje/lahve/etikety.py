import json,os
from playwright.sync_api import sync_playwright
D=json.load(open('etikety.json')); os.makedirs('et',exist_ok=True)
import shutil; shutil.copytree('/home/claude/whisky/css','css',dirs_exist_ok=True); shutil.copytree('/home/claude/whisky/fonts','fonts',dirs_exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files']); t=b.new_page(viewport=dict(width=1200,height=1440)); t.goto('file:///home/claude/lahve/etikety.html')
    for w in D:
        pre=t.evaluate("""async w=>{const e=document.getElementById('e');e.className=w.p[4];e.style.setProperty('--p',w.p[0]);e.style.setProperty('--i',w.p[1]);e.style.setProperty('--f',w.p[2]);
        e.innerHTML=`<div class=r1></div><div class=r2></div><div class=c><svg viewBox="0 0 100 100">${w.svg}</svg><div class=kr></div><h1></h1><div class=l></div><div class=o></div><div class=u></div></div><div class=zr></div>`;
        const q=s=>e.querySelector(s);q('.kr').textContent=w.region;q('h1').textContent=w.name;q('.o').innerHTML=w.origin+(w.druh?'<br>'+w.druh:'');q('.u').textContent=w.abv+'   ·   '+w.vol+'   ·   č. '+w.no;await document.fonts.ready;
        let v=190;const h=q('h1'),c=q('.c');do{v-=6;h.style.fontSize=v+'px'}while(v>80&&(h.scrollWidth>h.offsetWidth+1||c.scrollHeight>1440||h.offsetHeight>v*2.0+4||[...c.children].reduce((s,x)=>s+x.offsetHeight,0)>1120));return v}""",w)
        t.locator('#e').screenshot(path=f"et/{w['id']}.png",omit_background=True)
        t.evaluate("document.getElementById('e').classList.add('m')"); t.locator('#e').screenshot(path=f"et/{w['id']}_f.png",omit_background=True)
    b.close()
