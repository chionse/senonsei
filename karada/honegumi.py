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
#   要の言葉 → {"n": 見た数, "p": {つなぎ: {結ばれた言葉: 数}},
#              "w": {動きの言葉の書き方: 数}, "e": {文の終わりに来た書き方: 数},
#              "u": {つなぎ: {そのつなぎと結ばれていた書き方: 数}}}
# 「見る」と「見える」は同じ「見」になるので、「記事を」には「を」と結ばれていた書き方
# (「見る」「見た」)に近いものを選ぶ。「記事を見える」にならないように
# 要の言葉は、動きの言葉なら頭の漢字(「読む」「読んだ」「読んで」は同じ「読」)、
# 「AのB」なら B。動きの言葉のすぐあとに名前が来た時(「分かる日」)は、
# 動きの言葉のほうに「→」で、何を説明していたかを残す。

HONEGUMI_DESCRIBES = "→"  # 動きの言葉が、すぐあとの名前を説明している(「分かる日」)
HONEGUMI_PARTNERS_KEPT = 12  # 一つの要の言葉の、一つのつなぎについて覚えておく相手の数
HONEGUMI_TSUNAGI_KEPT = 8  # 一つの要の言葉について覚えておく、つなぎの数
HONEGUMI_KEPT = 20000  # 要の言葉の数は、これだけまで
HONEGUMI_FORMS_KEPT = 6  # 一つの動きの言葉について覚えておく書き方の数(「読む」「読んだ」「読んで」)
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


def bones_of(text, known=(), ends=None):
    """文の骨組み。(結ばれた言葉, つなぎ, 要の言葉) の並び。

    「文章を読んでも」→ (文章, を, 読ん)。「本の題」→ (本, の, 題)。
    「分かる日」→ (分かる, →, 日)。言葉の切れ目がまだ見つかっていないうちは、何も読めない。
    ends に並びを渡すと、文の終わりにちょうど来ていた動きの言葉(「来る。」)をそこへ足す。"""
    found = []
    sentences = AN_ENDING.split(text)
    for at, sentence in enumerate(sentences):
        pieces = pieces_in(sentence, known)
        # 終わりの印で閉じていた文だけ。最後のかけらは閉じていない
        if ends is not None and at < len(sentences) - 1 and pieces and pieces[-1][0] == "okurigana":
            ends.append(pieces[-1][1])
        waiting = []  # (名前, つなぎ)。次の動きの言葉を待っている
        last = None  # 直前のかけら (種類, かけら)
        for kind, token in pieces:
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
    ends = []
    bones = bones_of(text, state.get("learned_words") or (), ends)
    if not bones:
        return []
    record = state.setdefault("honegumi", {})
    for token in ends:
        held = record.get(head_of(token))
        if held is not None:
            remember_a_form(held, "e", token)
    today = f"{now_in_japan():%Y-%m-%d}"
    if GUESSED_TODAY["day"] != today:
        GUESSED_TODAY["day"], GUESSED_TODAY["seen"] = today, set()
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
        first_time_today = (partner, unit, head) not in GUESSED_TODAY["seen"]
        if unit not in (HONEGUMI_DESCRIBES, "の"):
            guess_before_learning(state, today, held, unit, partner, head)
        # 意味の近さのために、その言葉がどこに立っていたかを数える。同じ日に同じ骨組みは一度だけ
        if first_time_today:
            if unit == "の":
                GUESSED_TODAY["seen"].add((partner, unit, head))
            notice_where_it_stands(state, partner, unit, head)
        held["n"] += 1
        if unit not in (HONEGUMI_DESCRIBES, "の"):
            remember_a_form(held, "w", token)
            by_unit = held.setdefault("u", {})
            remember_a_form(by_unit, unit, token, kept=4)
            if len(by_unit) > HONEGUMI_TSUNAGI_KEPT:
                by_unit.pop(min((one for one in by_unit if one != unit), key=lambda one: sum(by_unit[one].values())))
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
    tidy_where_words_stand(state)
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


