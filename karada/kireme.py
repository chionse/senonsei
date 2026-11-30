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
# 一字の漢字のあと(kanji_ato)
#   「日が」「本を」のように、つなぎだけが続く字は物の名前。
#   「書く」「読んだ」のように、つなぎでないひらがなが続く字は、送りがなを持つ言葉。
# ひらがなの言葉(hiragana_words)
#   両端が、句読点や漢字との境か、強いつなぎで切れていたひらがなのかけら。「まだ」「あなた」「ときどき」。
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
TSUNAGI_STRONG = 0.85  # これだけ閉じるつなぎは強い。ひらがなの言葉の端に使う
TSUNAGI_RESTS_KEPT = 30  # つなぎのあとに何が続いたかは、これだけまで覚える
KANJI_ATO_FROM = 3  # 一字の漢字は、これだけ見かけたら物の名前か送りがなの字かを決める
KANJI_IS_A_NAME = 0.5  # つなぎだけが続いたのがこれだけあれば、物の名前
HIRAGANA_WORD_FROM = 3  # ひらがなの言葉は、これだけ見かけたら言葉とみなす
HIRAGANA_WORDS_KEPT = 20000  # ひらがなの言葉の記録は、これだけまで
NEVER_FIRST = set("ぁぃぅぇぉっゃゅょゎゕゖん")  # 言葉の頭に来ない字
# 見つけたものを使い始めるのは、片仮名のあとのひらがなをこれだけ見てから。それまでは前の切り方
KIREME_READY_AFTER = 300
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
    return sum(record[0] for unit, record in KIREME["tsunagi"].items() if len(unit) == 1)


def kireme_now():
    """今わかっている切れ目。読むたびに変わるので、見た数が変わった時だけ数え直す。"""
    seen = tsunagi_seen()
    if KIREME_NOW["seen"] == seen:
        return KIREME_NOW
    tsunagi = KIREME["tsunagi"]

    def closes(unit):
        n, closed = tsunagi[unit][0], tsunagi[unit][1]
        return closed / n if n else 0

    units = {}
    for unit, (n, closed, rests) in tsunagi.items():
        if n < TSUNAGI_FROM:
            continue
        # あとにまたつなぎが続くのも、閉じたのと同じに数える(「には」「からの」)
        more = sum(
            k for rest, k in rests.items()
            if any(
                first in tsunagi and tsunagi[first][0] >= TSUNAGI_FROM and closes(first) >= TSUNAGI_CLOSES
                for first in (rest[:1], rest[:2])
            )
        )
        if (closed + more) / n >= TSUNAGI_CLOSES:
            units[unit] = n
    hiragana = {
        word for word, n in KIREME["hiragana_words"].items()
        if n >= HIRAGANA_WORD_FROM and word[0] not in NEVER_FIRST
    }
    KIREME_NOW.update(
        seen=seen,
        units=units,
        strong={unit for unit in units if len(unit) >= 2 or closes(unit) >= TSUNAGI_STRONG},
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
        if kind_of_piece(left) == "kata" and len(left) >= 2:
            for size in range(1, TSUNAGI_LONGEST + 1):
                if len(piece) < size:
                    break
                record = tsunagi.setdefault(piece[:size], [0, 0, {}])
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
            continue  # 送りがなかもしれないので、ひらがなの言葉は数えない
        if not now["strong"]:
            continue
        for word in cut_by(piece, now["strong"]):
            if 2 <= len(word) <= HIRAGANA_PIECE_LONGEST:
                words[word] = words.get(word, 0) + 1
    if len(words) > HIRAGANA_WORDS_KEPT:
        # 一度しか見ていないものから手放す
        for word in [w for w, n in words.items() if n <= 1][: len(words) - HIRAGANA_WORDS_KEPT]:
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
            # 区切りのすぐあとに、つなぎは来ない。送りがなの字のすぐあとにも
            if piece in units and not (first and after in ("edge", "okurigana")):
                stacked = path and path[-1][0] == "tsunagi" and len(path[-1][1]) == 1 and len(piece) == 1
                choices.append((TSUNAGI_AFTER_TSUNAGI if stacked else 0.0, "tsunagi"))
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


def words_in(text, with_tsunagi=False, known=()):
    """文から言葉を拾う。見つけた切れ目がまだ少ないうちは、前の切り方のまま。

    with_tsunagi なら、つなぎも ("の" のように) 並びに入れる。文の骨組みを読む時に使う。
    known は、長い漢字の並びを切る時に頼る、知っている言葉。"""
    if not kireme_is_ready():
        return WORD_CANDIDATE.findall(text)
    now = kireme_now()
    pieces = KIREME_PIECE.findall(text)
    found = []
    for at, piece in enumerate(pieces):
        kind = kind_of_piece(piece)
        if kind == "edge":
            found.extend(KIREME_OTHER.findall(piece))
        elif kind == "kata":
            if len(piece) >= 2:
                found.append(piece)
        elif kind == "kanji":
            following = kind_of_piece(pieces[at + 1]) if at + 1 < len(pieces) else "edge"
            if len(piece) >= 5:
                found.extend(split_long_kanji(piece, known))
            elif len(piece) >= 2 or following in ("hira", "edge"):
                found.append(piece)
        else:
            left = pieces[at - 1] if at else ""
            left_kind = kind_of_piece(left)
            if left_kind == "kanji" and len(left) == 1:
                after = what_comes_after_the_kanji(left)
            else:
                after = left_kind
            for how, bit in cut_the_hiragana(piece, after, now):
                if how == "okurigana":
                    if found and found[-1] == left:
                        found[-1] = left + bit
                    else:
                        found.append(left + bit)
                elif how == "tsunagi":
                    if with_tsunagi:
                        found.append(bit)
                elif how in ("word", "new"):
                    found.append(bit)
    return found
