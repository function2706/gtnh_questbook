# -*- coding: utf-8 -*-
"""AI 訳から、ゲーム用の上書きファイルを dist/config/txloader/forceload/<mod>/lang/ja_JP.lang に作る。
- 公式訳がまだ英語のままのキーだけを入れる (公式が訳したらそちらを優先)
- AI 訳の元にした英語 (work/in) と今の英語が違うキーは外す (原文更新で古くなった訳)
使い方: python build.py"""
import shutil, sys
from common import SRC, WIN, WOUT, DIST, FORCE_REL, parse, mods, untranslated, load_dir


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    src_in, ai = load_dir(WIN), {}
    for f in sorted(WOUT.glob("*.lang")):
        ai.setdefault(f.name.rsplit("__", 1)[0], {}).update(parse(f))  # <mod>__NN_pMM.lang
    if (DIST / FORCE_REL).exists():
        shutil.rmtree(DIST / FORCE_REL)
    total = stale = left = 0
    for m in mods():
        en = parse(SRC / f"{m}.en.lang")
        todo = untranslated(en, parse(SRC / f"{m}.ja.lang"), m)
        lines = []
        for k, v in todo.items():
            t = ai.get(m, {}).get(k)
            if t is None:
                left += 1
            elif t == v:
                pass  # 固有名などで英語のまま (上書き不要)
            elif src_in.get(m, {}).get(k) != v:
                stale += 1
            else:
                lines.append(f"{k}={t}")
        if lines:
            out = DIST / FORCE_REL / m / "lang" / "ja_JP.lang"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text("# GTNH Thaumonomicon AI 訳 (公式訳が未訳の項目だけ)\n" + "\n".join(lines) + "\n", encoding="utf-8")
            total += len(lines)
            print(f"{len(lines):5d} {m}")
    print(f"ai_used={total} untranslated_left={left} ai_stale={stale} -> {DIST / FORCE_REL}")


if __name__ == "__main__":
    main()
