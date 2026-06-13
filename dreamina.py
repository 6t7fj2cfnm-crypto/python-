#!/usr/bin/env python3
"""dreamina — 即梦AI全能生成 CLI (v2.0)
Usage:
  dreamina.py "a cat playing piano"                    (text2image)
  dreamina.py "sunset beach" -v                        (text2video)
  dreamina.py "cyberpunk tokyo" --ratio 16:9
  dreamina.py -i photo.jpg "add oil painting style"    (image2image)
  dreamina.py -i portrait.jpg -a speech.mp3 "smile"    (digital human)
"""
import json, time, base64, sys, os, uuid
from pathlib import Path
import requests as req
from volcenginesdkcore.signv4 import SignerV4

# ---- Load Credentials ----
AK, SK = "", ""
CFG = Path.home() / ".dreamina" / "config.json"
if CFG.exists():
    try:
        c = json.loads(CFG.read_text())
        AK, SK = c.get("ak",""), c.get("sk","")
    except: pass
if not AK or not SK:
    AK, SK = os.environ.get("VOLC_AK",""), os.environ.get("VOLC_SK","")
if not AK or not SK:
    print("Config: save AK/SK to ~/.dreamina/config.json"); sys.exit(1)

RK = {"img":"jimeng_t2i_v40","i2i":"jimeng_i2i_v40","vid":"jimeng_video_generation","i2v":"jimeng_video_generation","hu":"jimeng_omnihuman"}
RT = ["1:1","4:3","3:4","16:9","9:16","21:9","9:21"]
def _api(action, body):
    b = json.dumps(body)
    h = {'Content-Type':'application/json','Host':'open.volcengineapi.com'}
    q = {'Action':action,'Version':'2022-08-31'}
    SignerV4.sign('/','POST',h,b,None,q,AK,SK,'cn-north-1','cv')
    return req.post('https://open.volcengineapi.com/',params=q,headers=h,data=b.encode(),timeout=60).json()

# ---- CLI Parsing ----
mode, prompt, img_path, aud_path = "img", "", "", ""
ratio, duration, motion, output_dir, poll_iv = "16:9", "5", "natural", "./output", 5
i = 1
while i < len(sys.argv):
    a = sys.argv[i]
    if a.startswith("-"):
        nv = sys.argv[i+1] if i+1 < len(sys.argv) else ""
        if a in ("-v","--video","vid"): mode = "vid"
        elif a in ("-i","--image"): img_path = nv; mode = "i2i"; i += 1
        elif a in ("-a","--audio"): aud_path = nv; mode = "hu"; i += 1
        elif a in ("-r","--ratio"): ratio = nv if nv in RT else "16:9"; i += 1
        elif a in ("-d","--duration"): duration = nv; i += 1
        elif a in ("-m","--motion"): motion = nv; i += 1
        elif a in ("-o","--output"): output_dir = nv; i += 1
        elif a == "--poll": poll_iv = int(nv); i += 1
        elif a in ("-h","--help"): print(__doc__); sys.exit(0)
    else:
        prompt = a
    i += 1
if not prompt: prompt = "a yellow excavator on construction site"

# ---- Build Request ----
def _rf(p):
    if not p or p.startswith("http"): return p
    p2 = Path(p)
    if not p2.exists(): print(f"Not found: {p}"); sys.exit(1)
    b = base64.b64encode(p2.read_bytes()).decode()
    mt = {"jpg":"image/jpeg","jpeg":"image/jpeg","png":"image/png","webp":"image/webp","mp3":"audio/mpeg","wav":"audio/wav"}.get(p2.suffix.lower().lstrip("."),"image/png")
    return f"data:{mt};base64,{b}"

bd = {"req_key":RK[mode],"prompt":prompt}
if mode in ("i2i","i2v"): bd["image_urls"] = [_rf(img_path)]
if mode == "hu": bd["image_urls"] = [_rf(img_path)]; bd["audio_url"] = _rf(aud_path)
if mode in ("vid","i2v"): bd["prompt"] = f"[motion:{motion}][duration:{duration}s] {prompt}"

# ---- Submit ----
print(f"[SUBMIT] {RK[mode]}: {prompt[:60]}...")
rj = _api("CVSync2AsyncSubmitTask", bd)
tid = (rj.get("data") or {}).get("task_id","")
if not tid: print(f"FAIL: {rj.get('message','')}"); sys.exit(1)
print(f"[OK] task_id={tid}\n[WAIT] every {poll_iv}s...")

# ---- Poll ----
for at in range(1, 61):
    if at > 1: time.sleep(poll_iv)
    rj2 = _api("CVSync2AsyncGetResult", {"task_id":tid,"req_key":RK[mode]})
    d = rj2.get("data")
    if d:
        st = d.get("status","running").lower()
        if at % 3 == 0: print(f"  {at*poll_iv}s status={st}")
        if st in ("done","success","completed"):
            print("[DONE]")
            o = Path(output_dir); o.mkdir(parents=True,exist_ok=True)
            for i2,bs in enumerate(d.get("binary_data_base64",[])):
                img = base64.b64decode(bs); fn = f"{uuid.uuid4().hex[:12]}_{i2}.png"
                (o/fn).write_bytes(img)
                print(f"Saved: {o/fn} ({len(img)//1024} KB)")
            sys.exit(0)
        if st in ("failed","error","fail"):
            print(f"[FAIL] {d.get('error_msg','?')}"); sys.exit(1)
        if st in ("canceled","cancelled"): print("[CANCELLED]"); sys.exit(1)
    else:
        print(f"  poll: code={rj2.get('code')} msg={rj2.get('message','')[:60]}")
        sys.exit(1)
