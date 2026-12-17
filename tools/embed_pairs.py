#!/usr/bin/env python3
"""Copy compat/pairs.json into compat/preternix_compat.mjs and compat/preternix_compat.py
(between the BEGIN PAIRS / END PAIRS markers). Run after every pairs.json change:

    python3 tools/build_data.py && python3 tools/embed_pairs.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent / "compat"
pairs = json.loads((ROOT / "pairs.json").read_text(encoding="utf-8"))
compact = json.dumps(pairs, ensure_ascii=False, separators=(",", ":"))
assert "'''" not in compact, "pairs.json must not contain triple quotes"

targets = {
    "preternix_compat.mjs": ("// BEGIN PAIRS\n", "// END PAIRS", f"export const PAIRS = {compact};\n"),
    "preternix_compat.py": ("# BEGIN PAIRS\n", "# END PAIRS", f"PAIRS = json.loads(r'''{compact}''')\n"),
}
for name, (begin, end, body) in targets.items():
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.S)
    if not pattern.search(text):
        raise SystemExit(f"{name}: markers not found")
    path.write_text(pattern.sub(lambda _: begin + body + end, text, count=1), encoding="utf-8")
    print(f"{name}: embedded {len(pairs['pairs'])} pairs")
