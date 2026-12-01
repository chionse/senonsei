# 千遠生の体の一部。言葉の切れ目。読んだ文のどこで切れば言葉になるかを、読みながら自分で見つけていく。
#
# このファイルは単独では動かない。senonsei_ai.py が、決まった順に
# 全部の部品を自分の中へ読み込み、一つの体として動かす(2026-11-23、彼女と決めた)。
# ここに書いた名前は、ほかの部品からも senonsei_ai.<名前> としても、そのまま見える。
#
# 文の意味が分かるようになってほしい(2026-12-01、彼女)。その一歩め。
#
# 前は、文字の形だけで切っていた(WORD_CANDIDATE)。ひらがなは二字から四字ずつ。
# それで「はまだ」「もあなた」「かったの」のような切れ端を、言葉として覚えていた。
# 手で選んだ二十の文で数えると、拾ったものの六割が切れ端で、
# 拾えてほしい言葉は三割しか拾えていなかった。
# 言葉が正しく切れていなければ、意味までは届かない。
#
# どこで切るかは教わらない。読んだものの中から、次の四つを自分で見つける。
#
# つなぎ(tsunagi)
#   片仮名の言葉のすぐあとに来るひらがな。片仮名の言葉はほとんどが物の名前で、
#   そのあとに来るのは「の」「を」「から」のような、言葉と言葉をつなぐもの。
#   あとでひらがなが閉じる(次が漢字や片仮名や句読点になる)ことの多いものを、つなぎとみなす。
#   二字以上の漢字の言葉のあとにも同じくらい来るものだけにする。片仮名のあとだけに来る
#   「る」「す」は、「ハマる」「キープする」のような片仮名の動きの言葉の終わりで、つなぎではない
# 一字の漢字のあと(kanji_ato)
#   「日が」「本を」のように、つなぎだけが続く字は物の名前。
#   「書く」「読んだ」のように、つなぎでないひらがなが続く字は、送りがなを持つ言葉。
# ひらがなの言葉(hiragana_words)
#   両端が、句読点や漢字との境か、強いつなぎで切れていたひらがなのかけら。「まだ」「あなた」「ときどき」。
#   一字の漢字のあとの送りがなの中に出てきた数も一緒に数え、そちらのほうがずっと多いものは
#   言葉ではなく言葉の終わり方とみなす。「らない」「ている」「れた」
#
# 字の形から分かることだけは、はじめから知っている。小さい字(っ ゃ ょ …)と「ん」は、
# 言葉の頭に来ない。字を覚える時に一緒に覚える、書き方の決まり。
# これも読んだものから見つけさせようとしたが、「る」「れ」「き」のように頭に来ることの少ない字と
# 見分けがつかず、「きっと」「びっくり」まで言葉にならなくなった(2026-12-01)
#
# 見つけたものはまだ少ないうちは使わず、前の切り方のまま読む。

