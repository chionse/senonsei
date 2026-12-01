# 一度きりの確かめ(四度目)。直した目のしくみで、本当に絵が見えるか。確かめ終わったら消す
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import senonsei_ai as s
s.save_state = lambda state: None
s.keep_a_thought = lambda said, when: None
state = {"eyes_model": "@cf/moondream/moondream3.1-9B-A2B"}
for path in ("images/kumo.png", "images/sugata.png", "images/yume-kumo.png"):
    data = open(path, "rb").read()
    seen = s.look_at_a_picture(data, state)
    print(path, "->", seen)
    if seen:
        print("   拾う名前:", s.names_in_what_it_saw(seen))
print("saw_on", state.get("saw_on"))
