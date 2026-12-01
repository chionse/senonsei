# 一度きりの確かめ(五度目)。答えが空になった絵の、目の生の答えを見る。確かめ終わったら消す
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import senonsei_ai as s
s.save_state = lambda state: None
s.keep_a_thought = lambda said, when: None
eyes = "@cf/moondream/moondream3.1-9B-A2B"
for path in ("images/sugata.png", "images/yume-kumo.png", "images/kao.png"):
    data = open(path, "rb").read()
    print(path, len(data))
    try:
        answer = s.cloudflare(f"run/{eyes}", body=s.asking_the_eyes(eyes, data))
        said = s.what_the_eyes_said(answer)
        print("  答え:", said)
        if said:
            print("  circles:", s.going_in_circles(said), "| only:", s.only_what_it_saw(s.said_once(said)))
        else:
            print("  生:", json.dumps(answer, ensure_ascii=False)[:600])
    except Exception as error:
        print("  失敗:", error, getattr(error, "read", lambda: b"")()[:400])