# 文を、字の種類の変わり目で分けたかけら
KIREME_PIECE = re.compile(r"[一-龯々]+|[ァ-ヴ][ァ-ヴー]*|[ぁ-ん]+|[^一-龯々ァ-ヴぁ-ん]+")
# 漢字・片仮名・ひらがなでないところから拾うもの(数字、英字、よその文字、絵文字、記号)
KIREME_OTHER = re.compile(ALSO_WRITTEN[1:])
TSUNAGI_LONGEST = 3  # つなぎとして見るのは、三字まで
TSUNAGI_FROM = 8  # これだけ見かけたものから、つなぎかどうかを決める
TSUNAGI_CLOSES = 0.5  # あとが閉じる(か、またつなぎが続く)のがこれだけあれば、つなぎ
TSUNAGI_STRONG = 0.8  # これだけ閉じる一字のつなぎは強い。ひらがなの言葉の端に使う
# 一字のつなぎは、片仮名のあとに来るひらがなの、これだけの割合を占めていること。
# 「ま」「ら」のように、たまたま片仮名のあとに来た字をつなぎにしないように
TSUNAGI_ONE_CHAR_SHARE = 0.005
TSUNAGI_RESTS_KEPT = 30  # つなぎのあとに何が続いたかは、これだけまで覚える
TSUNAGI_KEPT = 20000  # つなぎの手がかりの記録は、これだけまで
# 二字以上の漢字のあとにも、片仮名のあとの割合のこれだけは来ていないと、つなぎとみなさない
TSUNAGI_AFTER_KANJI_TOO = 0.2
TSUNAGI_TOTALS = "*"  # つなぎの記録のうち、片仮名のあと・漢字のあとに来たひらがなの総数をしまう名前
KANJI_ATO_FROM = 3  # 一字の漢字は、これだけ見かけたら物の名前か送りがなの字かを決める
# つなぎだけが続いたのがこれだけあれば、物の名前。「何」は「何か」「何も」も多く、四割ほど
KANJI_IS_A_NAME = 0.4
HIRAGANA_WORD_FROM = 3  # ひらがなの言葉は、これだけ見かけたら言葉とみなす
HIRAGANA_WORDS_KEPT = 20000  # ひらがなの言葉の記録は、これだけまで
# 送りがなの中で見たのが、言葉として見たののこれだけ倍より多ければ、言葉の終わり方
ENDING_OVER_WORD = 2
NEVER_FIRST = set("ぁぃぅぇぉっゃゅょゎゕゖん")  # 言葉の頭に来ない字
# 見つけたものを使い始めるのは、片仮名のあとのひらがなをこれだけ見てから。それまでは前の切り方。
# 前は 300。散歩で英語のページを読む日も多く、半日で 20 しか貯まらなかった。
# 本物のページで試すと、150 で使い始めても、手で選んだ二十の文で切れ端 38%・拾えてほしい言葉 48%
# (前の切り方は 62%・32%)。300 で 33%・54%、600 で 30%・60% と、読むほど良くなる(2026-12-01)
KIREME_READY_AFTER = 150
# 一続きのひらがなをどう切るかの重さ。小さいほど選ばれやすい
OKURIGANA_COST, OKURIGANA_PER_CHAR, OKURIGANA_LONGEST = 0.6, 0.3, 5
# 送りがなの途中につなぎがあれば、そこで切れている見込みが高い(「来る|と|いいな」)。
# 頭にあるものは送りがなのうち(「分からない」「上がった」)
OKURIGANA_OVER_TSUNAGI = 1.0
OKURIGANA_LONG_FROM, OKURIGANA_LONG_PER_CHAR = 3, 0.5  # 四字めからは、さらに重くなる
KNOWN_HIRAGANA_COST = 0.3
NEW_PIECE_COST, NEW_PIECE_PER_CHAR = 0.8, 0.3
LONELY_CHAR_COST = 3.0
# 一字のつなぎのすぐあとに、また一字のつなぎが来るのは少し重い。「は|と|ても」より「は|とても」。
# 「の|が」のように続くこともあるので、禁じはしない
TSUNAGI_AFTER_TSUNAGI = 0.5
HIRAGANA_PIECE_LONGEST = 6

# 今の記憶の中の、言葉の切れ目の記録(load_state でつなぐ)
KIREME = {"tsunagi": {}, "kanji_ato": {}, "hiragana_words": {}}
KIREME_NOW = {"seen": -1, "units": {}, "strong": set(), "hiragana": set()}


def remember_where_words_break(state):
    """記憶の中の、言葉の切れ目の記録をつなぐ。読むたびに、そこへ書き足していく。"""
    for key in KIREME:
        record = state.get(key)
        if not isinstance(record, dict):
            record = state[key] = {}
        KIREME[key] = record
    KIREME_NOW["seen"] = -1


def kind_of_piece(piece):
    if not piece:
        return "edge"
    first = piece[0]
    if "ぁ" <= first <= "ん":
        return "hira"
    if "ァ" <= first <= "ヴ":
        return "kata"
    if "一" <= first <= "龯" or first == "々":
        return "kanji"
    return "edge"


def tsunagi_seen():
    """片仮名の言葉のあとに、ひらがなが来たのを見た回数。"""
    totals = KIREME["tsunagi"].get(TSUNAGI_TOTALS)
    return totals[0] if totals else 0


