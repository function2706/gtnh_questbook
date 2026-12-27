# -*- coding: utf-8 -*-
"""Thaumonomicon の閲覧ページ (../GTNH_Thaumonomicon_ja.html) とデータ (../thaumdata.js) を作る。
- 本文: 公式訳 → 無ければ AI 訳 → 無ければ英語
- 前提・後続・歪み・タブ・位置: TC4Tweaks の NEI データダンプ tc4research.csv があれば使う
  (ゲーム内 NEI の Options → Tools → Data Dumps → 「tc4research」。出力された .minecraft/dumps/tc4research.csv を
   thaumonomicon/src/ か ../src/dumps/ に置く)
使い方: python build.py (AI 訳の採否を決めてから呼ばれる)"""
import csv, json, re, sys
from datetime import date
from common import HERE, SRC, JA_CHARS, FULL_MODS, parse, mods, modid
from research import group_all, _core, _norm

ROOT = HERE.parent
OUT_HTML = ROOT / "GTNH_Thaumonomicon_ja.html"
OUT_DATA = ROOT / "thaumdata.js"
TEMPLATE = HERE / "thaum_template.html"
DUMP_DIRS = [HERE / "src", ROOT / "src" / "dumps"]  # ファイル名は tc4research を含む .csv (NEI の版で多少違っても拾う)


def mod_label(m):
    """フォルダ名 'GT_ New Horizons[dreamcraft]' → 'GT: New Horizons'。"""
    return re.sub(r"\[.*\]$", "", m).replace("_ ", ": ").strip()


def load_dump():
    for p in [f for d in DUMP_DIRS if d.is_dir() for f in sorted(d.glob("*tc4research*.csv"))]:
        if p.exists():
            with open(p, encoding="utf-8-sig", newline="") as f:
                return list(csv.DictReader(f)), p
    return None, None


def main(ai):
    sys.stdout.reconfigure(encoding="utf-8")
    ms = [m for m in mods() if modid(m) not in FULL_MODS]  # 研究書の無い mod は閲覧ページに出さない
    ens = {m: parse(SRC / f"{m}.en.lang") for m in ms}
    jas = {m: parse(SRC / f"{m}.ja.lang") for m in ms}

    def val(m, k):
        """(日本語, 英語, 状態 0=未訳 1=公式 2=AI)。"""
        if not k:
            return None
        en = ens[m].get(k, "")
        ja = jas[m].get(k)
        if k in ai.get(m, {}):
            return [ai[m][k], en, 2]
        if ja is not None and (ja != en or JA_CHARS.search(ja) or not re.search(r"[A-Za-z]{3}", en)):
            return [ja, en, 1]
        return [en, en, 0]

    cats, entries = group_all([(m, list(ens[m])) for m in ms])
    # タブ名: research_category.<KEY>
    catname = {}
    for m, keys in cats.items():
        for k in keys:
            cid = re.sub(r".*research[._]category\.", "", k, flags=re.I)
            catname.setdefault(cid, val(m, k))

    out = []
    for e in entries:
        f = [val(e["mod"], e["name"]), val(e["mod"], e["sub"])] + [val(e["mod"], k) for k in e["pages"]]
        f = [x for x in f if x]
        st = [x[2] for x in f]
        t = 0 if 0 in st and any(x[2] == 0 and len(x[1].split()) >= 2 for x in f) else 2 if 2 in st else 1
        r = {"k": e["id"], "m": mod_label(e["mod"]), "t": t,
             "n": val(e["mod"], e["name"])[:2] if e["name"] else None,
             "s": val(e["mod"], e["sub"])[:2] if e["sub"] else None,
             "p": [val(e["mod"], k)[:2] for k in e["pages"]]}
        if e.get("extra"):
            r["xm"] = sorted({mod_label(x) for x in e["extra"]})
        out.append(r)

    # ダンプがあれば、研究キーで突き合わせて前提・歪みなどを付ける
    rows, dump_path = load_dump()
    tabs = []
    if rows:
        idx = {}
        for i, r in enumerate(out):
            for a in (r["k"].lower(), _core(r["k"]).lower(), _norm(r["k"])):
                idx.setdefault(a, i)
        seen = set()
        for row in rows:
            key = (row.get("Key") or "").strip()
            if not key:
                continue
            i = next((idx[a] for a in (key.lower(), _core(key).lower(), _norm(key)) if a in idx), None)
            if i is None or i in seen:
                # 文の無い研究 (ページを持たない仮想研究など) も一覧には出す
                out.append({"k": key, "m": "", "t": 1, "n": [row.get("Name", key)] * 2, "s": None, "p": []})
                i = len(out) - 1
            seen.add(i)
            r = out[i]
            r["key"] = key
            r["c"] = row.get("Category", "")
            sp = lambda s: [x for x in (s or "").split(";") if x]
            r["par"], r["ph"], r["sib"] = sp(row.get("Parents")), sp(row.get("ParentsHidden")), sp(row.get("Siblings"))
            pw, sw = int(row.get("PermWarp") or 0), int(row.get("StickyWarp") or 0)
            if pw or sw:
                r["w"] = [pw, sw]
            r["asp"] = row.get("Tag", "")
            trig = [x for x in (row.get("ItemTrigger"), row.get("EntityTrigger"), row.get("AspectTrigger")) if x]
            if trig:
                r["trig"] = trig
            try:
                r["xy"] = [int(row.get("DisplayColumn")), int(row.get("DisplayRow"))]
            except (TypeError, ValueError):
                pass
        order = []
        for row in rows:
            c = row.get("Category", "")
            if c and c not in order:
                order.append(c)
        tabs = [{"id": c, "n": (catname.get(c) or [c, c])[:2]} for c in order]
        print(f"dump: {dump_path} rows={len(rows)} tabs={len(tabs)} matched={len(seen)}")
    else:
        print("dump: なし (tc4research.csv を置くと前提・後続・歪み・タブが付きます)")

    data = {"entries": out, "tabs": tabs, "mods": sorted({r["m"] for r in out if r["m"]}),
            "built": date.today().isoformat()}
    OUT_DATA.write_text("window.TDATA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
                        encoding="utf-8")
    OUT_HTML.write_text(TEMPLATE.read_text(encoding="utf-8"), encoding="utf-8")
    cnt = [sum(1 for r in out if r["t"] == t) for t in (0, 1, 2)]
    print(f"html: research={len(out)} untranslated={cnt[0]} official={cnt[1]} ai={cnt[2]} -> {OUT_HTML}")


if __name__ == "__main__":
    from build import ai_map
    main(ai_map()[0])
