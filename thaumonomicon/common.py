# -*- coding: utf-8 -*-
"""Thaumonomicon 和訳の共通処理。"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"          # 公式の英語 (<mod>.en.lang) と日本語 (<mod>.ja.lang)
NAMES = SRC / "names"       # 用語集だけに使う mod (研究ページなし)
EXTRA_SRC = SRC / "extra"   # GTNH-Translations に無く、mod の jar から取り出した英語 (<mod>.en.lang)
WIN = HERE / "work" / "in"  # AI 訳の元にした英語
WOUT = HERE / "work" / "out"  # AI 訳
DIST = HERE / "dist"        # ゲーム用 (config/txloader/forceload/<mod>/lang/ja_JP.lang)
FORCE_REL = Path("config", "txloader", "forceload")

# Thaumonomicon の研究 (題名・副題・本文・タブ名) のキー
KEY = re.compile(r"research[._](name|text|page|desc|category|prefix)", re.I)
JA_CHARS = re.compile(r"[ぁ-んァ-ヶ一-龠]")
# 研究ページを独自のキーで持つ mod (フォルダ名の [modid] → キーの形)
EXTRA = {
    "thaumichorizons": re.compile(r"^[A-Za-z]+\d+$"),
    "taintedmagic": re.compile(r"^tm\.(text|name|tag)\."),
    "thaumicbases": re.compile(r"^tb\.rec\."),
    "emt": re.compile(r"^emt\.(rsname|tag|text)\."),
    "thaumicboots": re.compile(r"^[A-Z][A-Za-z]+\.\d+$"),
    "thaumicinsurgence": re.compile(r"^([A-Z][A-Za-z]+\.\d+|PreviousIntercepterLore|unintelligbleLaughter)$"),
    "thaumicexploration": re.compile(r"^te\.(name|tag|text)\."),
    "botanichorizons": re.compile(r"^botanichorizons\.BH_.*\.body$"),
}
# Thaumonomicon とは別に、全項目 (アイテム名・実績など) を AI 訳する mod。閲覧ページには出さない
FULL_MODS = {"hardcoreenderexpansion"}


def modid(mod):
    """フォルダ名 'Hardcore Ender Expansion[hardcoreenderexpansion]' → 'hardcoreenderexpansion'。"""
    m = re.search(r"\[(.+)\]$", mod)
    return m[1] if m else ""


def is_research(mod, key):
    """Thaumonomicon に出る文のキーか。"""
    if KEY.search(key) or modid(mod) in FULL_MODS:
        return True
    x = EXTRA.get(modid(mod))
    return bool(x and x.search(key))


def parse(path):
    """lang を {キー: 値} で読む (値はファイルの表記のまま)。"""
    d = {}
    for line in Path(path).read_text(encoding="utf-8-sig", errors="replace").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v
    return d


def load_en(mod):
    """英語原文。GTNH-Translations の分に、jar から取り出した分 (EXTRA_SRC) を足す。"""
    en = parse(SRC / f"{mod}.en.lang")
    extra = EXTRA_SRC / f"{mod}.en.lang"
    if extra.exists():
        en.update(parse(extra))
    return en


def mods():
    """src にある mod のフォルダ名 (公式の txloader/load 下の名前と同じ)。"""
    return sorted(p.name[:-8] for p in SRC.glob("*.en.lang"))


def untranslated(en, ja, mod):
    """公式訳が無い、または英語のままの研究キー。"""
    out = {}
    for k, v in en.items():
        if not is_research(mod, k) or not v.strip():
            continue
        j = ja.get(k)
        if j is None or (j == v and not JA_CHARS.search(v) and re.search(r"[A-Za-z]{2}", v)):
            out[k] = v
    return out


def load_dir(d):
    """work/in または work/out の全ファイルを {mod: {キー: 値}} で読む。ファイル名は <mod>__NN.lang。"""
    res = {}
    for f in sorted(Path(d).glob("*.lang")):
        mod = f.name.rsplit("__", 1)[0]
        res.setdefault(mod, {}).update(parse(f))
    return res
