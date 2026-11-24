# -*- coding: utf-8 -*-
"""研究キーを「研究ごと」(題名・副題・ページ) にまとめる。"""
import re
from common import is_research

# (キーの正規表現, 種類)。id は研究 ID、pg はページ番号
PATTERNS = [
    (re.compile(r"research[._]category\.(?P<id>.+)$", re.I), "cat"),
    (re.compile(r"research[._]name\.(?P<id>.+)$", re.I), "name"),
    (re.compile(r"research[._](?:text|desc)\.(?P<id>.+)$", re.I), "sub"),
    (re.compile(r"research[._]page\.(?P<id>.+?)(?:\.(?P<pg>\d+[a-z]?))?$", re.I), "page"),
    (re.compile(r"research[._]prefix(?:\.(?P<id>.+))?$", re.I), "skip"),
    (re.compile(r"^tm\.text\.(?P<id>.+?)\.(?P<pg>\d+)$"), "page"),
    (re.compile(r"^tb\.rec\.(?P<id>.+?)\.page\.(?P<pg>\d+)$"), "page"),
    (re.compile(r"^emt\.rsname\.(?P<id>.+)$"), "name"),
    (re.compile(r"^emt\.tag\.(?P<id>.+)$"), "sub"),
    (re.compile(r"^emt\.text\.(?P<id>.+?)(?:\.(?P<pg>\d+))?$"), "page"),
    (re.compile(r"^te\.name\.(?P<id>.+)$"), "name"),
    (re.compile(r"^te\.tag\.(?P<id>.+)$"), "sub"),
    (re.compile(r"^te\.text\.(?P<id>.+?)(?:\.(?P<pg>\d+))?$"), "page"),
    (re.compile(r"^botanichorizons\.(?P<id>BH_.+)\.body$"), "page"),
    (re.compile(r"^(?P<id>[A-Z][A-Za-z]+)\.(?P<pg>\d+)$"), "page"),          # Thaumic Boots / Insurgence
    (re.compile(r"^(?P<id>[A-Za-z]+?)(?P<pg>\d+)$"), "page"),                 # ThaumicHorizons
    (re.compile(r"^(?P<id>PreviousIntercepterLore|unintelligbleLaughter)$"), "page"),
]


def classify(key):
    for rx, kind in PATTERNS:
        m = rx.search(key)
        if m:
            d = m.groupdict()
            return kind, (d.get("id") or ""), d.get("pg") or ""
    return None


def group(mod, keys):
    """キーの並び (英語ファイルの順) から、研究のリストとタブ名を作る。
    戻り値: (cats=[キー...], entries=[{"id", "name", "sub", "pages":[キー...]}])"""
    cats, entries, by = [], [], {}
    for k in keys:
        if not is_research(mod, k):
            continue
        c = classify(k)
        if not c or c[0] == "skip":
            continue
        kind, rid, pg = c
        if kind == "cat":
            cats.append(k)
            continue
        norm = rid.lower()
        e = by.get(norm)
        if e is None:
            e = by[norm] = {"id": rid, "name": None, "sub": None, "pages": []}
            entries.append(e)
        if kind == "page":
            e["pages"].append(k)
        elif e[kind] is None:
            e[kind] = k
    return cats, entries
