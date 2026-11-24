"""同期後の少量の未訳を work/in/zz_upd<日付>.lang に抜き出す。使い方: python work/extract_untranslated_upd.py 20261124"""
import sys, re
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import build_questbook_html as b
tag = sys.argv[1]
ja, _ = b.parse(b.read_text(str(HERE / "src/ja_JP.lang")))
en, _ = b.parse(b.read_text(str(HERE / "src/en_US.lang")))
ai, src = {}, {}
for f in sorted((HERE / "work/out").glob("*.lang")):
    ai.update(b.parse(f.read_text(encoding="utf-8-sig"))[0])
for f in sorted((HERE / "work/in").glob("*.lang")):
    src.update(b.parse(f.read_text(encoding="utf-8-sig"))[0])
# 生の行 (エスケープそのまま) を en_US から取る
raw = {}
for line in (HERE / "src/en_US.lang").read_text(encoding="utf-8-sig").splitlines():
    m = re.match(r"betterquesting\.(quest|questline)\.([^.]+)\.(name|desc)=", line)
    if m: raw[(m[1], m[2], m[3])] = line
out = []
for k, v in en.items():
    if not v.strip() or ja.get(k) != v: continue
    if k in ai and not (k in src and src[k] != v): continue
    if k in raw: out.append(raw[k])
(HERE / f"work/in/zz_upd{tag}.lang").write_text("\n".join(out) + "\n", encoding="utf-8")
print(len(out), "lines")
