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
url = "https://chionse.github.io/senonsei/images/kumo.png"
for body in (
    {"task": "caption", "image": url},
    {"task": "query", "image": url, "question": "What do you see in this picture?"},
    {"task": "query", "image": uri, "question": "What do you see in this picture?", "stream": False},
    {"image": uri},
):
    st, text = ask("run/" + name, body=json.dumps(body).encode("utf-8"))
    print("\n", {k: (v if k != "image" else v[:40]) for k, v in body.items()}, st, text[:1500])