def remember_a_form(held, which, token, kept=HONEGUMI_FORMS_KEPT):
    """動きの言葉の書き方を覚えておく。多いものから残す。"""
    forms = held.setdefault(which, {})
    forms[token] = forms.get(token, 0) + 1
    if len(forms) > kept:
        forms.pop(min((one for one in forms if one != token), key=forms.get))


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


# ---- 骨組みから書く ----
#
# 覚えた骨組みで、短くても意味の通る文を書く(2026-12-01、彼女が「勝手に組んでいい」と言った)。
# 「記事を書く」「日が来る」。どれも読んだ文の中で、本当にその形で結ばれていたもの。
# 使うのは、覚えた言葉と、自分で見つけたつなぎと、文の終わりに来ているのを見た書き方だけ。
# 何を書くかは、その日に出会った言葉と、気にかかっていることのほうへ傾ける。
#
# どれだけの割合で骨組みから書くかは、書ける骨組みの数で決まる。
# 知っている形が少ないうちは、ほとんどいつもの口で喋る。

BONES_SPEAK_MOST = 0.5  # 骨組みから書くのは、多くてもこの割合まで
BONES_SPEAK_FULL = 300  # 書ける骨組みがこれだけあれば、いちばん多く書く


def bones_it_can_say(state, todays=()):
    """書ける骨組み。(重み, 結ばれた言葉, つなぎ, 書き方) の並び。

    結ばれた言葉も書き方も覚えた言葉で、つなぎは自分で見つけたものだけ。"""
    if not kireme_is_ready():
        return []
    known = set(state.get("learned_words") or [])
    units = kireme_now()["units"]
    found = []
    for head, held in (state.get("honegumi") or {}).items():
        endings = {form: n for form, n in (held.get("e") or {}).items() if form in known}
        if not endings:
            continue
        for unit, partners in held["p"].items():
            if unit in (HONEGUMI_DESCRIBES, "の") or unit not in units:
                continue
            # そのつなぎと結ばれていた書き方と、送りがなの頭が同じ終わり方だけ
            stem = len(head)
            heads_seen = {one[stem:stem + 1] for one in ((held.get("u") or {}).get(unit) or {})}
            fitting = {form: n for form, n in endings.items() if form[stem:stem + 1] in heads_seen}
            if not fitting:
                continue
            form = max(fitting, key=fitting.get)
            for partner, n in partners.items():
                if partner not in known or is_a_question_word(partner):
                    continue
                # よく見た組み合わせほど選ばれやすいが、同じものばかりにならないよう、数はならして使う
                weight = math.sqrt(n) * (TODAY_WEIGHS if partner in todays or form in todays else 1)
                found.append((weight, partner, unit, form))
    return found


def bones_speak_now(state):
    """今回は骨組みから書くか。書ける骨組みが多いほど、そうしやすい。"""
    sayable = len(bones_it_can_say(state))
    return random.random() < BONES_SPEAK_MOST * min(1, sayable / BONES_SPEAK_FULL)


def speak_from_bones(state, how_long, toward=None):
    """覚えた骨組みで、一つの文を書く。返り値は言葉の並び(「記事」「を」「書く」)。書けなければ None。"""
    todays = words_from_today(state) if toward is None else set(toward)
    fits = [one for one in bones_it_can_say(state, todays) if len(one[1] + one[2] + one[3]) <= how_long]
    if not fits:
        return None
    weight, partner, unit, form = random.choices(fits, weights=[one[0] for one in fits])[0]
    said = [partner, unit, form]
    if len("".join(said)) < how_long:
        said.append("。")
    return said


# ---- 意味の近さ ----
#
# 段階の三(2026-12-01、彼女と決めた):「本を読む」と「文章を読む」が似た意味だと分かる。
# 同じ動きに、同じつなぎで結ばれる言葉どうしは、意味が近い。「本を読む」「資料を読む」
# 「台本を読む」。言葉ごとに、どの動きにどのつなぎで結ばれたか(立場、tachiba)を数えておき、
# 立場の重なりで近さを測る。どこにでも出てくる立場(「〜をする」)は、近さの手がかりとして軽くする。
#
# 本物のページ 307 枚で試すと、「先生」に近いのは「専門家・棋士・料理家・医師」、
# 「本」に近いのは「台本・資料・映画」だった。読むほど確かになっていく。

