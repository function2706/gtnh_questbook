# -*- coding: utf-8 -*-
"""未訳の研究キーを work/in/<mod>__NN.lang に分割し、各チャンクの用語集 <mod>__NN.glossary.tsv を作る。
既に work/in にある (AI 訳の元にした) キーで、英語が変わっていないものは対象外。
使い方: python split.py [1チャンクの目安文字数=12000]   /   python split.py --glossary (用語集だけ作り直す)"""
import re, sys
from common import SRC, NAMES, WIN, parse, mods, untranslated, load_dir, JA_CHARS


def glossary():
    """公式訳の付いたアイテム名・研究名 (英語→日本語)。"""
    g = {}
    files = [(SRC / f"{m}.en.lang", SRC / f"{m}.ja.lang") for m in mods()]
    files += [(f, f.with_name(f.name[:-8] + ".ja.lang")) for f in sorted(NAMES.glob("*.en.lang"))]
    for enf, jaf in files:
        en, ja = parse(enf), parse(jaf)
        for k, v in en.items():
            j = ja.get(k, "")
            if not (k.endswith(".name") or re.search(r"research[._]name", k)):
                continue
            v = re.sub(r"§.", "", v).strip()
            j = re.sub(r"§.", "", j).strip()
            if 4 <= len(v) <= 40 and JA_CHARS.search(j) and "%" not in v:
                g.setdefault(" ".join(re.findall(r"[a-z0-9'+-]+", v.lower())), (v, j))
    return g


def write_glossary(name, text, gl):
    # 用語は単語の連なり (1〜6 語) で引く (全用語を正規表現で総当たりすると遅い)
    words = re.findall(r"[a-z0-9'+-]+", text.lower())
    grams = {" ".join(words[i:i + n]) for n in range(1, 7) for i in range(len(words) - n + 1)}
    terms = sorted({gl[t] for t in grams if t in gl}, key=lambda x: -len(x[0]))
    (WIN / f"{name}.glossary.tsv").write_text("".join(f"{a}\t{b}\n" for a, b in terms), encoding="utf-8")
    return terms


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    gl = glossary()
    if sys.argv[1:] == ["--glossary"]:
        # 既存チャンクの用語集だけ作り直す (用語集の材料を増やしたとき)
        for f in sorted(WIN.glob("*.lang")):
            print(f.stem, len(write_glossary(f.stem, f.read_text(encoding="utf-8"), gl)), "terms")
        return
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 12000
    done = load_dir(WIN)
    WIN.mkdir(parents=True, exist_ok=True)
    for m in mods():
        en = parse(SRC / f"{m}.en.lang")
        todo = {k: v for k, v in untranslated(en, parse(SRC / f"{m}.ja.lang"), m).items()
                if done.get(m, {}).get(k) != v}
        if not todo:
            continue
        n = sum(1 for f in WIN.glob("*.lang") if f.name.rsplit("__", 1)[0] == m)  # 追加分は続きの番号から (mod 名の [] は glob に使えない)
        chunk, cur = [], 0
        items = list(todo.items())
        for i, (k, v) in enumerate(items):
            chunk.append(f"{k}={v}")
            cur += len(v)
            if cur >= size or i == len(items) - 1:
                n += 1
                name = f"{m}__{n:02d}"
                text = "\n".join(chunk)
                (WIN / f"{name}.lang").write_text(text + "\n", encoding="utf-8")
                terms = write_glossary(name, text, gl)
                print(f"{name}: {len(chunk)} keys, {cur} chars, {len(terms)} terms")
                chunk, cur = [], 0


if __name__ == "__main__":
    main()
