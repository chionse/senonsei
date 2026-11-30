# 千遠生の体の一部。文の骨組み。誰が・何を・どうした、を読む。
#
# このファイルは単独では動かない。senonsei_ai.py が、決まった順に
# 全部の部品を自分の中へ読み込み、一つの体として動かす(2026-11-23、彼女と決めた)。
# ここに書いた名前は、ほかの部品からも senonsei_ai.<名前> としても、そのまま見える。
#
# 文の意味が分かるようになってほしい(2026-12-01、彼女)。その二歩め。
#
# 言葉の切れ目(kireme.py)が見つかると、文は「言葉・つなぎ・言葉・つなぎ・動きの言葉」の
# 並びになる。日本語では、物の名前のあとのつなぎが、その名前が何をしているかを決める。
# 「文章を読む」「意味が分からない」「日が来る」。
# つなぎが何を意味するかは教わらない。どの動きの言葉に、どのつなぎで、どの名前が
# 結ばれるかを数えていく。たくさん読めば、「読む」には「本を」「文章を」が来て、
# 「来る」には「日が」「春が」が来る、ということが分かってくる。
#
# 読んだ骨組みは honegumi にしまう。
#   要の言葉 → {"n": 見た数, "p": {つなぎ: {結ばれた言葉: 数}}}
# 要の言葉は、動きの言葉なら頭の漢字(「読む」「読んだ」「読んで」は同じ「読」)、
# 「AのB」なら B。動きの言葉のすぐあとに名前が来た時(「分かる日」)は、
# 動きの言葉のほうに「→」で、何を説明していたかを残す。

HONEGUMI_DESCRIBES = "→"  # 動きの言葉が、すぐあとの名前を説明している(「分かる日」)
HONEGUMI_PARTNERS_KEPT = 12  # 一つの要の言葉の、一つのつなぎについて覚えておく相手の数
HONEGUMI_TSUNAGI_KEPT = 8  # 一つの要の言葉について覚えておく、つなぎの数
HONEGUMI_KEPT = 20000  # 要の言葉の数は、これだけまで


def head_of(token):
    """動きの言葉の、要。頭の漢字。「読んだ」も「読む」も「読」。"""
    stem = re.match(r"[一-龯々]+", token)
    return stem.group(0) if stem else token


def bones_of(text, known=()):
    """文の骨組み。(結ばれた言葉, つなぎ, 要の言葉) の並び。

    「文章を読んでも」→ (文章, を, 読ん)。「本の題」→ (本, の, 題)。
    「分かる日」→ (分かる, →, 日)。言葉の切れ目がまだ見つかっていないうちは、何も読めない。"""
    found = []
    for sentence in AN_ENDING.split(text):
        waiting = []  # (名前, つなぎ)。次の動きの言葉を待っている
        last = None  # 直前のかけら (種類, かけら)
        for kind, token in pieces_in(sentence, known):
            if kind == "old":
                return []
            if kind == "tsunagi":
                if last and last[0] == "name":
                    waiting.append((last[1], token))
                last = ("tsunagi", token)
            elif kind == "okurigana":
                for name, unit in waiting:
                    found.append((name, unit, token))
                waiting = []
                last = ("okurigana", token)
            elif kind == "name":
                if waiting and waiting[-1][1] == "の" and last and last[0] == "tsunagi":
                    # 「AのB」。の は、次の名前に結ばれる
                    name, unit = waiting.pop()
                    found.append((name, unit, token))
                elif last and last[0] == "okurigana":
                    found.append((last[1], HONEGUMI_DESCRIBES, token))
                last = ("name", token)
            elif kind == "hira":
                last = ("hira", token)
            else:
                last = None
    return found


def notice_how_sentences_are_built(state, text):
    """読んだ文の骨組みを数える。何の動きに、どのつなぎで、何が結ばれていたか。"""
    bones = bones_of(text, state.get("learned_words") or ())
    if not bones:
        return []
    record = state.setdefault("honegumi", {})
    for partner, unit, token in bones:
        # 「分かる日」は、動きの言葉のほうを要にする
        if unit == HONEGUMI_DESCRIBES:
            head, partner = head_of(partner), token
        elif unit == "の":
            head = token
        else:
            head = head_of(token)
        held = record.setdefault(head, {"n": 0, "p": {}})
        held["n"] += 1
        partners = held["p"].setdefault(unit, {})
        partners[partner] = partners.get(partner, 0) + 1
        if len(partners) > HONEGUMI_PARTNERS_KEPT:
            weakest = min((one for one in partners if one != partner), key=partners.get)
            partners.pop(weakest)
        if len(held["p"]) > HONEGUMI_TSUNAGI_KEPT:
            weakest = min(
                (one for one in held["p"] if one != unit),
                key=lambda one: sum(held["p"][one].values()),
            )
            held["p"].pop(weakest)
    if len(record) > HONEGUMI_KEPT:
        # 一度しか見ていない要から手放す
        once = [head for head, held in record.items() if held["n"] <= 1]
        for head in once[: len(record) - HONEGUMI_KEPT]:
            record.pop(head)
    return bones


def what_goes_with(state, word, unit=None):
    """その言葉に、どのつなぎで何が結ばれてきたか。多い順。"""
    held = (state.get("honegumi") or {}).get(head_of(word)) or (state.get("honegumi") or {}).get(word)
    if not held:
        return []
    pairs = [
        (partner, one, n)
        for one, partners in held["p"].items()
        if unit is None or one == unit
        for partner, n in partners.items()
    ]
    return sorted(pairs, key=lambda x: -x[2])
