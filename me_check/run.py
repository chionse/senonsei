# 一度きりの確かめ(二度目)。新しい目に、文字にした絵で頼んでみる。確かめ終わったら消す
import base64, json, os, sys, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import senonsei_ai as s
s.save_state = lambda state: None
s.keep_a_thought = lambda said, when: None

def ask(path, body=None):
    url = f"https://api.cloudflare.com/client/v4/accounts/{s.CF_ACCOUNT_ID}/ai/{path}"
    headers = {"Authorization": f"Bearer {s.CF_API_TOKEN}"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")

name = "@cf/moondream/moondream3.1-9B-A2B"
st, sc = ask("models/schema?model=" + name)
print("OUT:", json.dumps((json.loads(sc).get("result") or {}).get("output"), ensure_ascii=False)[:3000])
picture = open("images/kumo.png", "rb").read()
uri = "data:image/png;base64," + base64.b64encode(picture).decode()
for body in (
    {"task": "query", "image": uri, "question": s.EYES_ARE_ASKED, "reasoning": False, "max_tokens": 120},
    {"task": "caption", "image": uri, "caption_length": "short", "max_tokens": 120},
):
    st, text = ask("run/" + name, body=json.dumps(body).encode("utf-8"))
    print("\n", body["task"], st, text[:1200])
