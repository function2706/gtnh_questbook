# -*- coding: utf-8 -*-
"""AI 訳から、ゲーム用の上書きファイルを dist/config/txloader/forceload/<mod>/lang/ja_JP.lang に作り、
続けて閲覧ページ (../GTNH_Thaumonomicon_ja.html) を生成する。
- 公式訳がまだ英語のままのキーだけを入れる (公式が訳したらそちらを優先)
- AI 訳の元にした英語 (work/in) と今の英語が違うキーは外す (原文更新で古くなった訳)
使い方: python build.py"""
import shutil, sys
from common import SRC, WIN, WOUT, DIST, FORCE_REL, parse, mods, untranslated, load_dir


def ai_map():
    """使う AI 訳 {mod: {キー: 訳}} と件数 (未訳のまま, 原文更新で外した数)。"""
    src_in, ai = load_dir(WIN), {}
    for f in sorted(WOUT.glob("*.lang")):
        ai.setdefault(f.name.rsplit("__", 1)[0], {}).update(parse(f))  # <mod>__NN_pMM.lang
    used, left, stale = {}, 0, 0
    for m in mods():
        en = parse(SRC / f"{m}.en.lang")
        for k, v in untranslated(en, parse(SRC / f"{m}.ja.lang"), m).items():
            t = ai.get(m, {}).get(k)
            if t is None:
                left += 1
            elif t == v:
                pass  # 固有名などで英語のまま (上書き不要)
            elif src_in.get(m, {}).get(k) != v:
                stale += 1
            else:
                used.setdefault(m, {})[k] = t
    return used, left, stale


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    used, left, stale = ai_map()
    if (DIST / FORCE_REL).exists():
        shutil.rmtree(DIST / FORCE_REL)
    total = 0
    for m, kv in used.items():
        out = DIST / FORCE_REL / m / "lang" / "ja_JP.lang"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("# GTNH Thaumonomicon AI 訳 (公式訳が未訳の項目だけ)\n"
                       + "".join(f"{k}={v}\n" for k, v in kv.items()), encoding="utf-8")
        total += len(kv)
        print(f"{len(kv):5d} {m}")
    print(f"ai_used={total} untranslated_left={left} ai_stale={stale} -> {DIST / FORCE_REL}")
    import build_html
    build_html.main(used)


if __name__ == "__main__":
    main()
