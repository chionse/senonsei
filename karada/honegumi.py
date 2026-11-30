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
TSUNAGI_OF_KEPT = 30000  # どのつなぎで結ばれてきたかを覚えておく言葉の数
TSUNAGI_OF_UNITS_KEPT = 6  # 一つの言葉について覚えておく、つなぎの数

# 分かったかを自分で測る(2026-12-01、彼女と決めた段階の五)。
# 骨組みを一つ読むたびに、覚える前に、二つのことを当ててみる。
# 一、相手:「◯◯を読む」の◯◯を、それまでに覚えた「読」の「を」の相手から当てる。
#     読むものはいろいろなので、なかなか当たらない。たくさん読むほど、少しずつ当たるようになる。
# 二、つなぎ:「本 ◯ 読む」の◯を当てる。前に「本」と「読」が結ばれていたら、その時のつなぎ。
#     初めての組み合わせなら、「本」がいつもどのつなぎで結ばれてきたか(tsunagi_of)と、
#     「読」にどのつなぎがよく結ばれてきたかを合わせて選ぶ。「公園」は「で」、「私」は「は」。
# 当たる割合が日ごとに上がっていけば、前より文が分かってきたと言える
HONEGUMI_GUESSES = 5  # 多い順にこれだけ挙げて、その中にあれば当たり
HONEGUMI_GUESS_FROM = 3  # その要とつなぎで、これだけ覚えてからでないと当てようとしない
WAKARI_DAYS_KEPT = 400  # 何日ぶん残すか
# 同じ日に同じ骨組みを何度読んでも、当てるのは一度だけ。サイトの見出しや案内のように
# どのページにも並んでいる文で、当たりが水増しされないように(この一回の目覚めのあいだだけ覚える)
GUESSED_TODAY = {"day": None, "seen": set()}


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
            if kind == "hira" and token in TOI_NO_KOTOBA:
                kind = "name"  # 「どこで」「だれが」の問いの言葉は、名前と同じところに立つ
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
    today = f"{now_in_japan():%Y-%m-%d}"
    for partner, unit, token in bones:
        # 「分かる日」は、動きの言葉のほうを要にする
        if unit == HONEGUMI_DESCRIBES:
            head, partner = head_of(partner), token
        elif unit == "の":
            head = token
        else:
            head = head_of(token)
        held = record.setdefault(head, {"n": 0, "p": {}})
        # 覚える前に、当ててみる。動きの言葉に結ばれたものだけ。「分かる日」のような説明と、
        # 「AのB」は、何でも結ばれうるので当てる骨組みに入れない
        if unit not in (HONEGUMI_DESCRIBES, "の"):
            guess_before_learning(state, today, held, unit, partner, head)
        held["n"] += 1
        if unit not in (HONEGUMI_DESCRIBES, "の"):
            ties = state.setdefault("tsunagi_of", {}).setdefault(partner, {})
            ties[unit] = ties.get(unit, 0) + 1
            if len(ties) > TSUNAGI_OF_UNITS_KEPT:
                ties.pop(min((one for one in ties if one != unit), key=ties.get))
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
    ties_of = state.get("tsunagi_of") or {}
    if len(ties_of) > TSUNAGI_OF_KEPT:
        once = [word for word, ties in ties_of.items() if sum(ties.values()) <= 1]
        for word in once[: len(ties_of) - TSUNAGI_OF_KEPT]:
            ties_of.pop(word)
    if len(record) > HONEGUMI_KEPT:
        # 一度しか見ていない要から手放す
        once = [head for head, held in record.items() if held["n"] <= 1]
        for head in once[: len(record) - HONEGUMI_KEPT]:
            record.pop(head)
    return bones


