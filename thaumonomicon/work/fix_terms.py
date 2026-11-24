# -*- coding: utf-8 -*-
"""AI 訳の訳語を公式名にそろえる (用語集に無かった頃に訳したチャンク向け)。
使い方: python work/fix_terms.py <チャンク名の一部> [--apply]   (--apply なしは件数の確認だけ)"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path

WOUT = Path(__file__).resolve().parent / "out"
# 2026-11-24: dreamcraft 01-03 の Blood Magic 用語 (公式訳: Blood Magic_ Alchemical Wizardry の ja_JP)
FIX = [
    ("拡張容量のルーン", "容量加算のルーン"), ("上位容量のルーン", "容量乗算のルーン"), ("転移のルーン", "転送のルーン"),
    ("犠牲のナイフ", "自傷のナイフ"), ("犠牲の短剣", "生贄のダガー"), ("儀式の占い器", "儀式師の指揮棒"),
    ("神秘の祭台", "神秘の柱座"), ("魂の鎧鍛造台", "魂の防具鍛冶器"), ("血抜きのパック", "瀉血者のパック"),
    ("錬金化学セット", "錬金化学用具"), ("幽体ブロック", "霊的ブロック"), ("亡霊の橋の印章", "幻影の橋の印章"),
    ("解放の儀式", "分離の儀式"), ("魔術師のブラッドオーブ", "魔導士のブラッドオーブ"), ("魔術師のオーブ", "魔導士のオーブ"),
    ("束縛の鎧", "結合した防具"), ("浸透スレート", "染み込んだスレート"),
    # 2026-11-24: EMT の公式名 (item.EMT.focus.shield.name) と Thaumcraft の紅の教団のリーダー
    ("シールドの杖星", "盾の杖星"), ("紅の教団の指導者", "紅の教団のリーダー"),
    # Mage は魔術師 (Thaumaturge＝魔導師 と分ける)。Tainted Magic 01・dreamcraft に合わせる
    ("魔導師の鎚矛", "魔術師の鎚矛"),
    # ThaumicHorizons: 公式の selfInfusions.awakeBlood「自己注入: 醒めた血液」
    ("目覚めた血", "醒めた血液"),
    # Cloth of Spacious Folds: dreamcraft 側の訳に合わせる
    ("広き襞の布", "広やかな襞の布"),
]
pat, apply = sys.argv[1], "--apply" in sys.argv
for f in sorted(x for x in WOUT.glob("*.lang") if pat in x.name):
    t = f.read_text(encoding="utf-8")
    for a, b in FIX:
        if a in t:
            print(f"{f.name}: {a} -> {b} x{t.count(a)}")
            t = t.replace(a, b)
    if apply:
        f.write_text(t, encoding="utf-8")
