# -*- coding: utf-8 -*-
"""2026-11-24 同期分の AI 訳を作る。誤字修正だけの項目は旧訳を流用し、変わった箇所だけ直す。"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
rawold = {}
for f in sorted((HERE / 'work/out').glob('*.lang')):
    if 'zz_upd20261124' in f.name: continue
    for line in f.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('betterquesting') and '=' in line:
            k, v = line.split('=', 1); rawold[k] = v
for line in (HERE / 'src/ja_JP.lang.bak').read_text(encoding='utf-8-sig').splitlines():
    if line.startswith('betterquesting') and '=' in line:
        k, v = line.split('=', 1); rawold.setdefault(k, v)
edits = {
 'AAAAAAAAAAAAAAAAAAAKqg': [('LSC、MBF、EnF', 'LSC、ExH、EnF')],
 'hNdNrT_aSKaYi_TnT7cowA': [('HILE、Fluid Shaper、', 'HILE、Mass Solidifier、')],
 'AAAAAAAAAAAAAAAAAAAJ_A': [('MBFで', 'ExHで')], 'AAAAAAAAAAAAAAAAAAAJ_Q': [('MBFで', 'ExHで')],
 'AAAAAAAAAAAAAAAAAAAJ_g': [('MBFで', 'ExHで')], 'AAAAAAAAAAAAAAAAAAAJ_w': [('MBFで', 'ExHで')],
 'AAAAAAAAAAAAAAAAAAAKAA': [('MBFで', 'ExHで')],
 'AAAAAAAAAAAAAAAAAAAJLg': [('%n%n[warn]ジ・エンドには目に見えない雨が降ります。採掘機には屋根をかけて、それからDiscordで文句を言ってください。[/warn]', '')],
}
new = {
 'betterquesting.quest.JhZaTiUfTH2AfBcHulTMVA.desc': '§5§lプリズマリン§rは、深い海の底の構造物に由来すると長らく噂されてきた古代の素材です。その作り方を学ぶことは重要で、性質を探るうちに技術の進歩につながるかもしれません。%n%nプリズマリンの入手方法は2つあります。%n%n§31. Botaniaの《錬金術の触媒／Alchemical Catalyst》か《錬金の泉／Fountain of Alchemy》を使い、ネザークォーツを直接§lプリズマリン§rに変える。§r%n%n§22. 《赤藻バイオマス／Red Algae Biomass》をケルタスクォーツの粉か《プリズマリンクリスタル／Prismarine Crystals》と組み合わせて《くすんだプリズマリン／Dim Prismarine》を作り、それをレーザー刻印機で加工してプリズマリンにする。§r%n%nレーザー刻印機の方法をとっていて、さらに手間をかけて《プリズマティックビー／Prismatic Bee》を育てているなら、その巣板をレシピに加えるとプリズマリンの産出量が2倍になります。%n%nこれまでに整えた設備に合う方法を選んでください。どちらにしても、後でたくさん必要になるので、プリズマリンを安定して供給できるようにしておきましょう。%n%n[warn]《ナクアライト絶縁箔／Naquarite Insulator Foil》を64個持つと、プリズマリンのクエストラインをスキップできます。[/warn]',
 'betterquesting.quest.89FPlXAUS1iUHJlEg0iK7Q.name': 'トリガー：魔術の「根」源',
 'betterquesting.quest.89FPlXAUS1iUHJlEg0iK7Q.desc': '説明なし',
 'betterquesting.quest.yNfD7gXVSraw9bWbtfPzIw.name': 'トリガー：黄昏の森ポータル スキップ',
}
out = []
for line in (HERE / 'work/in/zz_upd20261124.lang').read_text(encoding='utf-8').splitlines():
    k = line.split('=', 1)[0]
    if k in new: out.append(f'{k}={new[k]}'); continue
    v = rawold[k]; qid = k.split('.')[2]
    for a, c in edits.get(qid, []):
        assert a in v, (k, a); v = v.replace(a, c)
    out.append(f'{k}={v}')
(HERE / 'work/out/zz_upd20261124_p01.lang').write_text('\n'.join(out) + '\n', encoding='utf-8')
print(len(out))
