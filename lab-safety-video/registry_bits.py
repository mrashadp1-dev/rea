"""Registry items adapted as ordinary source for this film.

- success-check            (components/success-check.html)       -> check(), CK()
- lt-stack-bars            (lt-stack-bars block)                 -> lt(), LT()
- directional-wipe         (components/directional-wipe.html)    -> dwipe()
- marker-highlight         (components/marker-highlight.html)    -> marker(), drawn with D()
- grid-card-assemble       (components/grid-card-assemble.html)  -> gca_card(), GCA()
- onboarding-stepper-flow  (components/onboarding-stepper-flow)  -> spill-response stepper
- mk-callout-highlight     (mk-callout-highlight block)          -> word-sweep in the closing scene
"""

CSS = """
/* success-check */
#root .hf-transition-success-check { display:grid; place-items:center; flex:none; width:var(--hf-check-size,82px); height:var(--hf-check-size,82px); border-radius:999px; background:var(--hf-check-halo,#dcfce7); color:var(--hf-check-ink,#16a34a); }
#root .hf-transition-success-check svg { width:var(--hf-check-mark-size,64px); height:var(--hf-check-mark-size,64px); fill:none; stroke:currentColor; stroke-width:5; stroke-linecap:round; stroke-linejoin:round; filter:blur(var(--hf-check-blur,0px)); transform:rotate(var(--hf-check-rotate,0deg)) scale(var(--hf-check-scale,1)); }
#root .hf-transition-success-check circle { opacity:0.28; }
#root .hf-transition-success-check path { stroke-dasharray:36; stroke-dashoffset:var(--hf-check-dash,0); }
/* lt-stack-bars */
#root .lt { position:absolute; left:150px; top:84px; display:flex; flex-direction:column; align-items:flex-start; gap:8px; z-index:30; }
#root .lt-namebar { background:#141518; padding:14px 30px; }
#root .lt-name { font-family:'Archivo Black',sans-serif; font-size:46px; color:#fff; line-height:1; letter-spacing:-0.01em; text-transform:uppercase; white-space:nowrap; }
#root .lt-rolebar { padding:9px 22px; margin-left:14px; }
#root .lt-role { font-family:'Space Mono',monospace; font-size:28px; font-weight:700; color:#141518; line-height:1; letter-spacing:0.06em; text-transform:uppercase; white-space:nowrap; }
/* directional-wipe, full frame */
#root .dw { position:absolute; inset:0; z-index:60; pointer-events:none; }
#root .dw .from { position:absolute; inset:0; clip-path:inset(0 0 0 var(--dw-l,0%)); }
#root .dw .fx { position:absolute; inset:0; background:linear-gradient(90deg,transparent,rgba(255,255,255,.75),transparent); mix-blend-mode:screen; transform:translateX(var(--dw-fx,-110%)); }
#root .dw .rgb { position:absolute; inset:0; opacity:var(--dw-ro,0); background:linear-gradient(90deg,rgba(239,68,68,.35),transparent,rgba(34,211,238,.35)); transform:translateX(var(--dw-rx,0px)); }
/* grid-card-assemble token card */
#root .gca-card { position:absolute; display:flex; flex-direction:column; gap:18px; padding:30px; border:1px solid #38404e; border-radius:22px; background:linear-gradient(180deg,rgba(255,255,255,.06),rgba(255,255,255,0) 40%),#141a23; }
#root .gca-label { font-family:'Space Mono',monospace; font-weight:700; font-size:28px; letter-spacing:0.12em; text-transform:uppercase; color:#F5F7FA; }
#root .gca-body { font-size:28px; line-height:1.3; color:#9FB0C6; }
#root .gca-icon path, #root .gca-icon rect, #root .gca-icon circle { fill:none; stroke-width:3.5; stroke-linecap:round; stroke-linejoin:round; }
"""

