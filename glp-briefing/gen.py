import json, html
tl=json.load(open('timeline.json')); total=round(tl[-1]['start']+tl[-1]['dur'],3)
COL={'open':'#4FC3F7','glp':'#2EC4B6','spill':'#F5B301','emer':'#FF5A5F','close':'#4FC3F7'}
SECNAME={'glp':'GOOD LABORATORY PRACTICE','spill':'SPILL RESPONSE','emer':'EMERGENCY PROCEDURES'}
E=html.escape
els=[];js=[]
els.append(f'<video id="broll" class="clip" data-start="0" data-duration="{total}" data-track-index="0" src="assets/broll.mp4" muted playsinline></video>')
els.append(f'<div id="grade" class="clip" data-start="0" data-duration="{total}" data-track-index="1"></div>')
els.append(f'<audio id="music" data-start="0" data-duration="{total}" data-track-index="20" data-volume="0.16" src="assets/music.wav"></audio>')
for i,s in enumerate(tl):
    sid=s['id']; c=COL[s['sec']]; st=s['start']; d=s['dur']
    els.append(f'<audio id="vo-{sid}" data-start="{s["vo"]}" data-duration="{s["vodur"]}" data-track-index="21" src="assets/vo/{sid}.wav"></audio>')
    a=f'data-start="{st}" data-duration="{d}" data-track-index="{2+i%2}"'
    if sid=='o1':
        els.append(f'''<div id="ov-{sid}" class="clip card" {a}><div class="dim" id="dim-{sid}" style="opacity:0"></div>
<div class="tc"><h1 id="h-{sid}">Chemistry Laboratory Safety</h1><div class="rule" id="r-{sid}" style="background:{c}"></div>
<div class="sub" id="b-{sid}">Good laboratory practice &nbsp;·&nbsp; Spill response &nbsp;·&nbsp; Emergency procedures</div></div></div>''')
        js.append(f'tl.fromTo("#dim-{sid}",{{opacity:0}},{{opacity:1,duration:0.6}},{st});'
                  f'tl.fromTo(["#h-{sid}","#b-{sid}"],{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.8,stagger:0.25,ease:"power3.out"}},{st+0.3});'
                  f'tl.fromTo("#r-{sid}",{{scaleX:0}},{{scaleX:1,duration:0.8,ease:"power3.inOut"}},{st+0.6});'
                  f'tl.to("#ov-{sid} .tc",{{opacity:0,duration:0.5}},{st+d-0.5});')
    elif s['label'].startswith('PART'):
        els.append(f'''<div id="ov-{sid}" class="clip card" {a}><div class="dim" id="dim-{sid}" style="opacity:0"></div>
<div class="pc"><div class="pnum" id="k-{sid}" style="color:{c}">{E(s['label'])}</div><div class="rule" id="r-{sid}" style="background:{c}"></div>
<h2 id="h-{sid}">{E(s['text'])}</h2></div></div>''')
        js.append(f'tl.fromTo("#dim-{sid}",{{opacity:0}},{{opacity:1,duration:0.5}},{st});'
                  f'tl.fromTo("#k-{sid}",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:0.6,ease:"power3.out"}},{st+0.2});'
                  f'tl.fromTo("#r-{sid}",{{scaleX:0}},{{scaleX:1,duration:0.7,ease:"power3.inOut"}},{st+0.35});'
                  f'tl.fromTo("#h-{sid}",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.8,ease:"power3.out"}},{st+0.5});'
                  f'tl.to("#ov-{sid} .pc",{{opacity:0,duration:0.4}},{st+d-0.45});tl.to("#dim-{sid}",{{opacity:0,duration:0.5}},{st+d-0.5});')
    elif sid=='c1':
        els.append(f'''<div id="ov-{sid}" class="clip card" {a}><div class="dim" id="dim-{sid}" style="opacity:0"></div>
<div class="tc"><h2 class="end" id="h-{sid}">Good practice prevents incidents.<br><span style="color:{c}">A practised response limits harm.</span></h2>
<div class="rule" id="r-{sid}" style="background:{c}"></div><div class="sub" id="b-{sid}">Thank you</div></div></div>''')
        js.append(f'tl.fromTo("#dim-{sid}",{{opacity:0}},{{opacity:1,duration:0.8}},{st});'
                  f'tl.fromTo("#h-{sid}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.9,ease:"power3.out"}},{st+0.4});'
                  f'tl.fromTo("#r-{sid}",{{scaleX:0}},{{scaleX:1,duration:0.8}},{st+1.2});'
                  f'tl.fromTo("#b-{sid}",{{opacity:0}},{{opacity:1,duration:0.8}},{st+3.6});'
                  f'tl.to(["#ov-{sid} .tc","#broll"],{{opacity:0,duration:1.2}},{st+d-1.3});')
    elif sid=='o2':
        pass
    else:
        if s['ref']=='illus_spill':
            import math
            cx,cy=960,440
            pads=[]
            ring=[(math.cos(a)*300,math.sin(a)*170) for a in [k*2*math.pi/10 for k in range(10)]]
            inner=[(-120,-45),(0,-45),(120,-45),(-120,45),(0,45),(120,45)]
            for j,(dx,dy) in enumerate(ring+inner):
                pads.append(f'<rect class="pad" id="pd-{sid}-{j}" x="{cx+dx-55:.0f}" y="{cy+dy-40:.0f}" width="110" height="80" rx="8" fill="#eef2f5" stroke="#b9c4cc" stroke-width="3"/>')
            els.append(f'''<div id="il-{sid}" class="clip illus" {a}><svg width="1920" height="1080" viewBox="0 0 1920 1080">
    <rect x="240" y="150" width="1440" height="600" rx="26" fill="#2b3640"/><rect x="240" y="150" width="1440" height="600" rx="26" fill="none" stroke="#3d4b57" stroke-width="4"/>
    <g id="sp-{sid}"><path d="M{cx-330},{cy} C{cx-340},{cy-150} {cx-120},{cy-210} {cx+40},{cy-185} C{cx+230},{cy-205} {cx+350},{cy-110} {cx+335},{cy+10} C{cx+360},{cy+140} {cx+170},{cy+205} {cx-10},{cy+185} C{cx-190},{cy+210} {cx-320},{cy+130} {cx-330},{cy} Z" fill="#c8452f" opacity="0.92"/>
    <ellipse cx="{cx-90}" cy="{cy-70}" rx="90" ry="26" fill="#e9785f" opacity="0.5"/></g>
    {''.join(pads)}
    <text id="st1-{sid}" x="300" y="215" fill="{c}" font-family="Inter" font-weight="800" font-size="34" letter-spacing="2">1 · RING THE EDGE</text>
    <text id="st2-{sid}" x="1620" y="215" text-anchor="end" fill="{c}" font-family="Inter" font-weight="800" font-size="34" letter-spacing="2">2 · WORK INWARDS</text>
    </svg></div>''')
            n1=len(ring)
            js.append(f'tl.fromTo("#il-{sid}",{{opacity:0}},{{opacity:1,duration:0.4}},{st});'
                      f'tl.fromTo("#st1-{sid}",{{opacity:0}},{{opacity:1,duration:0.4}},{st+0.6});'
                      + ''.join(f'tl.fromTo("#pd-{sid}-{j}",{{opacity:0,scale:1.6,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:0.35,ease:"power2.out"}},{st+0.9+j*0.28:.2f});' for j in range(n1))
                      + f'tl.fromTo("#st2-{sid}",{{opacity:0}},{{opacity:1,duration:0.4}},{st+0.9+n1*0.28:.2f});'
                      + ''.join(f'tl.fromTo("#pd-{sid}-{n1+j}",{{opacity:0,scale:1.6,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:0.35,ease:"power2.out"}},{st+1.4+n1*0.28+j*0.35:.2f});' for j in range(len(inner)))
                      + f'tl.to("#sp-{sid}",{{opacity:0.25,duration:2.5}},{st+1.4+n1*0.28:.2f});'
                      f'tl.to("#il-{sid}",{{opacity:0,duration:0.35}},{st+d-0.35});')
        lab=E(s['label']); txt=E(s['text']).replace(' · ','<span class="dot"> · </span>')
        els.append(f'''<div id="ov-{sid}" class="clip lt" {a}><div class="ltbar" id="bar-{sid}" style="background:{c}"></div>
<div class="ltin"><div class="ltlab" id="l-{sid}" style="color:{c}">{lab}</div><div class="lttxt" id="t-{sid}">{txt}</div></div></div>''')
        js.append(f'tl.fromTo("#bar-{sid}",{{scaleY:0}},{{scaleY:1,duration:0.4,ease:"power3.out"}},{st+0.25});'
                  f'tl.fromTo("#l-{sid}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.5,ease:"power3.out"}},{st+0.35});'
                  f'tl.fromTo("#t-{sid}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.6,ease:"power3.out"}},{st+0.5});'
                  f'tl.to("#ov-{sid} .ltin, #bar-{sid}",{{opacity:0,duration:0.3}},{st+d-0.35});')
