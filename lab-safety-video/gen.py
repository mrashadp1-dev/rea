"""Generates index.html and compositions/*.html from script.py + timings.json."""
import json, os, sys, subprocess, soundfile
sys.path.insert(0, os.path.dirname(__file__))
from script import SCENES
import registry_bits as RB

HERE = os.path.dirname(os.path.abspath(__file__))
TIM = json.load(open(os.path.join(HERE, "timings.json")))

NAVY, PANEL, INK, MUTED = "#0F1B2D", "#172A45", "#F5F7FA", "#9FB0C6"
YEL, CHEM, PHYS, BIO, RED = "#FFC72C", "#FF7A3D", "#3FA7F5", "#2FBF71", "#E5383B"
LEAD, TAIL = 0.5, 1.0

# ---------------------------------------------------------------- icons (pure SVG)
def flask(c, s=120):
    return f'''<svg width="{s}" height="{s}" viewBox="0 0 120 120"><path d="M30 104 L58 54 V16 h24" fill="none"/>
<path d="M46 14 h28 M52 14 v40 L24 104 h72 L68 54 V14" fill="none" stroke="{c}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>
<path d="M36 84 h48 l10 18 h-68 z" fill="{c}" opacity="0.85"/><circle cx="56" cy="70" r="4" fill="{c}"/><circle cx="66" cy="62" r="3" fill="{c}"/></svg>'''

def atom(c, s=120):
    e = "".join(f'<ellipse cx="60" cy="60" rx="50" ry="18" fill="none" stroke="{c}" stroke-width="6" transform="rotate({a} 60 60)"/>' for a in (0, 60, 120))
    return f'<svg width="{s}" height="{s}" viewBox="0 0 120 120">{e}<circle cx="60" cy="60" r="10" fill="{c}"/></svg>'

def cell(c, s=120):
    return f'''<svg width="{s}" height="{s}" viewBox="0 0 120 120"><ellipse cx="60" cy="60" rx="50" ry="42" fill="{c}" fill-opacity="0.18" stroke="{c}" stroke-width="6"/>
<circle cx="66" cy="56" r="16" fill="{c}"/><circle cx="36" cy="72" r="5" fill="{c}"/><circle cx="84" cy="84" r="4" fill="{c}"/><circle cx="40" cy="42" r="4" fill="{c}"/></svg>'''

def tick_svg(i, c):
    return f'''<svg class="tickbox" width="84" height="84" viewBox="0 0 84 84"><rect x="4" y="4" width="76" height="76" rx="16" fill="none" stroke="{c}" stroke-width="5"/>
<path id="{i}" d="M20 44 L36 60 L64 26" fill="none" stroke="{c}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="80" stroke-dashoffset="80"/></svg>'''

def ghs(sym):
    inner = {
        "flame": '<path d="M100 150 C70 150 66 120 80 100 C84 112 92 114 94 108 C90 90 98 70 112 60 C110 78 128 92 128 118 C128 138 116 150 100 150 Z" fill="#111"/><rect x="66" y="152" width="68" height="8" fill="#111"/>',
        "excl": '<rect x="92" y="58" width="16" height="62" rx="6" fill="#111"/><circle cx="100" cy="138" r="10" fill="#111"/>',
        "skull": '<ellipse cx="100" cy="94" rx="34" ry="30" fill="#111"/><rect x="82" y="112" width="36" height="22" rx="5" fill="#111"/><circle cx="88" cy="92" r="9" fill="#fff"/><circle cx="112" cy="92" r="9" fill="#fff"/><path d="M64 142 L136 160 M136 142 L64 160" stroke="#111" stroke-width="9" stroke-linecap="round"/>',
        "corr": '<path d="M62 58 l20 0 l-4 28 l-12 0 z M118 58 l20 0 l-4 28 l-12 0 z" fill="#111"/><circle cx="72" cy="100" r="5" fill="#111"/><circle cx="128" cy="100" r="5" fill="#111"/><rect x="56" y="116" width="40" height="16" fill="#111"/><path d="M104 116 h44 v16 h-44 z" fill="#111"/><path d="M60 146 h84" stroke="#111" stroke-width="8"/>',
    }[sym]
    return f'<svg width="190" height="190" viewBox="0 0 200 200"><polygon points="100,8 192,100 100,192 8,100" fill="#fff" stroke="#E30613" stroke-width="14" stroke-linejoin="round"/>{inner}</svg>'

def nosign(c=RED, s=150):
    return f'<svg class="no" width="{s}" height="{s}" viewBox="0 0 100 100"><circle cx="50" cy="50" r="42" fill="none" stroke="{c}" stroke-width="9"/><path d="M21 21 L79 79" stroke="{c}" stroke-width="9"/></svg>'

# ---------------------------------------------------------------- shared css
BASE_CSS = """
#root { position:absolute; inset:0; overflow:hidden; font-family:'Inter',sans-serif; color:%(ink)s; background:%(bg)s; }
#root .abs { position:absolute; }
#root .h { font-family:'Montserrat',sans-serif; font-weight:800; letter-spacing:-0.02em; line-height:1.05; }
#root .chip { position:absolute; left:150px; top:96px; display:flex; align-items:center; gap:16px; font-family:'Montserrat',sans-serif; font-weight:700; font-size:30px; letter-spacing:0.2em; text-transform:uppercase; color:%(chipc)s; }
#root .chip .dot { width:18px; height:18px; border-radius:50%%; background:%(accent)s; }
#root .cap { font-size:38px; line-height:1.25; font-weight:600; }
#root .sub { font-size:30px; line-height:1.3; color:%(muted)s; font-weight:400; }
#root .card { position:absolute; border-radius:28px; background:%(panel)s; padding:40px; display:flex; gap:36px; align-items:center; }
#root .col { position:absolute; display:flex; flex-direction:column; align-items:center; text-align:center; gap:28px; }
#root .wipe { position:absolute; inset:0; background:%(accent)s; z-index:50; }
#root .bigtitle { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:30px; z-index:40; }
"""

THEMES = {
    "dark": dict(bg=NAVY, ink=INK, muted=MUTED, panel=PANEL, chipc=MUTED),
    "chem": dict(bg="#1A1410", ink=INK, muted="#C9B6A6", panel="#2A1F18", chipc="#F3C3A6"),
    "phys": dict(bg="#0B2545", ink=INK, muted="#A9C7E8", panel="#123563", chipc="#A9C7E8"),
    "bio": dict(bg="#F2F7F1", ink="#12301F", muted="#4D6B58", panel="#FFFFFF", chipc="#1E6B3F"),
    "red": dict(bg="#1B0E10", ink=INK, muted="#E6B4B6", panel="#2E1518", chipc="#F2A1A3"),
}

def chip(label, accent):
    return f'<div class="chip"><span class="dot"></span>{label}</div>'

JS_HELPERS = """
const R=(s,t,o={})=>tl.fromTo(s,{opacity:0,y:o.y??36,x:o.x??0},{opacity:1,y:0,x:0,duration:o.d??0.55,ease:"power3.out"},t);
const P=(s,t,o={})=>tl.fromTo(s,{opacity:0,scale:o.s??0.5},{opacity:1,scale:1,duration:o.d??0.55,ease:"back.out(1.8)",transformOrigin:"50% 50%"},t);
const D=(s,t,d=0.6)=>tl.fromTo(s,{strokeDashoffset:(i,el)=>el.getAttribute('stroke-dasharray')},{strokeDashoffset:0,duration:d,ease:"power2.inOut"},t);
const OUT=(s,t,d=0.35)=>tl.to(s,{opacity:0,duration:d,ease:"power2.in"},t);
"""

def scene_file(sid, theme, accent, css, html, js, dur):
    th = dict(THEMES[theme]); th["accent"] = accent
    return f"""<template>
<style>{BASE_CSS % th}{RB.CSS}{css}</style>
<div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
{html}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{JS_HELPERS}{RB.JS}
{js}
tl.set({{}}, {{}}, {dur - 0.05:.2f});
window.__timelines["{sid}"] = tl;
</script>
</template>
"""

def chapter(sid, title, icon, accent, ink="#fff"):
    html = RB.dwipe(f"{sid}-dw", accent) + f'''
<div id="{sid}-big" class="bigtitle"><div id="{sid}-bigicon">{icon}</div><div class="h" style="font-size:150px;color:{ink}">{title}</div></div>'''
    js = f'''DW("#{sid}-dw",0.05);
P("#{sid}-bigicon",0.35); R("#{sid}-big .h",0.45);'''
    return html, js

