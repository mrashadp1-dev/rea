"""Poll submitted Agnes jobs and download finished clips into assets/clips/<name>.mp4."""
import json, time, os, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets", "clips")
HDR = {"Authorization": "Bearer proxy-injected"}
def get(url):
    r = urllib.request.Request(url, headers=HDR)
    try:
        with urllib.request.urlopen(r, timeout=90) as f: return json.loads(f.read())
    except urllib.error.HTTPError as e: return {"status": f"http{e.code}"}
    except Exception as e: return {"status": f"err {e}"}
deadline = time.time() + 3 * 3600
while time.time() < deadline:
    state = json.load(open(os.path.join(HERE, "jobs.json"))) if os.path.exists(os.path.join(HERE, "jobs.json")) else {}
    pending = 0
    for name, j in state.items():
        dst = os.path.join(OUT, name + ".mp4")
        if os.path.exists(dst) or j.get("failed"): continue
        js = get(f"https://apihub.agnes-ai.com/v1/videos/{j['id']}")
        st = js.get("status")
        url = (js.get("metadata") or {}).get("url") or js.get("url") or js.get("video_url")
        if st == "completed" and url:
            urllib.request.urlretrieve(url, dst); print("downloaded", name, flush=True)
        elif st in ("failed", "cancelled"):
            j["failed"] = True; print("FAILED", name, js.get("error"), flush=True)
            json.dump(state, open(os.path.join(HERE, "jobs.json"), "w"), indent=1)
        else:
            pending += 1; print(name, st, js.get("progress"), flush=True)
    done = all(os.path.exists(os.path.join(OUT, n + ".mp4")) or state[n].get("failed") for n in state)
    if state and done and os.path.exists(os.path.join(HERE, "submit.done")): print("ALL DONE", flush=True); break
    time.sleep(60)