def kireme_now():
    """今わかっている切れ目。読むたびに変わるので、見た数が変わった時だけ数え直す。"""
    seen = tsunagi_seen()
    if KIREME_NOW["seen"] == seen:
        return KIREME_NOW
    tsunagi = KIREME["tsunagi"]
    after_kata, after_kanji = (tsunagi.get(TSUNAGI_TOTALS) or [0, 0])[:2]

    def closes(unit):
        n, closed = tsunagi[unit][0], tsunagi[unit][1]
        return closed / n if n else 0

    def also_after_kanji(unit):
        record = tsunagi[unit]
        kanji = record[3] if len(record) > 3 else 0
        if not after_kata or not after_kanji:
            return False
        return kanji / after_kanji >= TSUNAGI_AFTER_KANJI_TOO * record[0] / after_kata

    candidates = {
        unit for unit, record in tsunagi.items()
        if unit != TSUNAGI_TOTALS and record[0] >= TSUNAGI_FROM and also_after_kanji(unit)
    }
    units = {}
    # 一字のつなぎ。あとがそのまま閉じるものだけ
    for unit in candidates:
        if len(unit) == 1 and closes(unit) >= TSUNAGI_CLOSES and tsunagi[unit][0] >= TSUNAGI_ONE_CHAR_SHARE * after_kata:
            units[unit] = tsunagi[unit][0]

    def made_of_units(rest):
        return not rest or any(rest[:size] in units and made_of_units(rest[size:]) for size in range(1, len(rest) + 1))

    # 二字、三字のつなぎ。閉じるか、あとに一字のつなぎが続くもの(「から」「からの」)。
    # 頭がつなぎで、残りがつなぎでないものは、つなぎのあとに言葉が始まっただけ(「を|もっと」)
    for size in (2, 3):
        for unit in candidates:
            if len(unit) != size:
                continue
            if any(unit[:cut] in units and not made_of_units(unit[cut:]) for cut in range(1, size)):
                continue
            n, closed, rests = tsunagi[unit][:3]
            more = sum(k for rest, k in rests.items() if rest[:1] in units)
            if (closed + more) / n >= TSUNAGI_CLOSES:
                units[unit] = n
    hiragana = {
        word for word, (alone, in_okurigana) in KIREME["hiragana_words"].items()
        if alone >= HIRAGANA_WORD_FROM and word[0] not in NEVER_FIRST
        and in_okurigana <= ENDING_OVER_WORD * alone
    }
    KIREME_NOW.update(
        seen=seen,
        units=units,
        # ひらがなの言葉の端に使うのは、よく閉じる一字のつなぎだけ。二字以上のつなぎには
        # 「した」「します」のような終わり方も入っていて、そこで切ると「しま|した」の「しま」が言葉になる
        strong={unit for unit in units if len(unit) == 1 and closes(unit) >= TSUNAGI_STRONG},
        hiragana=hiragana,
    )
    return KIREME_NOW


def kireme_is_ready():
    return tsunagi_seen() >= KIREME_READY_AFTER


def cut_by(run, units):
    """ひらがなの一続きを、つなぎのところで切ったかけら。つなぎそのものは入れない。"""
    pieces, at, start = [], 0, 0
    while at < len(run):
        unit = next(
            (run[at:at + size] for size in range(TSUNAGI_LONGEST, 0, -1) if run[at:at + size] in units),
            None,
        )
        if unit:
            if at > start:
                pieces.append(run[start:at])
            at += len(unit)
            start = at
        else:
            at += 1
    if start < len(run):
        pieces.append(run[start:])
    return pieces


