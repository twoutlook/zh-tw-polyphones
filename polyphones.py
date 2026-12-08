"""Correct readings for polyphonic zh-TW words, for TTS models that go through pypinyin (F5-TTS).

The table is polyphones.md next to this file. F5-TTS turns Chinese into pinyin with pypinyin, whose phrase dictionary
is mostly Simplified: a Traditional phrase it does not know falls back to the most common single-character reading
(仔細 -> zai3 xi4). apply() loads the table into pypinyin and keeps the words whole during segmentation, so the model
is fed the right syllables.

In a TTS script, after F5-TTS is importable and before the first infer():
    import polyphones; polyphones.apply()

Check what the model will be fed (run where F5-TTS is installed):
    python -X utf8 polyphones.py 仔細 "一句旁白"
Scan a script for words that are not in the table yet:
    python -X utf8 polyphones.py --scan script.json
"""
import os, re, sys

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "polyphones.md")


def table(path=FILE):
    """{word: [syllable, ...]} from the markdown table (column 1 = word, column 2 = tone-marked pinyin + optional note)."""
    out = {}
    for r in open(path, encoding="utf-8").read().splitlines():
        if not r.startswith("|") or r.startswith("| 詞") or r.startswith("|---"):
            continue
        c = [x.strip() for x in r.strip().strip("|").split("|")]
        word, py = c[0], re.sub(r"[（(].*$", "", c[1]).split()
        if len(py) != len(word):
            raise ValueError(f"polyphones.md: 「{word}」 has {len(word)} characters but {len(py)} syllables: {c[1]}")
        out[word] = py
    return out


class _Cut:
    """rjieba stand-in for f5_tts.model.utils: words of the table are never split or merged into a neighbour."""

    def __init__(self, inner, words):
        self.inner = inner
        self.rx = re.compile("(" + "|".join(map(re.escape, sorted(words, key=len, reverse=True))) + ")")

    def cut(self, text, *a, **k):
        out = []
        for piece in self.rx.split(text):
            if piece:
                out.extend([piece] if self.rx.fullmatch(piece) else self.inner.cut(piece, *a, **k))
        return out

    def __getattr__(self, name):
        return getattr(self.inner, name)


def apply(path=FILE):
    """Load the table into pypinyin and guard the segmentation F5-TTS uses. Returns the number of words."""
    import pypinyin
    import f5_tts.model.utils as u
    T = table(path)
    if not T:
        return 0
    pypinyin.load_phrases_dict({w: [[s] for s in py] for w, py in T.items()})
    if not isinstance(u.rjieba, _Cut):
        u.rjieba = _Cut(u.rjieba, T)
    else:
        u.rjieba = _Cut(u.rjieba.inner, T)
    return len(T)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import f5_tts.model.utils as u
    show = lambda t: " ".join(x for x in u.convert_char_to_pinyin([t])[0] if x.strip())
    if sys.argv[1:2] == ["--scan"]:
        # candidates for the table: places where the Traditional line and its Simplified form get different pinyin
        import json, collections, opencc
        cc = opencc.OpenCC("t2s")
        print(apply(), "word(s) loaded; scanning", sys.argv[2])
        S = json.load(open(sys.argv[2], encoding="utf-8"))
        beats = S.get("hook", []) + [b for c in S.get("chapters", []) for b in c["beats"]] + S.get("closing", [])
        conv = lambda t: [x for x in u.convert_char_to_pinyin([t])[0] if x.strip() and not re.fullmatch(r"\W", x)]
        SANDHI = {("yi1", "yi2"), ("yi1", "yi4"), ("bu4", "bu2"), ("ge4", "ge")}
        hits = collections.defaultdict(list)
        for line in [l for b in beats for l in b["lines"]]:
            a, b = conv(line), conv(cc.convert(line))
            if len(a) == len(b):
                for x, y in zip(a, b):
                    if x != y and (x, y) not in SANDHI:
                        hits[f"{x} -> {y}"].append(line)
        for k, ls in sorted(hits.items(), key=lambda kv: -len(kv[1])):
            print(f"{k}   ({len(ls)} line(s))")
            for l in ls[:4]:
                print("     ", l)
        # second net: a character that got a reading other than its commonest one (解法 -> xie4 fa3 is wrong in the
        # Simplified dictionary too, so the comparison above cannot see it). Many hits are right (得 de, 了 le): read them.
        from pypinyin import lazy_pinyin, Style
        strip = lambda s: re.sub(r"\d", "", s)
        rare = collections.defaultdict(set)
        for line in [l for b in beats for l in b["lines"]]:
            han = [c for c in line if "㄀" <= c <= "鿿"]
            syl = [x for x in conv(line) if not x.isupper()]
            if len(han) != len(syl):
                continue
            for i, (c, s) in enumerate(zip(han, syl)):
                d = lazy_pinyin(c, style=Style.TONE3)[0]
                if strip(s) != strip(d):
                    rare[f"{c} {s} (commonest {d})"].add("".join(han[max(0, i - 2):i + 3]))
        print("\nreadings that are not the character's commonest one — check each:")
        for k, ctx in sorted(rare.items()):
            print(f"  {k}   in: {'、'.join(sorted(ctx)[:6])}")
        sys.exit()
    texts = sys.argv[1:] or list(table())
    before = [show(t) for t in texts]
    n = apply()
    print(f"{n} word(s) loaded from {FILE}")
    for t, b in zip(texts, before):
        a = show(t)
        print(f"{t}\n   before: {b}\n   after : {a}" + ("" if a != b else "   (unchanged)"))