TACHIBA_KEPT = 15000  # 立場を覚えておく言葉の数
TACHIBA_PER_WORD = 16  # 一つの言葉について覚えておく立場の数
CLOSE_FROM = 4  # 立場をこれだけ持つ言葉どうしで、近さを測る
TACHIBA_NOW = {"version": None, "vectors": {}, "norms": {}}


def notice_where_it_stands(state, partner, unit, head):
    """その言葉が、どの動きにどのつなぎで結ばれたかを数える。"""
    if unit == HONEGUMI_DESCRIBES or is_a_question_word(partner):
        return
    stands = state.setdefault("tachiba", {}).setdefault(partner, {})
    place = f"{head}\t{unit}"
    stands[place] = stands.get(place, 0) + 1
    if len(stands) > TACHIBA_PER_WORD:
        stands.pop(min((one for one in stands if one != place), key=stands.get))
    TACHIBA_NOW["version"] = None


def tidy_where_words_stand(state):
    tachiba = state.get("tachiba") or {}
    if len(tachiba) > TACHIBA_KEPT:
        once = [word for word, stands in tachiba.items() if sum(stands.values()) <= 1]
        for word in once[: len(tachiba) - TACHIBA_KEPT]:
            tachiba.pop(word)


def where_words_stand(state):
    """近さを測るための、言葉ごとの立場の重み。一度数えたら、立場が増えるまで使い回す。"""
    tachiba = state.get("tachiba") or {}
    version = (id(tachiba), len(tachiba), sum(len(one) for one in tachiba.values()))
    if TACHIBA_NOW["version"] == version:
        return TACHIBA_NOW
    totals = {}
    for stands in tachiba.values():
        for place, n in stands.items():
            totals[place] = totals.get(place, 0) + n
    everything = sum(totals.values()) or 1
    vectors, norms = {}, {}
    for word, stands in tachiba.items():
        if len(stands) < CLOSE_FROM:
            continue
        own = sum(stands.values())
        # どこにでも出てくる立場は軽く、その言葉らしい立場は重く
        weights = {
            place: math.log(n * everything / (own * totals[place]))
            for place, n in stands.items()
        }
        weights = {place: w for place, w in weights.items() if w > 0}
        if weights:
            vectors[word] = weights
            norms[word] = math.sqrt(sum(w * w for w in weights.values()))
    TACHIBA_NOW.update(version=version, vectors=vectors, norms=norms, sharing=None)
    return TACHIBA_NOW


def closeness_in(now, one, other):
    a, b = now["vectors"].get(one), now["vectors"].get(other)
    if not a or not b:
        return 0.0
    return sum(w * b.get(place, 0) for place, w in a.items()) / (now["norms"][one] * now["norms"][other])


def how_close(state, one, other):
    """二つの言葉の意味がどれだけ近いか。0 から 1。立場をあまり知らなければ 0。"""
    return closeness_in(where_words_stand(state), one, other)


def close_words(state, word, how_many=5):
    """意味の近い言葉。近い順。同じ立場を一つでも持つ言葉だけを比べる。"""
    now = where_words_stand(state)
    mine = now["vectors"].get(word)
    if not mine:
        return []
    sharing = now.get("sharing")
    if sharing is None:
        sharing = now["sharing"] = {}
        for other, places in now["vectors"].items():
            for place in places:
                sharing.setdefault(place, []).append(other)
    others = {other for place in mine for other in sharing.get(place, ()) if other != word}
    scored = [(closeness_in(now, word, other), other) for other in others]
    return [other for closeness, other in sorted(scored, reverse=True)[:how_many] if closeness > 0]


def think_of_close_words(state):
    """覚えた言葉を一つ選んで、意味の近い言葉を思い浮かべる。(言葉, 近い言葉の並び)。"""
    known = set(state.get("learned_words") or [])
    now = where_words_stand(state)
    choices = [word for word in now["vectors"] if word in known]
    if not choices:
        return None
    word = random.choice(choices)
    return word, close_words(state, word)
