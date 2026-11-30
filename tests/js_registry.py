"""Small parser for the legacy JS LANGS object used by descriptor tests."""
import re
from pathlib import Path


def read_lang_codes(path: Path) -> list[str]:
    source = path.read_text(encoding="utf-8")
    match = re.search(r"export const LANGS = \{(.*?)\n\};", source, re.S)
    if not match:
        raise AssertionError("LANGS registry not found")
    return re.findall(r"^\s{2}([a-z]{2,3}):\s*\{", match.group(1), re.M)
