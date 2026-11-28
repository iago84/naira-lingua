"""Generate Japanese Hepburn rōmaji and Mandarin tone-marked Hanyu Pinyin."""
from __future__ import annotations
import sys
from pathlib import Path
from . import common
SCRIPT_BY_LANG={"es":"latin","en":"latin","fr":"latin","it":"latin","pt":"latin","de":"latin","gl":"latin","sw":"latin","hi":"devanagari","ur":"arabic","ar":"arabic","ja":"japanese","zh":"han"}
GENERATED=("ja","zh")
JA_OVERRIDES={"こんにちは":"konnichiwa","こんばんは":"konbanwa","ありがとう":"arigatō","ありがとうございます":"arigatō gozaimasu","さようなら":"sayōnara"}
_ja=None
_zh=None
def romaji(term):
    if term in JA_OVERRIDES:return JA_OVERRIDES[term]
    global _ja
    if _ja is None:
        import pykakasi
        _ja=pykakasi.kakasi()
    return " ".join(x.get("hepburn","").strip() for x in _ja.convert(term) if x.get("hepburn","").strip())
def pinyin(term):
    global _zh
    if _zh is None:
        from pypinyin import Style,lazy_pinyin
        _zh=(lazy_pinyin,Style.TONE)
    lazy,style=_zh
    return " ".join(lazy(term,style=style))
def transliterate(term,lang):return romaji(term) if lang=="ja" else pinyin(term) if lang=="zh" else ""
def apply_lang(rows,lang):
    changed,out=0,[]
    for original in rows:
        row=dict(original);script=SCRIPT_BY_LANG.get(lang)
        if script and row.get("script")!=script:row["script"]=script
        if lang in GENERATED:
            value=transliterate(str(row.get("term") or ""),lang)
            if value and row.get("translit")!=value:row["translit"]=value
        if row!=original:changed+=1
        out.append(row)
    return out,changed
def run(repo_dir,apply=False,langs=None):
    root=Path(repo_dir)/"corpus"/"languages";langs=langs or sorted(p.name for p in root.iterdir() if p.is_dir());total=0
    for lg in langs:
        path=root/lg/"terms.jsonl";rows=common.read_jsonl(path)
        if not rows:continue
        out,n=apply_lang(rows,lg);total+=n;print(f"{lg}: {n} filas ({'escrito' if apply else 'en seco'})")
        if apply and n:common.write_jsonl(path,out)
    print(f"total: {total} filas {'escritas' if apply else 'por escribir'}");return 0
def main(argv=None):
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("repo",nargs="?",default=".");p.add_argument("--apply",action="store_true");p.add_argument("--langs",default="");a=p.parse_args(argv);langs=[x.strip() for x in a.langs.split(",") if x.strip()] or None;return run(a.repo,a.apply,langs)
if __name__=="__main__":sys.exit(main())