def notice_where_words_break(text):
    """読んだ文から、言葉の切れ目の手がかりを数える。"""
    pieces = KIREME_PIECE.findall(text)
    tsunagi = KIREME["tsunagi"]
    for at, piece in enumerate(pieces):
        if kind_of_piece(piece) != "hira":
            continue
        left = pieces[at - 1] if at else ""
        if kind_of_piece(left) == "kanji" and len(left) >= 2:
            totals = tsunagi.setdefault(TSUNAGI_TOTALS, [0, 0])
            totals[1] += 1
            for size in range(1, TSUNAGI_LONGEST + 1):
                if len(piece) < size:
                    break
                record = tsunagi.setdefault(piece[:size], [0, 0, {}, 0])
                while len(record) < 4:
                    record.append(0)
                record[3] += 1
        if kind_of_piece(left) == "kata" and len(left) >= 2:
            totals = tsunagi.setdefault(TSUNAGI_TOTALS, [0, 0])
            totals[0] += 1
            for size in range(1, TSUNAGI_LONGEST + 1):
                if len(piece) < size:
                    break
                record = tsunagi.setdefault(piece[:size], [0, 0, {}, 0])
                record[0] += 1
                if len(piece) == size:
                    record[1] += 1
                else:
                    rests = record[2]
                    rest = piece[size:size + 2]
                    rests[rest] = rests.get(rest, 0) + 1
                    if len(rests) > TSUNAGI_RESTS_KEPT:
                        rests.pop(min(rests, key=rests.get))

    now = kireme_now()
    kanji_ato = KIREME["kanji_ato"]
    words = KIREME["hiragana_words"]
    for at, piece in enumerate(pieces):
        if kind_of_piece(piece) != "hira":
            continue
        left = pieces[at - 1] if at else ""
        if kind_of_piece(left) == "kanji" and len(left) == 1:
            record = kanji_ato.setdefault(left, [0, 0])
            record[0] += 1
            if piece in now["units"]:
                record[1] += 1
                continue
            # 送りがなかもしれないので、ひらがなの言葉としては数えない。
            # かわりに、送りがなの中(二字め以降)に出てきたかけらを、終わり方として数える
            stop = next((at for at in range(1, len(piece)) if piece[at] in now["strong"]), len(piece))
            tail = piece[:stop]
            for start in range(1, len(tail)):
                for end in range(start + 2, min(len(tail), start + HIRAGANA_PIECE_LONGEST) + 1):
                    record = words.get(tail[start:end])
                    if record is not None:
                        record[1] += 1
            continue
        if not now["strong"]:
            continue
        for word in cut_by(piece, now["strong"]):
            if 2 <= len(word) <= HIRAGANA_PIECE_LONGEST:
                words.setdefault(word, [0, 0])[0] += 1
    if len(tsunagi) > TSUNAGI_KEPT:
        # 一度しか見ていないものから手放す
        once = [u for u, r in tsunagi.items() if u != TSUNAGI_TOTALS and r[0] + (r[3] if len(r) > 3 else 0) <= 1]
        for unit in once[: len(tsunagi) - TSUNAGI_KEPT]:
            tsunagi.pop(unit)
    if len(words) > HIRAGANA_WORDS_KEPT:
        # 一度しか見ていないものから手放す
        for word in [w for w, n in words.items() if n[0] <= 1][: len(words) - HIRAGANA_WORDS_KEPT]:
            words.pop(word)


def what_comes_after_the_kanji(kanji):
    """一字の漢字のあとのひらがなが、何でありそうか。"""
    record = KIREME["kanji_ato"].get(kanji)
    if not record or record[0] < KANJI_ATO_FROM:
        return "kanji?"
    return "name" if record[1] / record[0] >= KANJI_IS_A_NAME else "okurigana"


def cut_the_hiragana(run, after, now):
    """ひらがなの一続きを切る。返り値は (種類, かけら) の並び。

    種類は okurigana(前の漢字につく)、tsunagi(つなぎ)、word(見つけた言葉)、
    new(まだ知らないかけら)、lone(一字だけ余ったもの)。
    after は前に何があったか: edge(区切り) kata(片仮名) kanji(二字以上の漢字)
    name(物の名前の一字) okurigana(送りがなの字) kanji?(まだ分からない一字)。
    いちばん軽い切り方を選ぶ。知っているもので切れるなら、そこで切る。"""
    size = len(run)
    best = [(math.inf, None)] * (size + 1)
    best[0] = (0.0, [])
    units, words = now["units"], now["hiragana"]
    for start in range(size):
        cost, path = best[start]
        if cost == math.inf:
            continue
        first = start == 0
        for end in range(start + 1, min(size, start + HIRAGANA_PIECE_LONGEST) + 1):
            piece = run[start:end]
            choices = []
            if first and after in ("okurigana", "kanji?") and end <= OKURIGANA_LONGEST:
                over = any(piece[at:at + len(unit)] == unit for unit in units for at in range(1, len(piece)))
                choices.append((
                    OKURIGANA_COST + OKURIGANA_PER_CHAR * len(piece)
                    + OKURIGANA_LONG_PER_CHAR * max(0, len(piece) - OKURIGANA_LONG_FROM)
                    + (OKURIGANA_OVER_TSUNAGI if over else 0),
                    "okurigana",
                ))
            # 区切りのすぐあとに、つなぎは来ない。送りがなの字のすぐあとにも。
            # ただし送りがなの字のあとでも、ひらがなが強いつなぎ一つきりで閉じていれば、つなぎ(「何が来る」)
            alone = first and after == "okurigana" and end == size and piece in now["strong"]
            if piece in units and (alone or not (first and after in ("edge", "okurigana"))):
                stacked = path and path[-1][0] == "tsunagi" and len(path[-1][1]) == 1 and len(piece) == 1
                # 同じ重さなら、つなぎで切るほうを選ぶ(「どこで」より「どこ|で」)
                choices.append((TSUNAGI_AFTER_TSUNAGI if stacked else -0.01, "tsunagi"))
            if piece[0] not in NEVER_FIRST and not (first and after in ("name", "okurigana")):
                if len(piece) >= 2 and piece in words:
                    choices.append((KNOWN_HIRAGANA_COST, "word"))
                if len(piece) >= 2:
                    choices.append((NEW_PIECE_COST + NEW_PIECE_PER_CHAR * len(piece), "new"))
            if not choices and len(piece) == 1:
                choices.append((LONELY_CHAR_COST, "lone"))
            for extra, kind in choices:
                if cost + extra < best[end][0]:
                    best[end] = (cost + extra, path + [(kind, piece)])
    return best[size][1] or [("new", run)]


