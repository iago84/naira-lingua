"""Audit transliteration coverage; linguistic accuracy still requires human review."""
from __future__ import annotations
import argparse
from collections import Counter
from pathlib import Path
from . import common
from .translit import SCRIPT_BY_LANG
NON_LATIN={"ja","zh","hi","ur","ar"}
def audit_rows(rows,lang):
    issues=[]
    for i,row in enumerate(rows):
        term=str(row.get("term") or "").strip();reading=str(row.get("translit") or "").strip()
        if lang in NON_LATIN and term and not reading:issues.append((i,row,"missing-reading"))
        if lang in NON_LATIN and reading and term and reading.casefold()==term.casefold():issues.append((i,row,"same-as-source"))
        if lang in SCRIPT_BY_LANG and row.get("script")!=SCRIPT_BY_LANG[lang]:issues.append((i,row,"script-mismatch"))
        if lang in NON_LATIN and row.get("review") in {"auto_imported","needs_review"}:issues.append((i,row,"unverified-reading-needs-human-review"))
    return issues
def run(corpus_dir,show=5,strict=False):
    root=Path(corpus_dir)/"languages";counts=Counter();total=0
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        issues=audit_rows(common.read_jsonl(folder/"terms.jsonl"),folder.name);counts.update(x[2] for x in issues);total+=len(issues);print(f"{folder.name}: {len(issues)} avisos")
        for _,row,kind in issues[:show]:print(f"  {kind}: {row.get('concept')} -> {row.get('term')!r} / {row.get('translit')!r}")
    print(f"total: {total} avisos | {dict(counts)}");return 1 if strict and (counts["missing-reading"]+counts["script-mismatch"]+counts["same-as-source"]) else 0
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("corpus",nargs="?",default="corpus");p.add_argument("--show",type=int,default=5);p.add_argument("--strict",action="store_true");a=p.parse_args(argv);return run(a.corpus,a.show,a.strict)
if __name__=="__main__":raise SystemExit(main())
