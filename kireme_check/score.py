import re, sys, importlib

from gold import GOLD
def score(cut, label, show=False):
    produced = bad = need = got = 0
    for text, r, a in GOLD:
        R = set(r.split()); A = R | set(a.split())
        toks = [t for t in cut(text) if re.search(r"[ぁ-んァ-ヴ一-龯]", t)]
        produced += len(toks); frag = [t for t in toks if t not in A]; bad += len(frag)
        need += len(R); got += len(R & set(toks))
        if show: print(f"  {text}\n    -> {' '.join(toks)}\n    外れ: {' '.join(frag)} | 取りこぼし: {' '.join(sorted(R - set(toks)))}")
    print(f"{label}: 拾った {produced}, 切れ端 {bad} ({bad/produced:.0%}), 拾えてほしい言葉 {got}/{need} ({got/need:.0%})")
