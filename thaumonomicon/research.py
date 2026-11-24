# -*- coding: utf-8 -*-
"""研究キーを「研究ごと」(題名・副題・ページ) にまとめる。"""
import re
from difflib import SequenceMatcher
from common import is_research

# (キーの正規表現, 種類)。id は研究 ID、pg はページ番号
PATTERNS = [
    (re.compile(r"research[._]category\.(?P<id>.+)$", re.I), "cat"),
    (re.compile(r"research[._]name\.(?P<id>.+)$", re.I), "name"),
    (re.compile(r"research[._](?:text|desc)\.(?P<id>.+)$", re.I), "sub"),
    (re.compile(r"research[._]page\.(?P<id>.+?)(?:\.(?P<pg>\d+[a-z]?))?$", re.I), "page"),
    (re.compile(r"research[._]prefix(?:\.(?P<id>.+))?$", re.I), "skip"),
    (re.compile(r"^tm\.text\.(?P<id>.+?)\.(?P<pg>\d+)$"), "page"),
    (re.compile(r"^tm\.name\.(?P<id>.+)$"), "name"),
    (re.compile(r"^tm\.tag\.(?P<id>.+)$"), "sub"),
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
    """1 つの mod のキー (英語ファイルの順) を研究ごとにまとめる。
    戻り値: (cats=[キー...], entries=[{"mod", "id", "name", "sub", "pages":[キー...]}])"""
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
            e = by[norm] = {"mod": mod, "id": rid, "name": None, "sub": None, "pages": []}
            entries.append(e)
        if kind == "page":
            e["pages"].append(k)
        elif e[kind] is None:
            e[kind] = k
    return cats, entries


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _core(rid):
    """接頭辞 (GADOMANCY. / TB. / TB_ / TI_ など) を除いた ID。"""
    rid = rid.split(".", 1)[-1] if re.match(r"^[A-Za-z]+\.", rid) else rid
    return re.sub(r"^[A-Z]{2,3}_", "", rid)


def _subseq(a, b):
    it = iter(b)
    return all(c in it for c in a)


def group_all(mod_keys):
    """全 mod をまとめ、題名の無い (ページだけの) まとまりを題名のある研究に寄せる。
    ページのキーの ID が題名と違う (接頭辞・略記・枝番) mod や、別 mod がページを足している研究があるため。
    mod_keys: [(mod, [キー...])]。戻り値: ({mod: [タブ名キー]}, [研究])"""
    cats, entries = {}, []
    for mod, keys in mod_keys:
        c, es = group(mod, keys)
        cats[mod] = c
        entries += es
    named = [e for e in entries if e["name"]]
    alias = {}
    for e in named:
        for a in {e["id"].lower(), _core(e["id"]).lower(), _norm(e["id"]), _norm(_core(e["id"]))}:
            alias.setdefault((e["mod"], a), e)
            alias.setdefault((None, a), e)
    out = []
    for e in entries:
        if e["name"] or not e["pages"]:
            out.append(e)
            continue
        rid = e["id"]
        cands = []
        for r in (rid, _core(rid), rid.split(".")[0], re.sub(r"_?\d+$", "", rid)):
            cands += [r.lower(), _norm(r)]
        tgt = next((alias[(m, c)] for m in (e["mod"], None) for c in cands if (m, c) in alias), None)
        if tgt is None:
            # 略記 (advEntr → AdvancedEntropy, Core → TB_Core_Research など): 同じ mod の、ページの無い研究から
            n = _norm(_core(rid))
            pool = [x for x in named if x["mod"] == e["mod"] and not x["pages"] and n
                    and _norm(_core(x["id"]))[:1] == n[0] and _subseq(n, _norm(_core(x["id"])))]
            if pool:
                tgt = max(pool, key=lambda x: SequenceMatcher(None, n, _norm(_core(x["id"]))).ratio())
        if tgt is None:
            out.append(e)
        else:
            tgt["pages"].extend(e["pages"])
            tgt.setdefault("extra", []).append(e["mod"]) if e["mod"] != tgt["mod"] else None
    return cats, out