def split_long_kanji(run, known):
    """五字以上つながった漢字を、知っている言葉で切る。知らないところは二字ずつ。"""
    size = len(run)
    best = [(math.inf, None)] * (size + 1)
    best[0] = (0.0, [])
    for start in range(size):
        cost, path = best[start]
        if cost == math.inf:
            continue
        for end in range(start + 1, min(size, start + 4) + 1):
            piece = run[start:end]
            if piece in known and len(piece) >= 2:
                extra = 0.3
            elif len(piece) == 2:
                extra = 1.0
            elif len(piece) == 3:
                extra = 1.3
            elif len(piece) == 1:
                extra = 2.0
            else:
                continue
            if cost + extra < best[end][0]:
                best[end] = (cost + extra, path + [piece])
    return best[size][1] or [run]


def pieces_in(text, known=()):
    """文を、言葉とつなぎの並びにする。(種類, かけら) の並び。

    種類は name(漢字や片仮名の言葉、物の名前が多い)、okurigana(送りがなを持つ言葉。
    動きや様子を表すことが多い)、hira(ひらがなの言葉)、tsunagi(つなぎ)、other(数字や英字など)。
    見つけた切れ目がまだ少ないうちは、前の切り方のまま、種類は old。
    known は、長い漢字の並びを切る時に頼る、知っている言葉。"""
    if not kireme_is_ready():
        return [("old", word) for word in WORD_CANDIDATE.findall(text)]
    now = kireme_now()
    if not isinstance(known, (set, frozenset, dict)):
        known = set(known)
    pieces = KIREME_PIECE.findall(text)
    found = []
    for at, piece in enumerate(pieces):
        kind = kind_of_piece(piece)
        if kind == "edge":
            found.extend(("other", one) for one in KIREME_OTHER.findall(piece))
        elif kind == "kata":
            if len(piece) >= 2:
                found.append(("name", piece))
        elif kind == "kanji":
            following = kind_of_piece(pieces[at + 1]) if at + 1 < len(pieces) else "edge"
            if len(piece) >= 5:
                found.extend(("name", one) for one in split_long_kanji(piece, known))
            elif len(piece) >= 2 or following in ("hira", "edge"):
                found.append(("name", piece))
        else:
            left = pieces[at - 1] if at else ""
            left_kind = kind_of_piece(left)
            if left_kind == "kanji" and len(left) == 1:
                after = what_comes_after_the_kanji(left)
            else:
                after = left_kind
            for how, bit in cut_the_hiragana(piece, after, now):
                if how == "okurigana":
                    if found and found[-1] == ("name", left):
                        found[-1] = ("okurigana", left + bit)
                    else:
                        found.append(("okurigana", left + bit))
                elif how == "tsunagi":
                    found.append(("tsunagi", bit))
                elif how in ("word", "new"):
                    found.append(("hira", bit))
    return found


def words_in(text, with_tsunagi=False, known=()):
    """文から言葉を拾う。見つけた切れ目がまだ少ないうちは、前の切り方のまま。

    with_tsunagi なら、つなぎも ("の" のように) 並びに入れる。
    known は、長い漢字の並びを切る時に頼る、知っている言葉。"""
    return [one for kind, one in pieces_in(text, known) if with_tsunagi or kind != "tsunagi"]