JS = """
const CK=(s,t)=>{tl.fromTo(s+' svg',{opacity:0,'--hf-check-scale':0.72,'--hf-check-rotate':'-18deg','--hf-check-blur':'7px'},{opacity:1,'--hf-check-scale':1,'--hf-check-rotate':'0deg','--hf-check-blur':'0px',duration:0.34,ease:'back.out(1.8)'},t);
 tl.fromTo(s+' path',{'--hf-check-dash':36},{'--hf-check-dash':0,duration:0.42,ease:'power2.out'},t+0.12);};
const LT=(s,t,out)=>{tl.fromTo(s+' .lt-namebar',{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0 0% 0 0)',duration:0.5,ease:'power4.out'},t);
 tl.fromTo(s+' .lt-rolebar',{clipPath:'inset(0 0 0 100%)'},{clipPath:'inset(0 0 0 0%)',duration:0.5,ease:'power4.out'},t+0.24);
 if(out){tl.to(s+' .lt-rolebar',{clipPath:'inset(0 0 0 100%)',duration:0.32,ease:'power3.in'},out);tl.to(s+' .lt-namebar',{clipPath:'inset(0 100% 0 0)',duration:0.36,ease:'power3.in'},out+0.07);}};
const DW=(s,t)=>{tl.fromTo(s+' .from',{'--dw-l':'0%'},{'--dw-l':'100%',duration:0.9,ease:'power3.inOut'},t);
 tl.fromTo(s+' .fx',{'--dw-fx':'-110%'},{'--dw-fx':'110%',duration:0.58,ease:'power2.inOut'},t+0.18);
 tl.fromTo(s+' .rgb',{'--dw-ro':0,'--dw-rx':'-16px'},{'--dw-ro':1,'--dw-rx':'16px',repeat:3,yoyo:true,duration:0.07,ease:'steps(1)'},t+0.32);};
const GCA=(s,t)=>{tl.fromTo(s,{opacity:0,y:26},{opacity:1,y:0,duration:0.65,ease:'power3.out'},t);
 document.querySelectorAll(s+' .gca-icon path,'+s+' .gca-icon rect,'+s+' .gca-icon circle').forEach(p=>{const L=Math.ceil(p.getTotalLength());p.style.strokeDasharray=L;tl.fromTo(p,{strokeDashoffset:L},{strokeDashoffset:0,duration:0.6,ease:'power2.inOut'},t+0.1);});};
"""


def check(i, ink, halo, size=82):
    mark = int(size * 0.78)
    return (f'<div id="{i}" class="hf-transition-success-check" style="--hf-check-size:{size}px;--hf-check-mark-size:{mark}px;'
            f'--hf-check-ink:{ink};--hf-check-halo:{halo}"><svg viewBox="0 0 64 64" style="opacity:0"><circle cx="32" cy="32" r="27"/>'
            f'<path d="M20 33.5l8 8L45 23"/></svg></div>')


def lt(i, name, role, accent):
    return (f'<div id="{i}" class="lt"><div class="lt-namebar" style="clip-path:inset(0 100% 0 0)"><div class="lt-name">{name}</div></div>'
            f'<div class="lt-rolebar" style="background:{accent};clip-path:inset(0 0 0 100%)"><div class="lt-role">{role}</div></div></div>')


def dwipe(i, color):
    return f'<div id="{i}" class="dw"><div class="from" style="background:{color}"></div><div class="fx"></div><div class="rgb"></div></div>'


def marker(i, w, color):
    """marker-highlight 'underline' style: an anisotropically stretched hand-swiped stroke."""
    return (f'<svg class="abs" style="left:0;bottom:-18px" width="{w}" height="26" viewBox="0 0 200 26" preserveAspectRatio="none">'
            f'<path id="{i}" d="M4 16 C 50 8, 120 24, 196 10" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" '
            f'stroke-dasharray="210" stroke-dashoffset="210"/></svg>')


def gca_card(i, x, y, w, h, label, body, icon, stroke):
    return (f'<div id="{i}" class="gca-card" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;opacity:0">'
            f'<svg class="gca-icon" width="64" height="64" viewBox="0 0 64 64" style="stroke:{stroke}">{icon}</svg>'
            f'<div class="gca-label">{label}</div><div class="gca-body">{body}</div></div>')
