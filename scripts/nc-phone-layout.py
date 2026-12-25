#!/usr/bin/env python3
"""Lay out the header and buttons for phones and small tablets. Idempotent.

Usage: nc-phone-layout.py <public-dir>

WordPress gave some buttons a quarter of the screen, so "Contact Us" broke
into one or two letters a line, and stacked the menu button under a large logo.
"""
import pathlib
import re
import sys

CSS = """@media (max-width:781px){
.wp-block-buttons>.wp-block-button.has-custom-width{width:auto!important;max-width:100%}
.wp-block-buttons>.wp-block-button .wp-block-button__link{width:max-content!important;max-width:100%;height:auto;padding:12px 28px!important;overflow-wrap:break-word;line-height:1.4}
header.wp-block-template-part .wp-block-columns:has(.wp-block-site-logo){flex-wrap:nowrap!important;align-items:center!important}
header.wp-block-template-part .wp-block-columns:has(.wp-block-site-logo)>.wp-block-column{flex:1 1 0!important;min-width:0}
header.wp-block-template-part .wp-block-columns:has(.wp-block-site-logo)>.wp-block-column:first-child{flex:0 0 84px!important}
header.wp-block-template-part .wp-block-group:has(>.wp-block-columns .wp-block-site-logo){padding:10px 20px!important}
header.wp-block-template-part .wp-block-site-logo img{width:72px;height:72px}
header.wp-block-template-part .wp-block-navigation__responsive-container-open{padding:10px;margin-right:-10px}
header.wp-block-template-part .wp-block-navigation__container{row-gap:8px!important}
main>.entry-content:has(>.alignfull:first-child){margin-top:0!important}
main .wp-block-column>.wp-block-image.alignright{float:none;margin-left:0!important;margin-right:0!important}
main .wp-block-column>.wp-block-image.alignright img{width:100%}
main p,main li{overflow-wrap:break-word}
main li>h2{font-size:1.5rem}
#ffc-standard-footer nav a{display:inline-block;white-space:nowrap}
}"""
STYLE = '<style id="ffc-nc-phone">' + CSS.replace('\n', '') + '</style>'

root = pathlib.Path(sys.argv[1]).resolve()
changed = 0
for page in root.rglob('*.html'):
    text = page.read_text(encoding='utf-8', errors='surrogateescape')
    if 'id="ffc-nc-footer"' not in text or '</head>' not in text:
        continue
    new = re.sub(r'<style id="ffc-nc-phone">.*?</style>', '', text, flags=re.S)
    new = new.replace('</head>', STYLE + '</head>', 1)
    if new != text:
        page.write_text(new, encoding='utf-8', errors='surrogateescape')
        changed += 1
print(changed, 'pages changed')