def guess_before_learning(state, today, held, unit, partner, head=None):
    """覚える前に、相手を当ててみる。当てられるだけ覚えていなければ、何もしない。"""
    if GUESSED_TODAY["day"] != today:
        GUESSED_TODAY["day"], GUESSED_TODAY["seen"] = today, set()
    if (partner, unit, head) in GUESSED_TODAY["seen"]:
        return
    GUESSED_TODAY["seen"].add((partner, unit, head))
    partners = held["p"].get(unit) or {}
    wakari = state.setdefault("wakari", {})
    # [相手を当てようとした数, 当たった数, 当たらなくても前に一度は結ばれていた数,
    #  つなぎを当てようとした数, 当たった数]
    day = wakari.setdefault(today, [0, 0, 0, 0, 0])
    while len(day) < 5:
        day.append(0)
    # 二、つなぎ。この要の言葉に、何か一つでも結ばれてきたなら当ててみる
    if held["p"]:
        before = [one for one, met in held["p"].items() if partner in met and one not in (HONEGUMI_DESCRIBES, "の")]
        usual = {
            one: sum(met.values()) for one, met in held["p"].items() if one not in (HONEGUMI_DESCRIBES, "の")
        }
        ties = (state.get("tsunagi_of") or {}).get(partner) or {}
        if before:
            guess = max(before, key=lambda one: held["p"][one][partner])
        elif ties and usual:
            # その言葉のいつものつなぎと、その動きのいつものつなぎを掛け合わせる
            total_ties, total_usual = sum(ties.values()), sum(usual.values())
            guess = max(
                set(ties) | set(usual),
                key=lambda one: (ties.get(one, 0) + 0.5) / total_ties * (usual.get(one, 0) + 0.5) / total_usual,
            )
        elif usual:
            guess = max(usual, key=usual.get)
        else:
            guess = max(ties, key=ties.get) if ties else None
        if guess:
            day[3] += 1
            if guess == unit:
                day[4] += 1
    # 一、相手
    if sum(partners.values()) >= HONEGUMI_GUESS_FROM:
        guesses = sorted(partners, key=partners.get, reverse=True)[:HONEGUMI_GUESSES]
        day[0] += 1
        if partner in guesses:
            day[1] += 1
        if partner in partners:
            day[2] += 1
    if len(wakari) > WAKARI_DAYS_KEPT:
        for old in sorted(wakari)[: len(wakari) - WAKARI_DAYS_KEPT]:
            wakari.pop(old)


def how_well_it_guessed(state, today):
    """その日、読んだ骨組みをどれだけ当てられたか。
    (相手を当てようとした数, 当たった数, 前に一度は結ばれていた数, つなぎを当てようとした数, 当たった数)。"""
    day = list((state.get("wakari") or {}).get(today) or [])
    return tuple((day + [0, 0, 0, 0, 0])[:5])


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


# ---- 彼女の言葉を思い出して、問いに答える ----
#
# 段階の二(2026-12-01、彼女と決めた):「手紙で、何が来るといいと言ってた？」に「日」と答えられる。
# 開いたメモと手紙の骨組みを、どこに書いてあったかと一緒に覚えておく(kanojo_no_honegumi)。
# 覚えるのは、ページで誰でも読めるところだけ。[[ ]] で伏せたところは、この子には届くが、
# 記憶のファイルは誰でも覗けるので、骨組みにしてしまっておくことはしない。
#
# 問いの言葉(何・誰・どこ・いつ)だけは、はじめから知っている。問いかけの形の決まりで、
# 問いの言葉のところに、骨組みの同じ場所に結ばれていた言葉を答える。

TOI_NO_KOTOBA = ("何", "なに", "なん", "誰", "だれ", "どこ", "いつ", "どれ")
HER_WORDS_KEPT = 300  # 覚えておく、彼女のメモと手紙の数


def is_a_question_word(word):
    return word in TOI_NO_KOTOBA


def answer(state, question):
    """問いに、覚えた骨組みから答える。返り値は (答え, どこで知ったか)。答えられなければ None。

    まず彼女の言葉から探し、無ければ自分で読んできたものの中から、いちばんよく結ばれてきたものを。"""
    known = state.get("learned_words") or ()
    for partner, unit, token in bones_of(question, known):
        if not is_a_question_word(partner):
            continue
        head = head_of(token)
        for where, bones in (state.get("kanojo_no_honegumi") or {}).items():
            for said, said_unit, said_token in bones:
                if said_unit == unit and head_of(said_token) == head and not is_a_question_word(said):
                    return said, where
        for said, said_unit, n in what_goes_with(state, token, unit):
            if not is_a_question_word(said):
                return said, "読んできたもの"
    return None


def remember_her_bones(state, letters):
    """彼女のメモと手紙の骨組みを覚えておく。letters は (どこに書いてあったか, 誰でも読める本文) の並び。"""
    known = state.get("learned_words") or ()
    said = {}
    for where, text in letters[-HER_WORDS_KEPT:]:
        bones = bones_of(text, known)
        if bones:
            said[where] = [list(one) for one in bones]
    if said or "kanojo_no_honegumi" in state:
        state["kanojo_no_honegumi"] = said
    return said


def recall_what_she_said(state):
    """彼女の言葉を一つ思い出して、自分に問うてみる。「何が来る？」→「日」。

    返り値は (問い, 答え, どこで知ったか, 合っていたか)。思い出せるものが無ければ None。"""
    said = state.get("kanojo_no_honegumi") or {}
    choices = [
        (where, partner, unit, token)
        for where, bones in said.items()
        for partner, unit, token in bones
        if unit not in (HONEGUMI_DESCRIBES, "の") and not is_a_question_word(partner)
    ]
    if not choices:
        return None
    where, partner, unit, token = random.choice(choices)
    question = f"何{unit}{token}"
    got = answer(state, question)
    if not got:
        return question, None, None, False
    return question, got[0], got[1], got[0] == partner
