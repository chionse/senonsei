# 一度きりの確かめ。本物のページをたくさん読ませて、言葉の切れ目を見つけさせ、手で決めた文で数える。
# 記憶には触らない(書き出しは塞いである)。確かめ終わったら消す
import concurrent.futures, json, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import senonsei_ai as s
s.save_state = lambda state: None
s.keep_a_thought = lambda said, when: None
s.look_with_a_browser = lambda url: None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import score

doors = [d for ds in s.GENRE_DOORS.values() for d in ds] + [u for u in s.SEEDS if "archive.org" not in u and "おまかせ" not in u]
random.seed(1)

def visit(door):
    texts = []
    try:
        title, text, links, pics = s.open_page(s.a_door(door))
        texts.append(text)
        here = s.place_of(door)
        inner = [l for l in dict.fromkeys(links) if s.place_of(l) == here and l.rstrip("/") != door.rstrip("/")]
        for link in random.sample(inner, min(3, len(inner))):
            try:
                t2, x2, l2, p2 = s.open_page(link)
                texts.append(x2)
            except Exception:
                pass
    except Exception as error:
        print("NG", door, type(error).__name__, flush=True)
    return texts

began = time.time()
texts = []
with concurrent.futures.ThreadPoolExecutor(8) as pool:
    for got in pool.map(visit, doors):
        texts.extend(t for t in got if s.JAPANESE.search(t or ""))
print(f"読めたページ {len(texts)} 枚、{sum(map(len, texts))} 字、{time.time() - began:.0f} 秒", flush=True)
os.makedirs("kireme_out", exist_ok=True)
json.dump(texts, open("kireme_out/texts.json", "w", encoding="utf-8"), ensure_ascii=False)

import base64, gzip
blob = base64.b64encode(gzip.compress(json.dumps(texts, ensure_ascii=False).encode("utf-8"), 9)).decode()
for at in range(0, len(blob), 60000):
    print("KIREME-TEXTS " + blob[at:at + 60000])
print("KIREME-TEXTS-END", len(blob))
