#!/usr/bin/env python3
"""Drop the old WordPress plugins' credit comments. Idempotent.

Usage: nc-live-review.py <public-dir>
"""
import pathlib
import re
import sys

CREDIT = re.compile(r'[ \t]*<!--(?:(?!-->).)*(?:wpmudev\.com|wordpress\.org/plugins)(?:(?!-->).)*-->\n?',
                    re.S | re.I)
changed = 0
for page in pathlib.Path(sys.argv[1]).resolve().rglob('*.html'):
    text = page.read_text(encoding='utf-8', errors='surrogateescape')
    new = CREDIT.sub('', text)
    if new != text:
        page.write_text(new, encoding='utf-8', errors='surrogateescape')
        changed += 1
print(changed, 'pages changed')
