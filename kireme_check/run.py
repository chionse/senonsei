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

state = json.load(open("senonsei_state.json", encoding="utf-8"))
known = set(state.get("learned_words") or [])
score(s.WORD_CANDIDATE.findall, "前の切り方")
s.remember_where_words_break({})
began = time.time()
for text in texts:
    s.notice_where_words_break(text)
print(f"学ぶのにかかった時間 {time.time() - began:.1f} 秒 / 片仮名のあとを見た数 {s.tsunagi_seen()} / 使い始め {s.kireme_is_ready()}")
now = s.kireme_now()
print("つなぎ:", sorted(now["units"], key=lambda u: -now["units"][u]))
print("強いつなぎ:", sorted(now["strong"]))
words = s.KIREME["hiragana_words"]
print("ひらがなの言葉(多い順):", [w for w, n in sorted(words.items(), key=lambda kv: -kv[1])[:150]])
kanji = s.KIREME["kanji_ato"]
print("一字の漢字:", {k: v for k, v in sorted(kanji.items(), key=lambda kv: -kv[1][0])[:60]})
print("記録の大きさ:", {k: len(json.dumps(v, ensure_ascii=False)) for k, v in s.KIREME.items()})
began = time.time()
for text in texts[:50]:
    s.words_in(text, known=known)
print(f"切るのにかかった時間(50枚) {time.time() - began:.1f} 秒")
score(lambda t: s.words_in(t, known=known), "見つけた切れ目で切る", show=True)
print("骨組み:", s.words_in("まだ、この文章を読んでも意味が分からないかもね。いつか、分かる日が来るといいな。", with_tsunagi=True))
sample = random.sample(texts, min(6, len(texts)))
for text in sample:
    bit = text[:160].replace("\n", " ")
    print("\n原文:", bit)
    print("前  :", " ".join(s.WORD_CANDIDATE.findall(bit)))
    print("今  :", " ".join(s.words_in(bit, known=known)))
