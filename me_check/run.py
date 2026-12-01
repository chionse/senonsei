# 一度きりの確かめ。目(Cloudflare の絵を見るモデル)が 400 で断る理由を調べる。確かめ終わったら消す。
# 鍵の中身は出さない(GitHub が伏せるが、こちらからも書かない)
import json, os, sys, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import senonsei_ai as s
s.save_state = lambda state: None
s.keep_a_thought = lambda said, when: None

def ask(path, body=None, method=None):
    url = f"https://api.cloudflare.com/client/v4/accounts/{s.CF_ACCOUNT_ID}/ai/{path}"
    headers = {"Authorization": f"Bearer {s.CF_API_TOKEN}"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")

status, text = ask("models/search?per_page=200")
models = json.loads(text).get("result") or []
eyes = [m for m in models if ((m.get("task") or {}).get("name")) == "Image-to-Text"]
print("Image-to-Text の目:")
for m in eyes:
    props = {p.get("property_id"): p.get("value") for p in m.get("properties") or []}
    print(" ", m.get("name"), "|", {k: v for k, v in props.items() if k in ("planned_deprecation_date", "beta", "info", "function_calling")})
for m in eyes:
    st, sc = ask("models/schema?model=" + m["name"])
    print("\n==", m["name"], st)
    try:
        schema = json.loads(sc).get("result") or {}
        print(json.dumps(schema.get("input"), ensure_ascii=False)[:2500])
        print("OUT:", json.dumps(schema.get("output"), ensure_ascii=False)[:600])
    except Exception:
        print(sc[:800])

picture = open("images/kumo.png", "rb").read()
print("\n絵の大きさ", len(picture))
body = json.dumps({"image": list(picture), "prompt": s.EYES_ARE_ASKED, "max_tokens": 120}).encode("utf-8")
for name in ["@cf/moondream/moondream3.1-9B-A2B", "@cf/llava-hf/llava-1.5-7b-hf"]:
    st, text = ask("run/" + name, body=body)
    print("\n今の頼み方で", name, st, text[:700])
