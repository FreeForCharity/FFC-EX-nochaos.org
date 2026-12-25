#!/usr/bin/env python3
"""Lay out the header, buttons and policy pages, mostly for phones. Idempotent.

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
}
@media (min-width:782px) and (max-width:1099px){
header.wp-block-template-part .wp-block-columns:has(.wp-block-site-logo)>.wp-block-column:first-child{flex:0 0 114px!important}
header.wp-block-template-part .wp-block-columns:has(.wp-block-site-logo)>.wp-block-column:last-child{flex:1 1 0!important;min-width:0}
header.wp-block-template-part .wp-block-navigation__container{column-gap:14px!important}
.page-id-78 main>.entry-content>.wp-block-columns>.wp-block-column{align-self:stretch!important}
.page-id-78 main>.entry-content>.wp-block-columns>.wp-block-column>.wp-block-group{height:100%;box-sizing:border-box;padding-left:12px!important;padding-right:12px!important}
.page-id-78 main a[href^="mailto:"]{white-space:nowrap}
}
#ffc-standard-footer nav a{display:inline-block;white-space:nowrap}
a.nc-tel{color:inherit;text-decoration:none;white-space:nowrap}
#ffc-policy-content h1{font-size:clamp(1.6rem,5vw,2.2rem);line-height:1.25;overflow-wrap:break-word}
#ffc-policy-content h2{font-size:1.4rem;line-height:1.3;margin:1.6em 0 .6em}
#ffc-policy-content h3{font-size:1.15rem;line-height:1.35;margin:1.3em 0 .5em}
#ffc-policy-content li>h2{margin:0}"""
STYLE = '<style id="ffc-nc-phone">' + CSS.replace('\n', '') + '</style>'

def TEL(m):
    return '<a class="nc-tel" href="tel:+18666626247">' + m.group(0) + '</a>'


root = pathlib.Path(sys.argv[1]).resolve()
changed = 0
for page in root.rglob('*.html'):
    text = page.read_text(encoding='utf-8', errors='surrogateescape')
    if 'id="ffc-nc-footer"' not in text or '</head>' not in text:
        continue
    new = re.sub(r'<style id="ffc-nc-phone">.*?</style>', '', text, flags=re.S)
    new = new.replace('</head>', STYLE + '</head>', 1)
    # Plain-text phone numbers cannot be tapped, and break across two lines.
    head, body = new.split('<body', 1)
    body = re.sub(r'(?<!">)<strong>866-662-6247</strong>|(?<=at )866-662-6247', TEL, body)
    body = re.sub(r'(?<=at )(<a class="nc-tel"[^>]*>[^<]*</a>) Our', r'\1. Our', body)
    new = head + '<body' + body
    if new != text:
        page.write_text(new, encoding='utf-8', errors='surrogateescape')
        changed += 1
print(changed, 'pages changed')
