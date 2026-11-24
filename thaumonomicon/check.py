# -*- coding: utf-8 -*-
"""AI 訳の検査: 欠落・余分・書式 (<BR> <LINE> <IMG>…</IMG> %s §x \n) の数の不一致。
使い方: python check.py [チャンク名の一部]"""
import re, sys
from collections import Counter
from common import WIN, WOUT, parse

TOK = re.compile(r"<IMG>.*?</IMG>|<BR>|<LINE>|<PAGE>|%[0-9]*\$?[sdf]|%%|\n|§[0-9a-fk-or]", re.I)


def toks(v):
    c = Counter(TOK.findall(v))
    # 色・装飾コードは訳文の語順で増減しうるので、リセット以外は数だけ緩く見る
    return Counter({k: n for k, n in c.items() if not k.startswith("§")}), sum(n for k, n in c.items() if k.startswith("§"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pat = sys.argv[1] if len(sys.argv) > 1 else ""
    bad = 0
    for f in sorted(WIN.glob(f"*{pat}*.lang")):
        src = parse(f)
        outs = sorted(WOUT.glob(f.stem + "_p*.lang")) or ([WOUT / f.name] if (WOUT / f.name).exists() else [])
        out = {}
        for o in outs:
            out.update(parse(o))
        miss = [k for k in src if k not in out]
        extra = [k for k in out if k not in src]
        errs = []
        for k, v in src.items():
            if k not in out:
                continue
            (a, sa), (b, sb) = toks(v), toks(out[k])
            if a != b or (sa and not sb):
                errs.append((k, dict(a - b), dict(b - a)))
            # 固有名 (mod 名・学名など) はそのままでよいので、3 語以上の文だけ未訳扱い
            if out[k] == v and len(re.findall(r"[A-Za-z]{2,}", v)) >= 3:
                errs.append((k, "未訳のまま", ""))
        for k in miss[:5]:
            print("  MISSING", k)
        for e in errs[:10]:
            print("  FORMAT", *e)
        print(f"{f.stem}: src={len(src)} out={len(out)} missing={len(miss)} extra={len(extra)} format_errors={len(errs)}")
        bad += len(miss) + len(extra) + len(errs)
    print("OK" if not bad else "NG")


if __name__ == "__main__":
    main()
