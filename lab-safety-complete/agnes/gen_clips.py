"""Generate missing school-lab shots with the Agnes video API (key injected by the network proxy)."""
import json, time, sys, os, urllib.request, urllib.error
API = "https://apihub.agnes-ai.com/v1/videos"
HDR = {"Authorization": "Bearer proxy-injected", "Content-Type": "application/json"}
STYLE = (" Realistic documentary footage, high school chemistry classroom laboratory, "
         "steady camera, natural daylight, sharp focus, no text, no logos.")
CLIPS = {
 "ag_spillkit": "A science teacher in a white lab coat, goggles and nitrile gloves opens a yellow chemical spill kit bucket on a lab bench and takes out absorbent pads and a scoop.",
 "ag_pads": "Close-up of gloved hands placing white square absorbent pads around the edge of a small clear liquid spill on a laboratory bench, then laying more pads over the middle, working from the outside inwards.",
 "ag_fume": "A teenage student in safety goggles and a lab coat works with a flask inside a fume cupboard; the glass sash is lowered to chest height and her head stays outside the cupboard.",
 "ag_eyewash": "A teenage student wearing a lab coat bends over a laboratory eyewash station and rinses her eyes with two gentle streams of water while a teacher holds her shoulder and helps keep her eyelids open.",
 "ag_shower": "In a school laboratory a person in a lab coat stands under an emergency safety shower and pulls the handle; water pours down over them while a teacher helps remove a contaminated lab coat.",
 "ag_students": "Several teenage high school students wearing safety goggles and white lab coats listen to their chemistry teacher at the front of a classroom lab before a practical, beakers and flasks on the benches.",
 "ag_acid": "Close-up of a gloved hand in goggles slowly pouring a small amount of clear acid from a small beaker into a larger beaker of water on a lab bench, carefully and slowly.",
 "ag_heating": "A teenage student wearing goggles heats a test tube over a blue Bunsen burner flame using a test tube holder, the mouth of the tube pointed away from herself and from other students.",
}
def req(method, url, body=None):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=HDR, method=method)
    try:
        with urllib.request.urlopen(r, timeout=90) as f: return f.status, json.loads(f.read() or b"{}")
    except urllib.error.HTTPError as e:
        try: return e.code, json.loads(e.read() or b"{}")
        except Exception: return e.code, {}
state_f = os.path.join(os.path.dirname(__file__), "jobs.json")
state = json.load(open(state_f)) if os.path.exists(state_f) else {}
want = sys.argv[1:] or list(CLIPS)
for name in want:
    if name in state: continue
    body = {"model": "agnes-video-2.5-flash", "prompt": CLIPS[name] + STYLE, "mode": "text",
            "seconds": "8", "size": "720P", "aspect_ratio": "16:9"}
    for attempt in range(1000):
        st, js = req("POST", API, body)
        vid = js.get("id") or (js.get("data") or {}).get("id")
        if vid:
            state[name] = {"id": vid}; json.dump(state, open(state_f, "w"), indent=1); print("submitted", name, vid, flush=True); break
        code = js.get("code"); print("retry", name, st, code, flush=True)
        if code not in ("video_queue_full", "rate_limit_exceeded") and st not in (429, 500, 502, 503, 504): print(js); break
        time.sleep(20)
print("done submitting", flush=True)