# ---------------------------------------------------------------- scenes
def build(sid, T, dur):
    t = lambda i: round(LEAD + T[i], 3)
    end = lambda i: round(LEAD + (T[i + 1] if i + 1 < len(T) else dur) - 0.35, 3)
    css = ""

    if sid == "title":
        css = f"""#root .grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.05) 2px,transparent 2px);background-size:80px 80px;}}
#root .stripe{{position:absolute;left:-200px;bottom:0;width:2400px;height:34px;background:repeating-linear-gradient(45deg,{YEL} 0 34px,#111 34px 68px);}}
#root .pill{{padding:14px 34px;border-radius:999px;font-family:'Montserrat';font-weight:700;font-size:32px;color:#0F1B2D;}}"""
        html = f'''<div class="grid"></div>
<div class="abs" style="left:0;right:0;top:200px;display:flex;justify-content:center;gap:70px">
 <div id="t-i1">{flask(CHEM,140)}</div><div id="t-i2">{atom(PHYS,140)}</div><div id="t-i3">{cell(BIO,140)}</div></div>
<div id="t-h" class="h abs" style="left:0;right:0;top:420px;text-align:center;font-size:132px">Safe labs, <span style="color:{YEL}">every lesson.</span></div>
<div id="t-s" class="abs sub" style="left:0;right:0;top:600px;text-align:center;font-size:40px;color:{MUTED}">A practical safety guide for science teachers</div>
<div class="abs" style="left:0;right:0;top:700px;display:flex;justify-content:center;gap:28px">
 <div id="t-p1" class="pill" style="background:{CHEM}">Chemistry</div><div id="t-p2" class="pill" style="background:{PHYS}">Physics</div><div id="t-p3" class="pill" style="background:{BIO}">Biology</div></div>
<div id="t-stripe" class="stripe"></div>'''
        js = f'''tl.fromTo(["#t-i1","#t-i2","#t-i3"],{{scale:0.85}},{{scale:1,duration:1.2,stagger:0.15,ease:"power2.out",transformOrigin:"50% 50%"}},0);
tl.fromTo("#t-i2 svg",{{rotation:0}},{{rotation:120,duration:{dur},ease:"none",transformOrigin:"50% 50%"}},0);
R("#t-h",{t(0)},{{y:60,d:0.8}}); R("#t-s",{t(1)}); R("#t-p1",{t(1)+1.6});R("#t-p2",{t(1)+2.0});R("#t-p3",{t(1)+2.4});
tl.fromTo("#t-stripe",{{x:0}},{{x:-96*3,duration:{dur},ease:"none"}},0);'''
        return "dark", YEL, css, html, js

    if sid == "why":
        nodes = [("1", "BEFORE", "Plan &amp; prepare", 360), ("2", "DURING", "Supervise &amp; model", 960), ("3", "AFTER", "Clean up &amp; record", 1560)]
        css = f"""#root .node{{position:absolute;top:560px;width:360px;display:flex;flex-direction:column;align-items:center;gap:22px;}}
#root .node .c{{width:120px;height:120px;border-radius:50%;background:{YEL};color:{NAVY};font-family:'Montserrat';font-weight:800;font-size:56px;display:flex;align-items:center;justify-content:center;}}
#root .node .l{{font-family:'Montserrat';font-weight:800;font-size:44px;letter-spacing:0.08em;}}"""
        html = chip("Why it matters", YEL) + f'''
<div id="w-h" class="h abs" style="left:150px;right:150px;top:230px;font-size:96px">Most lab accidents are <span style="color:{YEL}">preventable.</span></div>
<div id="w-line" class="abs" style="left:360px;top:616px;width:1200px;height:8px;background:{YEL};opacity:.5"></div>''' + "".join(
            f'<div id="w-n{i}" class="node" style="left:{x-180}px"><div class="c">{n}</div><div class="l">{l}</div><div class="sub">{s}</div></div>'
            for i, (n, l, s, x) in enumerate(nodes))
        js = f'''R("#w-h",{t(0)});
tl.fromTo("#w-line",{{scaleX:0}},{{scaleX:1,duration:{T[3]-T[1]+0.5:.2f},ease:"none",transformOrigin:"0% 50%"}},{t(1)});
P("#w-n0",{t(1)});P("#w-n1",{t(2)});P("#w-n2",{t(3)});'''
        return "dark", YEL, css, html, js

    if sid in ("before", "after"):
        items = (["Read the risk assessment", "Read the safety data sheets (SDS)", "Trial the practical yourself", "Check equipment &amp; emergency kit"]
                 if sid == "before" else
                 ["Clean the benches", "Dispose of waste correctly", "Lock chemicals &amp; sources away", "Record incidents &amp; near misses"])
        offs = [0, 1, 2, 3] if sid == "before" else [1, 2, 3, 4]
        head = "Prepare<br>first." if sid == "before" else "Finish<br>safely."
        acc = YEL if sid == "before" else BIO
        css = f"""#root .row{{position:absolute;left:820px;width:950px;height:150px;border-radius:26px;background:{PANEL};display:flex;align-items:center;gap:36px;padding:0 40px;}}
#root .row .cap{{font-size:42px;}}"""
        html = chip("Before the lesson" if sid == "before" else "After the lesson", acc) + f'''
<div id="{sid}-h" class="h abs" style="left:150px;top:330px;font-size:120px">{head.replace("first", f'<span style="color:{acc}">first</span>').replace("safely", f'<span style="color:{acc}">safely</span>')}</div>
<div id="{sid}-icon" class="abs" style="left:150px;top:640px">{flask(acc,150) if sid=="before" else cell(acc,150)}</div>''' + "".join(
            f'<div id="{sid}-r{i}" class="row" style="top:{200+i*180}px">{RB.check(f"{sid}-k{i}", acc, "rgba(255,199,44,.16)" if sid=="before" else "rgba(47,191,113,.16)", 84)}<div class="cap">{it}</div></div>'
            for i, it in enumerate(items))
        js = f'R("#{sid}-h",0.15);P("#{sid}-icon",0.4);' + "".join(
            f'R("#{sid}-r{i}",{t(o)},{{x:60,y:0}});CK("#{sid}-k{i}",{t(o)+0.35});' for i, o in enumerate(offs))
        return "dark", acc, css, html, js

    if sid == "brief":
        def pin(i, x, y, label, c, lx, ly):
            return (f'<g id="b-m{i}"><circle cx="{x}" cy="{y}" r="30" fill="{c}"/><circle cx="{x}" cy="{y}" r="12" fill="#fff"/>'
                    f'<rect x="{lx}" y="{ly}" width="{len(label)*19+40}" height="58" rx="14" fill="{c}"/>'
                    f'<text x="{lx+20}" y="{ly+40}" font-family="Montserrat" font-weight="800" font-size="30" fill="#0F1B2D">{label}</text></g>')
        benches = "".join(f'<rect x="{x}" y="{y}" width="260" height="90" rx="10" fill="#2B4266"/>' for y in (190, 360, 530) for x in (200, 560))
        svg = f'''<svg class="abs" style="left:800px;top:190px" width="980" height="760" viewBox="0 0 980 760">
<rect x="20" y="20" width="940" height="720" rx="18" fill="#132339" stroke="#5B7396" stroke-width="8"/>
<rect x="60" y="732" width="150" height="16" fill="#132339"/>
<rect x="200" y="40" width="620" height="70" rx="10" fill="#22385A"/><text x="510" y="86" text-anchor="middle" font-family="Inter" font-size="28" fill="#9FB0C6">TEACHER BENCH</text>
{benches}
{pin(0, 135, 700, "EXIT", BIO, 230, 600)}
{pin(1, 920, 330, "EYEWASH", PHYS, 620, 250)}
{pin(2, 70, 150, "FIRE BLANKET", CHEM, 112, 121)}
{pin(3, 920, 640, "EXTINGUISHER", RED, 600, 560)}
</svg>'''
        html = chip("Brief the class", YEL) + f'''
<div id="b-h" class="h abs" style="left:150px;top:200px;width:600px;font-size:96px">Brief your <span style="color:{YEL}">students.</span></div>
<div id="b-sub" class="abs sub" style="left:150px;top:440px;width:580px">Walk them through the room before anyone touches equipment.</div>
<div id="b-call" class="abs" style="left:150px;top:640px;width:580px;padding:34px;border-radius:24px;background:{YEL};color:{NAVY};font-family:'Montserrat';font-weight:800;font-size:40px;line-height:1.2">…and exactly what to do if something goes wrong.</div>
<div id="b-plan">{svg}</div>'''
        js = f'''R("#b-h",{t(0)});R("#b-sub",{t(0)+0.4});R("#b-plan",0.2,{{y:0,x:80}});
P("#b-m0",{t(1)});P("#b-m1",{t(2)});P("#b-m2",{t(3)});P("#b-m3",{t(3)+0.6});R("#b-call",{t(4)});'''
        return "dark", YEL, css, html, js

    if sid == "ppe":
        svg = f'''<svg class="abs" style="left:660px;top:170px" width="600" height="860" viewBox="660 170 600 860">
<path d="M860 420 Q960 395 1060 420 L1090 640 L1060 640 L1050 480 L1050 770 L870 770 L870 480 L860 640 L830 640 Z" fill="#33496B"/>
<rect x="895" y="770" width="55" height="180" fill="#33496B"/><rect x="970" y="770" width="55" height="180" fill="#33496B"/>
<circle cx="960" cy="320" r="72" fill="#D9A47E"/><path d="M888 315 Q890 240 960 240 Q1030 240 1032 315 Q1010 275 960 272 Q910 275 888 315 Z" fill="#3B2A20"/>
<g id="p-hair" style="opacity:0"><circle cx="1040" cy="282" r="30" fill="#3B2A20"/><rect x="1016" y="300" width="22" height="16" rx="5" fill="{YEL}" transform="rotate(-35 1027 308)"/></g>
<g id="p-coat" style="opacity:0"><path d="M860 420 Q960 395 1060 420 L1090 640 L1060 640 L1050 480 L1050 800 L870 800 L870 480 L860 640 L830 640 Z" fill="#F5F7FA"/><path d="M960 420 L960 800 M930 420 L960 500 L990 420" stroke="#9FB0C6" stroke-width="5" fill="none"/></g>
<g id="p-gog" style="opacity:0"><rect x="896" y="296" width="128" height="46" rx="20" fill="{PHYS}" fill-opacity="0.55" stroke="{YEL}" stroke-width="7"/><path d="M896 318 L888 318 M1024 318 L1032 318" stroke="{YEL}" stroke-width="7"/></g>
<g id="p-shoe" style="opacity:0"><rect x="880" y="945" width="85" height="40" rx="14" fill="{PHYS}"/><rect x="960" y="945" width="85" height="40" rx="14" fill="{PHYS}"/></g>
</svg>'''
        def lab(i, x, y, w, txt, side, lx1, ly, lx2):
            return (f'<div id="p-l{i}" class="abs" style="left:{x}px;top:{y}px;width:{w}px;text-align:{side}"><div class="cap" style="font-size:44px">{txt}</div></div>'
                    f'<svg id="p-ln{i}" class="abs" style="left:0;top:0" width="1920" height="1080"><path d="M{lx1} {ly} L{lx2} {ly}" stroke="{YEL}" stroke-width="4" stroke-dasharray="{abs(lx2-lx1)}" stroke-dashoffset="{abs(lx2-lx1)}"/><circle cx="{lx2}" cy="{ly}" r="8" fill="{YEL}"/></svg>')
        html = chip("Dress for the lab", YEL) + f'''
<div id="p-h" class="h abs" style="left:150px;top:150px;font-size:80px">Every lab, <span style="color:{YEL}">every time.</span></div>
{svg}
{lab(0,150,300,520,"Goggles <b>over the eyes</b> — not on the forehead","right",690,322,900)}
{lab(1,150,560,520,"Lab coat or apron","right",690,590,850)}
{lab(2,1280,250,500,"Long hair tied back","left",1250,282,1070)}
{lab(3,1280,930,500,"Closed shoes","left",1250,965,1045)}'''
        js = f'''R("#p-h",{t(0)});
P("#p-gog",{t(1)},{{s:1.4}});R("#p-l0",{t(1)},{{x:-30,y:0}});D("#p-ln0 path",{t(1)});
tl.fromTo("#p-coat",{{opacity:0}},{{opacity:1,duration:0.5}},{t(2)});R("#p-l1",{t(2)},{{x:-30,y:0}});D("#p-ln1 path",{t(2)});
P("#p-hair",{t(3)},{{s:1.4}});R("#p-l2",{t(3)},{{x:30,y:0}});D("#p-ln2 path",{t(3)});
P("#p-shoe",{t(4)},{{s:1.3}});R("#p-l3",{t(4)},{{x:30,y:0}});D("#p-ln3 path",{t(4)});
tl.set(["#p-ln0","#p-ln1","#p-ln2","#p-ln3"],{{opacity:1}},0);'''
        return "dark", YEL, css, html, js

    if sid in ("conduct", "bio2"):
        if sid == "conduct":
            cards = [("No food or drink", '<path d="M30 30 h50 l-6 60 h-38 z" fill="none" stroke="#fff" stroke-width="7"/><path d="M80 44 q18 0 18 16 q0 16 -20 16" fill="none" stroke="#fff" stroke-width="7"/>', True),
                     ("Bags off the floor,<br>aisles clear", '<rect x="26" y="36" width="58" height="62" rx="12" fill="none" stroke="#fff" stroke-width="7"/><path d="M40 36 q15 -24 30 0" fill="none" stroke="#fff" stroke-width="7"/><path d="M36 66 h38" stroke="#fff" stroke-width="6"/>', False),
                     ("No running,<br>no horseplay", '<circle cx="60" cy="26" r="11" fill="#fff"/><path d="M56 40 L48 70 L30 90 M48 70 L70 88 M56 44 L80 58 M54 46 L32 56" stroke="#fff" stroke-width="8" stroke-linecap="round" fill="none"/>', True),
                     ("Report <b>every</b> spill, breakage<br>or injury — however small", '<path d="M22 50 L70 26 V94 L22 70 Z" fill="none" stroke="#0F1B2D" stroke-width="7" stroke-linejoin="round"/><path d="M80 44 q10 16 0 32 M88 34 q20 26 0 52" fill="none" stroke="#0F1B2D" stroke-width="6"/>', None)]
            acc, theme, head, chipl = YEL, "dark", "Lab conduct", "Conduct"
        else:
            cards = [("Cut <b>away</b> from the body", f'<path d="M14 64 L70 54 L104 58 L70 66 Z" fill="#9FB0C6"/><rect x="0" y="58" width="30" height="14" rx="5" fill="#4D6B58"/><path d="M60 86 H104 M94 76 L106 86 L94 96" stroke="{BIO}" stroke-width="6" fill="none" stroke-linecap="round"/>', None),
                     ("Blades go in the<br>sharps bin", f'<rect x="26" y="34" width="68" height="70" rx="8" fill="{YEL}"/><rect x="20" y="24" width="80" height="16" rx="4" fill="#C9361C"/><path d="M50 30 h20" stroke="#fff" stroke-width="5"/>', None),
                     ("Check allergies:<br>latex, plants, animals", f'<path d="M60 16 L104 96 H16 Z" fill="none" stroke="{CHEM}" stroke-width="8" stroke-linejoin="round"/><rect x="55" y="44" width="10" height="28" rx="4" fill="{CHEM}"/><circle cx="60" cy="83" r="6" fill="{CHEM}"/>', None),
                     ("Disinfect benches,<br>wash hands after", f'<path d="M30 100 V60 q0 -10 10 -10 h30 v50 z" fill="{BIO}"/><rect x="40" y="30" width="22" height="20" fill="{BIO}"/><path d="M62 36 h22" stroke="{BIO}" stroke-width="7"/><circle cx="96" cy="30" r="4" fill="{PHYS}"/><circle cx="104" cy="42" r="4" fill="{PHYS}"/><circle cx="94" cy="50" r="4" fill="{PHYS}"/>', None)]
            acc, theme, head, chipl = BIO, "bio", "Dissection &amp; hygiene", "Biology"
        css = f"""#root .card{{width:780px;height:250px;}}
#root .card .cap{{font-size:42px;}}
#root .card.hl{{background:{YEL};color:#0F1B2D;}}
#root .ic{{position:relative;width:130px;height:130px;flex:none;}}
#root .ic .no{{position:absolute;left:-10px;top:-10px;}}"""
        pos = [(150, 300), (990, 300), (150, 600), (990, 600)]
        body = ""
        for i, ((txt, ic, no), (x, y)) in enumerate(zip(cards, pos)):
            hl = " hl" if (sid == "conduct" and i == 3) else ""
            shadow = ";box-shadow:0 8px 30px rgba(20,60,35,.10)" if theme == "bio" else ""
            nosvg = nosign(RED, 150) if no else ""
            body += f'<div id="{sid}-c{i}" class="card{hl}" style="left:{x}px;top:{y}px{shadow}"><div class="ic"><svg width="130" height="130" viewBox="0 0 120 120">{ic}</svg>{nosvg}</div><div class="cap">{txt}</div></div>'
        html = chip(chipl, acc) + f'<div id="{sid}-h" class="h abs" style="left:150px;top:150px;font-size:84px">{head}</div>' + body
        js = f'R("#{sid}-h",0.1);' + "".join(f'R("#{sid}-c{i}",{t(i)});' for i in range(4)) + f'P("#{sid}-c3 .ic",{t(3)+0.2});'
        if sid == "bio2":
            js = f'tl.set("#{sid}-h",{{opacity:1}},0);' + js
        return theme, acc, css, html, js

    if sid == "chem1":
        ch_html, ch_js = chapter(sid, "Chemistry", flask("#fff", 180), CHEM)
        names = [("flame", "Flammable"), ("excl", "Harmful"), ("skull", "Toxic"), ("corr", "Corrosive")]
        dia = "".join(f'<div id="c1-g{i}" class="col" style="left:{170+i*330}px;top:230px;width:260px">{ghs(s)}<div class="cap">{n}</div></div>' for i, (s, n) in enumerate(names))
        sds = f'''<div id="c1-sds" class="col" style="left:1490px;top:230px;width:280px"><svg width="170" height="200" viewBox="0 0 170 200"><path d="M10 10 h110 l40 40 v140 h-150 z" fill="#fff"/><path d="M120 10 v40 h40" fill="#ddd"/>
<text x="85" y="110" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="46" fill="{CHEM}">SDS</text><path d="M35 140 h100 M35 160 h80" stroke="#bbb" stroke-width="8"/></svg><div class="cap">Safety data sheet</div></div>'''
        bottle = f'<svg width="150" height="170" viewBox="0 0 150 170"><rect x="55" y="8" width="40" height="26" rx="4" fill="#8a6a55"/><path d="M45 34 h60 v20 l20 20 v86 h-100 v-86 l20 -20 z" fill="#5a4436"/><rect x="34" y="88" width="82" height="50" rx="6" fill="#fff"/><path d="M44 104 h60 M44 120 h40" stroke="{CHEM}" stroke-width="7"/></svg>'
        html = ch_html + chip("Chemistry", CHEM) + dia + sds + f'''
<div id="c1-b1" class="card" style="left:150px;top:690px;width:780px;height:250px"><div>{bottle}</div><div class="cap" style="font-size:44px">Label <b>every</b> container</div></div>
<div id="c1-b2" class="card" style="left:990px;top:690px;width:780px;height:250px"><div style="position:relative;width:150px;height:170px">{bottle}<div class="abs" style="left:0;top:10px">{nosign(RED,150)}</div></div><div class="cap" style="font-size:40px">Never pour back into the stock bottle</div></div>'''
        js = ch_js + f'''OUT("#{sid}-big",{t(1)-0.4});''' + "".join(f'P("#c1-g{i}",{t(1)+0.25*i});' for i in range(4)) + f'P("#c1-sds",{t(1)+1.2});R("#c1-b1",{t(2)});R("#c1-b2",{t(3)});'
        return "chem", CHEM, "", html, js

    if sid == "chem2":
        beaker = lambda liquid: f'<svg width="110" height="118" viewBox="0 0 150 160"><path d="M25 20 v120 q0 10 10 10 h80 q10 0 10 -10 v-120" fill="none" stroke="#fff" stroke-width="7"/><rect x="32" y="80" width="86" height="64" fill="{liquid}" fill-opacity="0.8"/></svg>'
        mix = f'''<svg width="300" height="300" viewBox="0 0 300 300"><path d="M40 60 h50 v40 l20 40 v60 h-90 v-60 l20 -40 z" fill="{PHYS}" fill-opacity="0.6" stroke="#fff" stroke-width="6"/>
<path d="M210 60 h50 v40 l20 40 v60 h-90 v-60 l20 -40 z" fill="{CHEM}" fill-opacity="0.6" stroke="#fff" stroke-width="6"/>
<path d="M110 250 h80 l-10 40 h-60 z" fill="#fff" fill-opacity="0.3" stroke="#fff" stroke-width="6"/><path d="M100 170 L140 240 M200 170 L160 240" stroke="#fff" stroke-width="6" stroke-dasharray="10 10"/>
<circle cx="150" cy="160" r="128" fill="none" stroke="{RED}" stroke-width="12"/><path d="M60 70 L240 250" stroke="{RED}" stroke-width="12"/></svg>'''
        waft = f'''<svg width="300" height="300" viewBox="0 0 300 300"><path d="M70 270 v-120 q0 -10 10 -10 h60 q10 0 10 10 v120 z" fill="none" stroke="#fff" stroke-width="7"/>
<g id="c2-hand"><path d="M150 120 q40 -40 90 -30 l20 0 q10 0 10 10 q0 10 -10 10 l-40 0" fill="none" stroke="{CHEM}" stroke-width="10" stroke-linecap="round"/></g>
<path d="M90 120 q10 -20 0 -40 q-10 -20 0 -40 M120 120 q10 -20 0 -40 q-10 -20 0 -40" stroke="#C9B6A6" stroke-width="5" fill="none" stroke-linecap="round"/></svg>'''
        html = chip("Chemistry", CHEM) + f'''
<div id="c2-b" class="col" style="left:120px;top:250px;width:540px;gap:24px">
 <div id="c2-ok" class="card" style="position:relative;width:540px;padding:28px 30px;gap:24px">{beaker(PHYS)}<div style="text-align:left"><div class="h" style="font-size:40px;color:{BIO}">✓ Acid → water</div><div class="sub" style="font-size:28px">Add acid slowly to water</div></div></div>
 <div id="c2-no" class="card" style="position:relative;width:540px;padding:28px 30px;gap:24px">{beaker(CHEM)}<div style="text-align:left"><div class="h" style="font-size:40px;color:{RED}">✗ Water → acid</div><div class="sub" style="font-size:28px">Never: it can spit and boil</div></div></div>
</div>
<div id="c2-a" class="col" style="left:720px;top:230px;width:480px">{mix}<div class="cap" style="position:relative">Never mix chemicals<br><span style="position:relative;display:inline-block;white-space:nowrap">unless the method says so{RB.marker("c2-mk", "100%", YEL)}</span></div></div>
<div id="c2-c" class="col" style="left:1290px;top:230px;width:480px">{waft}<div class="cap">Smell only by wafting, never sniff directly</div></div>'''
        js = f'''R("#c2-ok",{t(0)});R("#c2-no",{t(1)});R("#c2-a",{t(2)});D("#c2-mk",{t(2)+0.9},0.6);R("#c2-c",{t(3)});
tl.fromTo("#c2-hand",{{rotation:-12}},{{rotation:12,duration:0.45,ease:"sine.inOut",yoyo:true,repeat:3,transformOrigin:"0% 100%"}},{t(3)+0.3});'''
        return "chem", CHEM, "", html, js

    if sid == "chem3":
        flame = '<path d="M0 0 C-20 -10 -18 -40 0 -70 C18 -40 20 -10 0 0 Z" fill="#3FA7F5"/><path d="M0 0 C-10 -6 -9 -24 0 -42 C9 -24 10 -6 0 0 Z" fill="#FFC72C"/>'
        tube = f'''<svg width="340" height="300" viewBox="0 0 340 300"><g transform="translate(120 260)"><rect x="-30" y="0" width="60" height="20" fill="#8a6a55"/><g id="c3-f1">{flame}</g></g>
<g transform="rotate(-40 170 150)"><rect x="140" y="60" width="40" height="150" rx="20" fill="none" stroke="#fff" stroke-width="7"/><rect x="146" y="150" width="28" height="54" rx="14" fill="{CHEM}"/></g>
<path d="M230 70 L310 20 M290 18 L312 18 L306 40" stroke="{YEL}" stroke-width="8" fill="none" stroke-linecap="round"/></svg>'''
        bunsen = f'''<svg width="300" height="300" viewBox="0 0 300 300"><rect x="130" y="140" width="40" height="120" fill="#9FB0C6"/><rect x="90" y="255" width="120" height="22" rx="6" fill="#9FB0C6"/>
<g transform="translate(150 140)"><g id="c3-f2"><g transform="scale(1.8)">{flame}</g></g></g></svg>'''
        flam = f'''<svg width="340" height="300" viewBox="0 0 340 300"><path d="M30 120 h60 v-30 h30 v30 h10 v150 h-100 z" fill="#5a4436" stroke="#fff" stroke-width="5"/>
<g transform="translate(80 200) scale(0.42) translate(-100 -100)"><polygon points="100,8 192,100 100,192 8,100" fill="#fff" stroke="#E30613" stroke-width="14"/><path d="M100 150 C70 150 66 120 80 100 C84 112 92 114 94 108 C90 90 98 70 112 60 C110 78 128 92 128 118 C128 138 116 150 100 150 Z" fill="#111"/></g>
<g transform="translate(280 260)"><rect x="-26" y="0" width="52" height="18" fill="#8a6a55"/><g id="c3-f3">{flame}</g></g>
<path d="M150 230 H240 M150 230 l14 -10 M150 230 l14 10 M240 230 l-14 -10 M240 230 l-14 10" stroke="{YEL}" stroke-width="6" fill="none" stroke-linecap="round"/></svg>'''
        html = chip("Chemistry", CHEM) + f'''
<div id="c3-a" class="col" style="left:150px;top:230px;width:480px">{tube}<div class="cap">Point heated tubes <b>away</b> from everyone</div></div>
<div id="c3-b" class="col" style="left:720px;top:230px;width:480px">{bunsen}<div class="cap">Never leave a lit Bunsen burner unattended</div></div>
<div id="c3-c" class="col" style="left:1290px;top:230px;width:480px">{flam}<div class="cap">Keep flammable liquids well away from any flame</div></div>'''
        js = f'''R("#c3-a",{t(0)});R("#c3-b",{t(1)});R("#c3-c",{t(2)});
tl.fromTo(["#c3-f1","#c3-f2","#c3-f3"],{{scaleY:0.85}},{{scaleY:1.1,duration:0.18,ease:"sine.inOut",yoyo:true,repeat:{int(dur/0.18)},transformOrigin:"50% 100%"}},0);'''
        return "chem", CHEM, "", html, js

    if sid == "phys1":
        ch_html, ch_js = chapter(sid, "Physics", atom("#fff", 180), PHYS)
        css = """#root .bp{position:absolute;inset:0;background-image:linear-gradient(rgba(169,199,232,.08) 2px,transparent 2px),linear-gradient(90deg,rgba(169,199,232,.08) 2px,transparent 2px);background-size:60px 60px;}"""
        circuit = f'''<svg width="320" height="260" viewBox="0 0 320 260"><path id="ph1-w" d="M60 130 V40 H260 V220 H60 V170" fill="none" stroke="{PHYS}" stroke-width="8" stroke-dasharray="900" stroke-dashoffset="900"/>
<path d="M40 150 h40 M50 170 h20" stroke="#fff" stroke-width="8"/><circle cx="260" cy="130" r="30" fill="{YEL}" stroke="#fff" stroke-width="6"/><text x="150" y="150" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="40" fill="#fff">≤12V</text></svg>'''
        water = f'''<svg width="320" height="260" viewBox="0 0 320 260"><path d="M100 40 C70 90 60 110 60 140 a40 40 0 0 0 80 0 c0 -30 -10 -50 -40 -100 Z" fill="{PHYS}"/>
<rect x="190" y="90" width="70" height="90" rx="12" fill="#fff"/><path d="M210 90 v-30 M240 90 v-30" stroke="#fff" stroke-width="10"/><path d="M225 180 v50" stroke="#fff" stroke-width="10"/>
<path d="M150 120 l25 0" stroke="{RED}" stroke-width="10"/><path d="M150 150 l25 0" stroke="{RED}" stroke-width="10"/></svg>'''
        hot = f'''<svg width="320" height="260" viewBox="0 0 320 260"><rect x="40" y="150" width="240" height="70" rx="12" fill="#9FB0C6"/><rect id="ph1-plate" x="60" y="132" width="200" height="22" rx="8" fill="#5c6b80"/>
<g id="ph1-heat" style="opacity:0"><path d="M100 110 q15 -20 0 -40 q-15 -20 0 -40 M160 110 q15 -20 0 -40 q-15 -20 0 -40 M220 110 q15 -20 0 -40 q-15 -20 0 -40" stroke="{CHEM}" stroke-width="7" fill="none" stroke-linecap="round"/></g></svg>'''
        html = '<div class="bp"></div>' + ch_html + chip("Physics", PHYS) + f'''
<div id="ph1-k" class="h abs" style="left:150px;top:160px;font-size:84px">The hazard is <span style="color:{YEL}">energy.</span></div>
<div id="ph1-a" class="col" style="left:150px;top:420px;width:480px">{circuit}<div class="cap">Low-voltage supplies — check every cable</div></div>
<div id="ph1-b" class="col" style="left:720px;top:420px;width:480px">{water}<div class="cap">Keep water away from electrics</div></div>
<div id="ph1-c" class="col" style="left:1290px;top:420px;width:480px">{hot}<div class="cap">A hot plate can <b>look</b> cold</div></div>'''
        js = ch_js + f'''OUT("#{sid}-big",{t(1)-0.4});R("#ph1-k",{t(1)});R("#ph1-a",{t(2)});D("#ph1-w",{t(2)+0.3},1.2);R("#ph1-b",{t(3)});
R("#ph1-c",{t(4)});tl.fromTo("#ph1-heat",{{opacity:0}},{{opacity:0.9,duration:0.6,yoyo:true,repeat:3}},{t(4)+0.6});'''
        return "phys", PHYS, css, html, js

    if sid == "phys2":
        css = """#root .bp{position:absolute;inset:0;background-image:linear-gradient(rgba(169,199,232,.08) 2px,transparent 2px),linear-gradient(90deg,rgba(169,199,232,.08) 2px,transparent 2px);background-size:60px 60px;}"""
        laser = f'''<svg width="760" height="420" viewBox="0 0 760 420"><circle cx="640" cy="110" r="44" fill="#D9A47E"/><rect x="610" y="160" width="60" height="200" rx="20" fill="#33496B"/>
<path d="M20 110 H580" stroke="#fff" stroke-width="4" stroke-dasharray="14 12" opacity="0.6"/><text x="20" y="52" font-family="Inter" font-size="28" fill="#A9C7E8">eye level</text>
<path d="M160 90 L540 130 M160 130 L540 90" stroke="{RED}" stroke-width="7" opacity="0.9"/>
<rect x="40" y="300" width="120" height="50" rx="8" fill="#9FB0C6"/><rect x="0" y="350" width="560" height="16" fill="#5c6b80"/>
<path id="ph2-beam" d="M160 325 H520" stroke="{RED}" stroke-width="8" stroke-dasharray="360" stroke-dashoffset="360"/><rect x="520" y="290" width="18" height="60" fill="#fff"/></svg>'''
        proj = f'''<svg width="760" height="420" viewBox="0 0 760 420"><rect id="ph2-zone" style="opacity:0" x="300" y="80" width="440" height="300" rx="16" fill="{YEL}" fill-opacity="0.12" stroke="{YEL}" stroke-width="5" stroke-dasharray="16 12"/>
<path id="ph2-arc" d="M60 360 Q380 -60 700 360" fill="none" stroke="#A9C7E8" stroke-width="5" stroke-dasharray="900" stroke-dashoffset="900"/>
<rect x="30" y="340" width="80" height="40" rx="6" fill="#9FB0C6"/><g id="ph2-ball"><circle cx="60" cy="350" r="22" fill="{CHEM}"/></g>
<g id="ph2-gog" style="opacity:0" transform="translate(470 180)"><rect x="0" y="0" width="160" height="60" rx="26" fill="{PHYS}" fill-opacity="0.5" stroke="{YEL}" stroke-width="8"/><path d="M80 0 v60" stroke="{YEL}" stroke-width="6"/></g></svg>'''
        html = '<div class="bp"></div>' + chip("Physics", PHYS) + f'''
<div id="ph2-a" class="abs" style="left:150px;top:200px;width:780px">{laser}<div class="cap" style="margin-top:30px">Lasers: <b>never</b> at eye level, never pointed at anyone</div></div>
<div id="ph2-b" class="abs" style="left:1000px;top:200px;width:780px">{proj}<div id="ph2-bc" class="cap" style="margin-top:30px">Moving masses, springs &amp; projectiles</div><div id="ph2-bc2" class="cap" style="opacity:0;color:{YEL}">→ eye protection + a clear zone</div></div>'''
        js = f'''R("#ph2-a",{t(0)});D("#ph2-beam",{t(0)+0.6},0.5);
R("#ph2-b",{t(1)},{{x:40,y:0}});D("#ph2-arc",{t(1)+0.3},1.2);
tl.fromTo("#ph2-ball",{{x:0}},{{x:640,duration:1.6,ease:"none"}},{t(1)+0.5});
tl.fromTo("#ph2-ball",{{y:0}},{{y:-215,duration:0.8,ease:"power2.out"}},{t(1)+0.5});tl.to("#ph2-ball",{{y:0,duration:0.8,ease:"power2.in"}},{t(1)+1.3});
tl.fromTo("#ph2-zone",{{opacity:0}},{{opacity:1,duration:0.5}},{t(2)});P("#ph2-gog",{t(2)+0.3});R("#ph2-bc2",{t(2)});'''
        return "phys", PHYS, css, html, js

    if sid == "phys3":
        css = """#root .bp{position:absolute;inset:0;background-image:linear-gradient(rgba(169,199,232,.08) 2px,transparent 2px),linear-gradient(90deg,rgba(169,199,232,.08) 2px,transparent 2px);background-size:60px 60px;}
#root .row{position:absolute;left:900px;width:870px;height:180px;border-radius:26px;background:#123563;display:flex;align-items:center;gap:40px;padding:0 44px;}
#root .row .h{font-size:46px;} #root .row .sub{font-size:30px;}"""
        blades = "".join(f'<path d="M0 0 L{120*__import__("math").cos(__import__("math").radians(a-30)):.1f} {120*__import__("math").sin(__import__("math").radians(a-30)):.1f} A120 120 0 0 1 {120*__import__("math").cos(__import__("math").radians(a+30)):.1f} {120*__import__("math").sin(__import__("math").radians(a+30)):.1f} Z" fill="#111"/>' for a in (-90, 30, 150))
        tref = f'<svg width="560" height="560" viewBox="-160 -160 320 320"><circle r="155" fill="{YEL}"/><g id="ph3-tr">{blades}<circle r="40" fill="{YEL}"/><circle r="26" fill="#111"/></g></svg>'
        rows = [("Tongs, at arm's length", "Distance cuts the dose", '<path d="M10 100 L70 20 M30 100 L80 30" stroke="#fff" stroke-width="8" stroke-linecap="round"/><circle cx="82" cy="22" r="10" fill="#FFC72C"/>'),
                ("Shortest time possible", "Out, use, straight back", '<circle cx="50" cy="58" r="38" fill="none" stroke="#fff" stroke-width="8"/><path d="M50 58 V34 M50 58 L66 66" stroke="#FFC72C" stroke-width="7" stroke-linecap="round"/><rect x="42" y="8" width="16" height="10" fill="#fff"/>'),
                ("Sign back in, lock away", "Logged and secure", '<rect x="18" y="50" width="64" height="50" rx="8" fill="#fff"/><path d="M32 50 V36 a18 18 0 0 1 36 0 V50" fill="none" stroke="#fff" stroke-width="8"/><circle cx="50" cy="74" r="7" fill="#0B2545"/>')]
        html = '<div class="bp"></div>' + chip("Physics · Radioactive sources", PHYS) + f'<div id="ph3-t" class="abs" style="left:190px;top:260px">{tref}</div>' + "".join(
            f'<div id="ph3-r{i}" class="row" style="top:{230+i*220}px"><svg width="100" height="110" viewBox="0 0 100 110">{ic}</svg><div><div class="h">{a}</div><div class="sub">{b}</div></div></div>'
            for i, (a, b, ic) in enumerate(rows))
        js = f'''P("#ph3-t",0.1,{{s:0.7}});tl.fromTo("#ph3-tr",{{rotation:0}},{{rotation:90,duration:{dur},ease:"none",transformOrigin:"50% 50%"}},0);
R("#ph3-r0",{t(0)},{{x:60,y:0}});R("#ph3-r1",{t(1)},{{x:60,y:0}});R("#ph3-r2",{t(2)},{{x:60,y:0}});'''
        return "phys", PHYS, css, html, js

    if sid == "bio1":
        ch_html, ch_js = chapter(sid, "Biology", cell("#12301F", 180), BIO, ink="#12301F")
        import math
        cols = [(60 + 160 * math.cos(a * 2.4), 60 + 150 * math.sin(a * 2.4) * 0.9, 10 + (a * 7) % 14) for a in range(1, 22)]
        dots = "".join(f'<circle class="col-dot" cx="{240+x-60:.0f}" cy="{240+y-60:.0f}" r="{r:.0f}" fill="{["#E9C46A","#F4A261","#2A9D8F","#E76F51"][i%4]}"/>' for i, (x, y, r) in enumerate(cols))
        tapes = "".join(f'<rect class="tape" style="opacity:0" x="{x}" y="{y}" width="90" height="34" rx="6" fill="#F5E6A8" fill-opacity="0.9" transform="rotate({rot} {x+45} {y+17})"/>' for x, y, rot in ((195, 22, 0), (195, 424, 0), (-5, 223, 90), (395, 223, 90)))
        dish = f'<svg width="480" height="480" viewBox="0 0 480 480"><circle cx="240" cy="240" r="215" fill="#FBF3D9" stroke="#9BB5A3" stroke-width="10"/><circle cx="240" cy="240" r="190" fill="none" stroke="#D5E3D8" stroke-width="4"/>{dots}{tapes}</svg>'
        therm = f'''<svg width="230" height="480" viewBox="0 0 230 480"><rect x="55" y="20" width="50" height="380" rx="25" fill="#fff" stroke="#9BB5A3" stroke-width="6"/><circle cx="80" cy="420" r="48" fill="{RED}"/>
<rect id="b1-merc" x="66" y="120" width="28" height="300" rx="14" fill="{RED}"/><path d="M110 120 h40" stroke="#12301F" stroke-width="5"/><text x="112" y="108" font-family="Montserrat" font-weight="800" font-size="30" fill="#12301F">30°C</text></svg>'''
        html = ch_html + chip("Biology · Microbiology", BIO) + f'''
<div id="b1-d" class="abs" style="left:150px;top:250px">{dish}</div>
<div id="b1-th" class="abs" style="left:700px;top:250px">{therm}</div>
<div class="abs" style="left:960px;top:260px;width:810px;display:flex;flex-direction:column;gap:46px">
<div id="b1-c0"><div class="h" style="font-size:58px">Treat every culture as a <span style="color:#1E7A47">potential pathogen.</span></div></div>
<div id="b1-c1" class="cap" style="font-size:42px">✓ Aseptic technique · tape plates closed</div>
<div id="b1-c2" class="cap" style="font-size:42px">✓ Incubate at <b>30 °C or below</b><br>✓ Never open a grown plate</div></div>'''
        js = ch_js + f'''OUT("#{sid}-big",{t(1)-0.4});R("#b1-d",{t(1)-0.2});R("#b1-c0",{t(1)});
tl.fromTo("#b1-d .col-dot",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:0.5,stagger:0.06,ease:"back.out(2)"}},{t(1)+0.3});
tl.fromTo("#b1-d .tape",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.35,stagger:0.15,ease:"power3.out",transformOrigin:"50% 50%"}},{t(2)});R("#b1-c1",{t(2)});
R("#b1-th",{t(3)});tl.fromTo("#b1-merc",{{scaleY:0.08}},{{scaleY:1,duration:1.4,ease:"power2.out",transformOrigin:"50% 100%"}},{t(3)+0.3});R("#b1-c2",{t(3)+0.3});'''
        return "bio", BIO, "", html, js

    if sid == "emergency":
        css = f"""#root .pulse{{position:absolute;inset:0;background:radial-gradient(circle at 50% 40%, rgba(229,56,59,.35), transparent 60%);}}
#root .num{{font-family:'Montserrat';font-weight:800;font-size:170px;line-height:1;color:{INK};font-variant-numeric:tabular-nums;}}"""
        eye = f'<svg width="200" height="170" viewBox="0 0 200 170"><path d="M20 85 Q100 10 180 85 Q100 160 20 85 Z" fill="none" stroke="#fff" stroke-width="8"/><circle cx="100" cy="85" r="28" fill="{PHYS}"/><path d="M70 20 q-6 -14 0 -18 M100 14 q-6 -10 0 -14 M130 20 q6 -14 0 -18" stroke="{PHYS}" stroke-width="6" fill="none"/></svg>'
        shower = f'<svg width="200" height="190" viewBox="0 0 200 190"><path d="M100 10 v40 M60 50 h80 l-12 20 h-56 z" fill="#fff" stroke="#fff" stroke-width="8" stroke-linejoin="round"/>' + "".join(f'<path class="drop" d="M{x} 90 v24" stroke="{PHYS}" stroke-width="7" stroke-linecap="round"/>' for x in (70, 90, 110, 130)) + '<circle cx="100" cy="150" r="22" fill="#D9A47E"/></svg>'
        cut = f'''<svg width="320" height="190" viewBox="0 0 320 190"><circle cx="60" cy="80" r="46" fill="none" stroke="#fff" stroke-width="8"/><path d="M60 34 v92" stroke="{YEL}" stroke-width="10"/>
<circle cx="170" cy="80" r="46" fill="none" stroke="#fff" stroke-width="8"/><path d="M170 50 v30" stroke="#fff" stroke-width="9" stroke-linecap="round"/><path d="M152 60 a26 26 0 1 0 36 0" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"/>
<rect x="234" y="34" width="80" height="92" rx="12" fill="#fff"/><path d="M274 56 v48 M250 80 h48" stroke="{BIO}" stroke-width="14"/></svg>'''
        html = f'<div class="pulse" id="e-pulse"></div>' + chip("In an emergency", RED) + f'''
<div id="e-h" class="h abs" style="left:150px;top:150px;font-size:110px">Act <span style="color:{RED}">fast.</span></div>
<div id="e-a" class="col" style="left:150px;top:360px;width:500px;gap:22px">{eye}<div><span id="e-n" class="num">0</span><span class="h" style="font-size:56px"> min+</span></div><div class="cap">Eyewash: rinse for at least 15 minutes</div></div>
<div id="e-b" class="col" style="left:710px;top:360px;width:500px;gap:22px">{shower}<div class="cap">Safety shower for large spills on skin or clothing</div></div>
<div id="e-c" class="col" style="left:1270px;top:360px;width:500px;gap:22px">{cut}<div class="cap">Gas &amp; power cut-offs — then call for first aid</div></div>'''
        js = f'''tl.fromTo("#e-pulse",{{opacity:0.3}},{{opacity:1,duration:0.8,yoyo:true,repeat:{int(dur/0.8)},ease:"sine.inOut"}},0);
R("#e-h",{t(0)},{{y:0}});tl.fromTo("#e-h",{{scale:1.25}},{{scale:1,duration:0.5,ease:"power3.out",transformOrigin:"0% 50%"}},{t(0)});
R("#e-a",{t(1)});const cnt={{v:0}};tl.fromTo(cnt,{{v:0}},{{v:15,duration:1.8,ease:"power2.out",onUpdate:()=>{{document.querySelector("#e-n").textContent=Math.round(cnt.v);}}}},{t(1)+0.4});
R("#e-b",{t(2)});tl.fromTo("#e-b .drop",{{y:-10,opacity:0}},{{y:20,opacity:1,duration:0.5,stagger:0.1,repeat:5,ease:"none"}},{t(2)+0.3});
R("#e-c",{t(3)});'''
        return "red", RED, css, html, js

    if sid == "close":
        w1 = "Safety isn't a barrier to great science.".split(); w2 = "It's part of it.".split()
        FAINT = "rgba(245,245,247,0.28)"
        words = " ".join(f'<span id="cw{i}" style="color:{FAINT}">{w}</span>' for i, w in enumerate(w1)) + "<br>" + " ".join(
            f'<span id="cw{len(w1)+i}" style="color:{FAINT}">{w}</span>' for i, w in enumerate(w2))
        sw = []
        span0 = T[1] - T[0] - 0.3
        sw += [f'tl.to("#cw{i}",{{color:"#F5F7FA",duration:0.25,ease:"none"}},{t(0) + span0 * i / len(w1):.2f});' for i in range(len(w1))]
        sw += [f'tl.to("#cw{len(w1)+i}",{{color:"{YEL}",duration:0.2,ease:"none"}},{t(1) + 0.22 * i:.2f});' for i in range(len(w2))]
        sweep = "".join(sw)
        css = f"""#root .grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.05) 2px,transparent 2px);background-size:80px 80px;}}
#root .stripe{{position:absolute;left:-200px;bottom:0;width:2400px;height:34px;background:repeating-linear-gradient(45deg,{YEL} 0 34px,#111 34px 68px);}}"""
        html = f'''<div class="grid"></div>
<div id="cl-a" class="abs" style="left:150px;right:150px;top:330px;text-align:center"><div class="h" style="font-size:100px;line-height:1.2">{words}</div></div>
<div id="cl-l" class="abs" style="opacity:0;left:0;right:0;top:300px;display:flex;flex-direction:column;align-items:center;gap:50px">
 <div style="display:flex;gap:60px">{flask(CHEM,130)}{atom(PHYS,130)}{cell(BIO,130)}</div>
 <div class="h" style="font-size:120px">Safe labs, <span style="color:{YEL}">every lesson.</span></div>
 <div class="sub" style="font-size:36px">Chemistry · Physics · Biology</div></div>
<div id="cl-s" class="stripe"></div>'''
        js = f'''R("#cl-a",{t(0)-0.3},{{y:24,d:0.7}});{sweep}
OUT("#cl-a",{t(2)+0.5});R("#cl-l",{t(2)+0.85},{{y:40,d:0.8}});
tl.fromTo("#cl-s",{{x:0}},{{x:-96*3,duration:{dur},ease:"none"}},0);'''
        return "dark", YEL, css, html, js

    if sid == "fumehood":
        halo, ink = "rgba(47,191,113,.16)", BIO
        rows = ["Check the airflow indicator", "Sash at or below the marked height", "Work 15 cm inside, keep it clear", "Never put your head inside"]
        svg = f'''<svg class="abs" style="left:120px;top:230px" width="780" height="760" viewBox="0 0 780 760">
<g id="fh-duct"><rect x="430" y="0" width="110" height="80" fill="#3a2c22" stroke="#C9B6A6" stroke-width="5"/></g>
<rect x="240" y="80" width="500" height="560" rx="10" fill="#1f1712" stroke="#C9B6A6" stroke-width="7"/>
<rect x="700" y="120" width="16" height="460" fill="#3a2c22"/>
<path id="fh-air" d="M120 520 H 420 Q 640 520 640 330 V 20" fill="none" stroke="{PHYS}" stroke-width="7" stroke-dasharray="26 22" opacity="0.8"/>
<rect x="240" y="600" width="500" height="34" fill="#5c4a3d"/><rect x="240" y="634" width="500" height="110" fill="#2A1F18" stroke="#C9B6A6" stroke-width="5"/>
<path d="M150 380 H 290" stroke="{YEL}" stroke-width="5" stroke-dasharray="14 10"/><text x="20" y="390" font-family="Space Mono" font-weight="700" font-size="28" fill="{YEL}">MAX</text>
<rect id="fh-sash" x="226" y="80" width="26" height="190" fill="{PHYS}" fill-opacity="0.45" stroke="#fff" stroke-width="5"/>
<g id="fh-mon"><rect x="280" y="100" width="190" height="70" rx="10" fill="#111" stroke="#C9B6A6" stroke-width="4"/><circle id="fh-led" cx="314" cy="135" r="16" fill="{BIO}"/><text x="340" y="146" font-family="Space Mono" font-weight="700" font-size="30" fill="#fff">FLOW</text></g>
<g id="fh-zone"><path d="M300 400 V 600" stroke="{YEL}" stroke-width="5" stroke-dasharray="12 10"/><path d="M246 560 H 300 M246 560 l12 -9 M246 560 l12 9 M300 560 l-12 -9 M300 560 l-12 9" stroke="{YEL}" stroke-width="4" fill="none"/>
<text x="232" y="540" font-family="Space Mono" font-weight="700" font-size="30" fill="{YEL}">15 cm</text></g>
<path d="M380 600 v-70 q0 -8 8 -8 h44 q8 0 8 8 v70" fill="{CHEM}" fill-opacity="0.75" stroke="#fff" stroke-width="5"/>
<g id="fh-head" style="opacity:0"><circle cx="200" cy="320" r="46" fill="#D9A47E"/><rect x="150" y="360" width="80" height="140" rx="30" fill="#33496B"/>
<circle cx="215" cy="330" r="120" fill="none" stroke="{RED}" stroke-width="12"/><path d="M130 245 L300 415" stroke="{RED}" stroke-width="12"/></g>
</svg>'''
        rws = "".join(f'<div id="fh-r{i}" class="card" style="left:960px;top:{250+i*170}px;width:810px;height:140px;padding:0 34px;gap:30px;opacity:0">'
                      f'{RB.check(f"fh-k{i}", RED if i == 3 else ink, "rgba(229,56,59,.16)" if i == 3 else halo, 76)}<div class="cap" style="font-size:38px">{r}</div></div>' for i, r in enumerate(rows))
        html = RB.lt("fh-lt", "Fume cupboard", "Chemistry · ventilation", CHEM) + svg + rws
        js = f'''LT("#fh-lt",0.15);
tl.fromTo("#fh-air",{{strokeDashoffset:0}},{{strokeDashoffset:-48*8,duration:{dur:.2f},ease:"none"}},0);
R("#fh-r0",{t(1)},{{x:50,y:0}});CK("#fh-k0",{t(1)+0.3});tl.fromTo("#fh-led",{{opacity:0.25}},{{opacity:1,duration:0.3,yoyo:true,repeat:4}},{t(1)});
R("#fh-r1",{t(2)},{{x:50,y:0}});CK("#fh-k1",{t(2)+0.3});tl.fromTo("#fh-sash",{{scaleY:1}},{{scaleY:1.684,duration:1.1,ease:"power2.inOut",transformOrigin:"50% 0%"}},{t(2)+0.2});
R("#fh-r2",{t(3)},{{x:50,y:0}});CK("#fh-k2",{t(3)+0.3});tl.fromTo("#fh-zone",{{opacity:0}},{{opacity:1,duration:0.5}},{t(3)});
R("#fh-r3",{t(4)},{{x:50,y:0}});CK("#fh-k3",{t(4)+0.3});P("#fh-head",{t(4)},{{s:0.8}});'''
        return "chem", CHEM, "", html, js

    if sid == "spillkit":
        ch_html, ch_js = chapter(sid, "Spills &amp; waste", flask(YEL, 180), YEL, ink="#F5F7FA")
        ic = {
            "absorb": '<rect x="10" y="14" width="44" height="36" rx="6"/><path d="M10 28 h44 M10 40 h44"/>',
            "neut": '<path d="M22 8 h20 M26 8 v16 L12 54 h40 L38 24 V8"/><path d="M20 42 h24"/>',
            "ppe": '<rect x="6" y="22" width="52" height="22" rx="10"/><path d="M32 22 v22"/>',
            "scoop": '<path d="M10 40 L34 16 L50 32 L26 56 Z"/><path d="M42 24 L58 8"/>',
            "bag": '<path d="M14 18 h36 l4 40 H10 z"/><path d="M24 18 q8 -14 16 0"/>',
            "sign": '<path d="M32 6 L58 54 H6 Z"/><path d="M32 22 v16 M32 46 v2"/>',
        }
        cards = [("absorb", "Absorbent", "Pads, pillows<br>&amp; granules"), ("neut", "Neutralisers", "Acid &amp; alkali<br>spill powders"),
                 ("ppe", "PPE", "Gloves &amp; goggles"), ("scoop", "Scoop &amp; brush", "Plastic, for<br>collecting"),
                 ("bag", "Waste bags", "Heavy-duty,<br>with labels"), ("sign", "Warning sign", "Keep people<br>away")]
        cw, chh = 320, 270
        grid = "".join(RB.gca_card(f"sk-c{i}", 760 + (i % 3) * (cw + 25), 250 + (i // 3) * (chh + 25), cw, chh, l, b, ic[k], YEL) for i, (k, l, b) in enumerate(cards))
        kit = f'''<div id="sk-kit" class="col" style="left:150px;top:260px;width:520px;opacity:0"><svg width="380" height="380" viewBox="0 0 380 380">
<path d="M60 120 h260 l-24 230 h-212 z" fill="{YEL}"/><rect x="40" y="90" width="300" height="44" rx="10" fill="#E0A800"/><path d="M150 90 q40 -60 80 0" fill="none" stroke="#E0A800" stroke-width="14"/>
<rect x="100" y="190" width="180" height="70" rx="8" fill="#0F1B2D"/><text x="190" y="236" text-anchor="middle" font-family="Archivo Black" font-size="34" fill="{YEL}">SPILL KIT</text></svg>
<div class="cap">Know where it is, and check it is stocked</div></div>'''
        html = ch_html + chip("Spills &amp; waste", YEL) + kit + grid
        cues = [t(2), t(3), t(4), t(4) + 0.4, t(4) + 0.8, t(4) + 1.4]
        js = ch_js + f'OUT("#{sid}-big",{t(1)-0.4});R("#sk-kit",{t(1)});' + "".join(f'GCA("#sk-c{i}",{c:.2f});' for i, c in enumerate(cues))
        return "dark", YEL, "", html, js

    if sid == "spillsteps":
        steps = [("Alert", "Warn everyone and move students away from the spill."),
                 ("Assess", "Large, unknown or highly toxic? Evacuate and get help."),
                 ("PPE on", "Gloves, goggles and apron before you approach."),
                 ("Contain", "Ring it with absorbent from the outside in. Neutralise acids and alkalis."),
                 ("Collect", "Scoop into a heavy-duty bag, then seal and label it."),
                 ("Report", "Record the spill and restock the kit.")]
        css = f"""#root .rail{{position:absolute;left:260px;top:260px;width:1400px;display:flex;justify-content:space-between;}}
#root .rail-line{{position:absolute;left:310px;top:302px;width:1300px;height:6px;background:#2B4266;}}
#root .rail-fill{{position:absolute;left:310px;top:302px;width:1300px;height:6px;background:{YEL};}}
#root .st{{display:flex;flex-direction:column;align-items:center;gap:14px;width:100px;}}
#root .st .n{{width:96px;height:96px;border-radius:999px;border:5px solid #2B4266;background:{NAVY};color:{MUTED};font-family:'Montserrat';font-weight:800;font-size:40px;display:grid;place-items:center;}}
#root .st .n.on{{background:{YEL};border-color:{YEL};color:{NAVY};}}
#root .st .lb{{font-family:'Space Mono',monospace;font-weight:700;font-size:30px;letter-spacing:.06em;text-transform:uppercase;color:{MUTED};white-space:nowrap;}}
#root .scard{{position:absolute;left:360px;top:500px;width:1200px;height:380px;border-radius:28px;background:#F5F7FA;color:#18181b;padding:56px 64px;display:flex;flex-direction:column;gap:22px;box-shadow:0 26px 80px rgba(0,0,0,.35);opacity:0;}}
#root .scard small{{font-family:'Space Mono';font-weight:700;font-size:28px;letter-spacing:.12em;color:#71717a;}}
#root .scard strong{{font-family:'Montserrat';font-weight:800;font-size:80px;line-height:1;}}
#root .scard p{{font-size:40px;line-height:1.3;color:#3f3f46;}}"""
        rail = '<div class="rail-line"></div><div id="ss-fill" class="rail-fill"></div><div class="rail">' + "".join(
            f'<div id="ss-s{i}" class="st"><div id="ss-n{i}" class="n">{i+1}</div><div class="lb">{n}</div></div>' for i, (n, _) in enumerate(steps)) + '</div>'
        cards = "".join(f'<div id="ss-c{i}" class="scard"><small>STEP {i+1} OF 6</small><strong>{n}</strong><p>{d}</p></div>' for i, (n, d) in enumerate(steps))
        html = RB.lt("ss-lt", "Spill response", "Same six steps, every time", YEL) + rail + cards
        js = f'LT("#ss-lt",0.15);tl.fromTo(".st",{{scale:0.7,opacity:0}},{{scale:1,opacity:1,duration:0.28,stagger:0.08,ease:"back.out(1.8)"}},{t(0)+0.3});'
        js += f''
        for i in range(6):
            ti = t(i + 1)
            js += f'tl.fromTo("#ss-c{i}",{{y:28,opacity:0}},{{y:0,opacity:1,duration:0.42,ease:"power3.out"}},{ti});'
            if i < 5:
                js += f'tl.to("#ss-c{i}",{{opacity:0,y:-16,duration:0.25,ease:"power2.in"}},{t(i + 2) - 0.25});'
            js += f'tl.set("#ss-n{i}",{{className:"n on"}},{ti});tl.fromTo("#ss-n{i}",{{scale:1}},{{scale:1.16,duration:0.16,yoyo:true,repeat:1,ease:"power1.inOut"}},{ti});'
            js += f'tl.fromTo("#ss-fill",{{scaleX:{max(i-1,0)/5:.3f}}},{{scaleX:{i/5:.3f},duration:0.4,ease:"power2.out",transformOrigin:"0% 50%",immediateRender:{"true" if i==0 else "false"}}},{ti});'
        return "dark", YEL, css, html, js

    if sid == "waste":
        bins = [
            ("Chemical waste", f'''<rect x="50" y="60" width="140" height="170" rx="16" fill="{CHEM}"/><rect x="80" y="30" width="44" height="34" rx="6" fill="#C2571F"/><path d="M150 60 v-14 h30 v40" fill="none" stroke="#C2571F" stroke-width="10"/>
<rect x="70" y="120" width="100" height="70" rx="8" fill="#fff"/><path d="M84 140 h72 M84 160 h50" stroke="#111" stroke-width="7"/>''', "Labelled container,", "never mixed"),
            ("Broken glass", f'''<path d="M40 70 h160 v160 h-160 z" fill="#C8A374"/><path d="M40 70 l30 -30 h160 l-30 30 z" fill="#E0BF92"/><path d="M200 70 l30 -30 v160 l-30 30 z" fill="#A9845A"/>
<text x="120" y="170" text-anchor="middle" font-family="Archivo Black" font-size="34" fill="#4a3519">GLASS</text>''', "Glass box,", "not the general bin"),
            ("Sharps", f'''<path d="M60 80 h120 l-10 150 h-100 z" fill="{YEL}"/><rect x="50" y="56" width="140" height="30" rx="6" fill="#C9361C"/><rect x="100" y="62" width="40" height="10" rx="4" fill="#fff"/>
<path d="M70 120 h100" stroke="#C9361C" stroke-width="8"/>''', "Sharps bin", "for blades &amp; needles"),
            ("Biological", f'''<path d="M60 70 q60 -30 120 0 l10 160 h-140 z" fill="#E76F51"/><circle cx="120" cy="150" r="34" fill="none" stroke="#111" stroke-width="9"/><circle cx="120" cy="150" r="9" fill="#111"/>
<path d="M104 60 l16 -26 l16 26" fill="none" stroke="#C2571F" stroke-width="8"/>''', "Disinfect or autoclave", "before disposal"),
            ("The sink", f'''<path d="M40 130 h160 l-16 90 h-128 z" fill="none" stroke="#fff" stroke-width="8" stroke-linejoin="round"/><path d="M160 130 v-60 h-40 v20" fill="none" stroke="#fff" stroke-width="8"/>
<rect x="150" y="150" width="80" height="96" rx="6" fill="#fff"/><text x="190" y="190" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="30" fill="{CHEM}">SDS</text><path d="M168 214 l14 12 l26 -30" fill="none" stroke="{BIO}" stroke-width="8"/>''', "Only if the SDS", "says it's safe"),
        ]
        css = """#root .bin{position:absolute;top:370px;width:320px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:18px;opacity:0;}
#root .bin .bt{font-family:'Montserrat';font-weight:800;font-size:40px;}
#root .bin .bd{font-size:32px;line-height:1.3;color:#9FB0C6;}"""
        body = "".join(
            f'<div id="w-b{i}" class="bin" style="left:{110+i*345}px"><svg width="240" height="250" viewBox="0 0 240 250">{svg}</svg><div class="bt">{n}</div>'
            f'<div class="bd">{a}<br><span style="position:relative;display:inline-block;color:#F5F7FA">{b}{RB.marker(f"w-mk{i}", 260, YEL) if i == 0 else ""}</span></div></div>'
            for i, (n, svg, a, b) in enumerate(bins))
        html = RB.lt("w-lt", "Waste disposal", "Right waste, right place", BIO) + f'''
<div id="w-h" class="h abs" style="left:150px;top:250px;font-size:64px;opacity:0">The right place, <span style="color:{YEL}">every time.</span></div>''' + body
        js = f'LT("#w-lt",0.15);R("#w-h",{t(0)});' + "".join(f'P("#w-b{i}",{t(i+1)},{{s:0.7}});' for i in range(5)) + f'D("#w-mk0",{t(1)+1.3},0.6);'
        return "dark", BIO, css, html, js

    raise ValueError(sid)


def main():
    os.makedirs(os.path.join(HERE, "compositions"), exist_ok=True)
    hosts, audio, cur = [], [], 0.0
    sfx = []
    for sid, _, _ in SCENES:
        tm = TIM[sid]
        tail = 3.0 if sid == "close" else TAIL
        dur = round(LEAD + tm["dur"] + tail, 2)
        theme, acc, css, html, js = build(sid, tm["starts"], dur)
        open(os.path.join(HERE, "compositions", f"{sid}.html"), "w").write(scene_file(sid, theme, acc, css, html, js, dur))
        hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{cur:.2f}" data-duration="{dur:.2f}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
        audio.append(f'<audio id="vo-{sid}" class="clip" src="assets/vo/{sid}.wav" data-start="{cur+LEAD:.2f}" data-duration="{soundfile.info(os.path.join(HERE,'assets/vo',sid+'.wav')).duration:.2f}" data-track-index="2" data-volume="1"></audio>')
        st = tm["starts"]
        if sid == "fumehood":
            sfx += [("click-soft", cur + LEAD + st[i] + 0.3, 0.5) for i in (1, 2, 3, 4)]
        if sid == "spillsteps":
            sfx += [("click-soft", cur + LEAD + st[i], 0.5) for i in range(1, 7)]
        if sid == "waste":
            sfx += [("pop", cur + LEAD + st[i], 0.35) for i in range(1, 6)]
        if sid in ("chem1", "phys1", "bio1", "spillkit"):
            sfx.append(("whoosh", cur + 0.05, 0.35))
        if sid == "emergency":
            sfx.append(("impact-bass-1", cur + LEAD + st[0], 0.3))
        if sid in ("before", "after"):
            offs = [0, 1, 2, 3] if sid == "before" else [1, 2, 3, 4]
            sfx += [("click-soft", cur + LEAD + st[o] + 0.4, 0.5) for o in offs]
        if sid == "brief":
            sfx += [("pop", cur + LEAD + st[i], 0.35) for i in (1, 2, 3)]
        cur = round(cur + dur, 2)
    total = cur
    sfx_tags = []
    for i, (name, at, vol) in enumerate(sfx):
        sfx_tags.append(f'<audio id="sfx-{i}" class="clip" src="assets/sfx/{name}.mp3" data-start="{at:.2f}" data-duration="{float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',os.path.join(HERE,'assets/sfx',name+'.mp3')])):.2f}" data-track-index="{4 + (i % 2)}" data-volume="{vol}"></audio>')
    index = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<script src="assets/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1920px; height:1080px; overflow:hidden; background:{NAVY}; }}
#root {{ width:100%; height:100%; position:relative; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.2f}" data-width="1920" data-height="1080">
{chr(10).join(hosts)}
{chr(10).join(audio)}
<audio id="music-bed" class="clip" src="assets/music.wav" data-start="0" data-duration="{total:.2f}" data-track-index="3" data-volume="0.22" data-fade-in="1.5" data-fade-out="3"></audio>
{chr(10).join(sfx_tags)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(index)
    json.dump({"total": total}, open(os.path.join(HERE, "total.json"), "w"))
    print("total", total)

main()