# section bug
bugs=[]
for sec in ('glp','spill','emer'):
    ss=[s for s in tl if s['sec']==sec]; b=ss[0]['start']+ss[0]['dur']; e=ss[-1]['start']+ss[-1]['dur']
    bugs.append(f'<div id="bug-{sec}" class="clip bug" data-start="{round(b,3)}" data-duration="{round(e-b,3)}" data-track-index="5"><span class="sq" style="background:{COL[sec]}"></span>{SECNAME[sec]}</div>')
    js.append(f'tl.fromTo("#bug-{sec}",{{opacity:0}},{{opacity:1,duration:0.5}},{b+0.1});')
doc=f'''<!doctype html><html><head><meta charset="utf-8"><title>GLP, Spill Response and Emergency Procedures</title>
<script src="assets/gsap.min.js"></script>
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
html,body{{margin:0;background:#000}}
#root{{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:Inter,Arial,sans-serif;color:#fff}}
.clip{{position:absolute;inset:0}}
#broll{{width:1920px;height:1080px;object-fit:cover}}
.illus{{position:absolute;inset:0;width:1920px;height:1080px}}
#grade{{background:radial-gradient(ellipse at center,rgba(0,0,0,0) 55%,rgba(0,0,0,.45) 100%),linear-gradient(to top,rgba(0,0,0,.72) 0%,rgba(0,0,0,.35) 22%,rgba(0,0,0,0) 45%)}}
.dim{{position:absolute;inset:0;background:rgba(6,12,20,.68)}}
.tc{{position:absolute;left:0;right:0;top:330px;text-align:center}}
.kick{{font-size:30px;font-weight:600;letter-spacing:6px}}
h1{{font-size:104px;font-weight:800;margin:24px 0 0;letter-spacing:-2px}}
.rule{{width:180px;height:6px;margin:34px auto;transform-origin:center}}
.sub{{font-size:38px;font-weight:400;color:#dfe6ee}}
.pc{{position:absolute;left:160px;top:380px}}
.pc .rule{{margin:26px 0;transform-origin:left}}
.pnum{{font-size:40px;font-weight:800;letter-spacing:10px}}
h2{{font-size:96px;font-weight:800;margin:0;letter-spacing:-1px}}
h2.end{{font-size:72px;line-height:1.25}}
.fade{{position:absolute;inset:0;background:#000}}
.lt{{}}
.ltbar{{position:absolute;left:120px;top:790px;width:8px;height:176px;transform-origin:top}}
.ltin{{position:absolute;left:128px;top:790px;padding:16px 40px 20px 28px;max-width:1560px;background:linear-gradient(90deg,rgba(5,10,16,.85),rgba(5,10,16,.7) 70%,rgba(5,10,16,0))}}
.ltlab{{font-size:34px;font-weight:800;letter-spacing:3px;text-transform:uppercase;text-shadow:0 2px 10px rgba(0,0,0,.7)}}
.lttxt{{font-size:44px;font-weight:600;margin-top:10px;line-height:1.3;text-shadow:0 2px 14px rgba(0,0,0,.85)}}
.dot{{opacity:.55}}
.bug{{inset:auto;left:120px;top:72px;font-size:28px;font-weight:600;letter-spacing:4px;display:flex;align-items:center;gap:14px;text-shadow:0 2px 8px rgba(0,0,0,.8)}}
.sq{{width:16px;height:16px;display:inline-block}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1920" data-height="1080">
{chr(10).join(els)}
{chr(10).join(bugs)}
</div>
<script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["main"]=tl;
</script></body></html>'''
open('index.html','w').write(doc); print('ok',total)
