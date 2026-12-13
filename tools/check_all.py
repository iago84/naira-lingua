"""Quality gate: validate corpus and lessons, report quality, then compile."""
from __future__ import annotations
import sys
from . import validate, validate_lessons, validate_alphabets, quality, translit_audit, build, language_registry

def run(repo_dir):
    if sys.platform=="win32" and hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8",errors="replace")
    corpus=f"{repo_dir}/corpus"
    code=(language_registry.run(repo_dir)|validate.run(corpus)|validate_lessons.run(corpus)|validate_alphabets.run(corpus))
    quality.run(corpus)
    translit_audit.run(corpus)
    if code==0:build.run(repo_dir)
    return code

if __name__=="__main__":sys.exit(run(sys.argv[1] if len(sys.argv)>1 else "."))
