#!/usr/bin/env python3
"""Keep WordPress's sample page and posts out of search results. Idempotent.

Usage: nc-sample-pages.py <public-dir>

Also drops the empty "Comments" block and "Tags:" label the posts kept
after their comment forms went.
"""
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1]).resolve()
pages = [root / 'sample-page/index.html', root / 'category/uncategorized/index.html']
pages += sorted(root.glob('2023/10/15/lorem-*/index.html'))
for page in pages:
    text = page.read_text(encoding='utf-8', errors='surrogateescape')
    new = text.replace("content='max-image-preview:large'", "content='noindex, max-image-preview:large'", 1)
    new = re.sub(
        r'<section class="wp-block-template-part">\s*<div class="wp-block-group[^>]*>\s*'
        r'<div class="wp-block-comments">\s*(?:<h2 class="wp-block-heading">Comments</h2>)?\s*(?:<!-- #respond -->)?\s*'
        r'(?:</div>\s*){2}</section>',
        '',
        new,
    )
    new = re.sub(r'<p\b[^>]*>\s*Tags:\s*</p>', '', new)
    if new != text:
        page.write_text(new, encoding='utf-8', errors='surrogateescape')
        print('changed', page.relative_to(root))
