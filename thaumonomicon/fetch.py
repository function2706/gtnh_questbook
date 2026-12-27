# -*- coding: utf-8 -*-
"""GTNH-Translations から、研究キーを持つ mod の英語原文と公式日本語訳を src/ に取得する。
使い方: python fetch.py"""
import json, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from common import SRC, KEY, NAMES, FULL_MODS, modid

# 研究ページは無いが、本文によく出るアイテム名の公式訳を用語集に使う mod (フォルダ名の [modid])
NAME_MODS = {"alchemicalwizardry", "witchery", "botania", "etfuturum", "gregtech", "twilightforest",
             "bloodarsenal", "thaumcraftneiplugin", "extrautils", "appliedenergistics2", "ic2", "enderio",
             "harvestcraft", "minecraft", "magicbees", "forestry", "tinker", "miscutils", "bartworks"}

RAW = "https://raw.githubusercontent.com/GTNewHorizons/GTNH-Translations/master/"
TREE = "https://api.github.com/repos/GTNewHorizons/GTNH-Translations/git/trees/master?recursive=1"


def get(path):
    with urllib.request.urlopen(RAW + urllib.parse.quote(path), timeout=60) as r:
        return r.read().decode("utf-8-sig", errors="replace")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with urllib.request.urlopen(TREE, timeout=60) as r:
        paths = {e["path"] for e in json.load(r)["tree"] if e["type"] == "blob"}
    pairs = []
    for p in paths:
        m = re.match(r"daily-history/resources/(.+?)/lang/en_US\.lang$", p)
        if m:
            ja = f"ja_JP/config/txloader/load/{m[1]}/lang/ja_JP.lang"
            if ja in paths:
                pairs.append((m[1], p, ja))
    SRC.mkdir(exist_ok=True)

    def one(a):
        name, enp, jap = a
        en = get(enp)
        if modid(name) not in FULL_MODS and not any(KEY.search(l.split("=", 1)[0]) for l in en.splitlines() if "=" in l):
            mid = re.search(r"\[(.+)\]$", name)
            if mid and mid[1] in NAME_MODS:
                NAMES.mkdir(parents=True, exist_ok=True)
                (NAMES / f"{name}.en.lang").write_text(en, encoding="utf-8")
                (NAMES / f"{name}.ja.lang").write_text(get(jap), encoding="utf-8")
            return None
        (SRC / f"{name}.en.lang").write_text(en, encoding="utf-8")
        (SRC / f"{name}.ja.lang").write_text(get(jap), encoding="utf-8")
        return name

    with ThreadPoolExecutor(8) as ex:
        got = [n for n in ex.map(one, sorted(pairs)) if n]
    print(f"{len(got)} mods:", ", ".join(got))


if __name__ == "__main__":
    main()
