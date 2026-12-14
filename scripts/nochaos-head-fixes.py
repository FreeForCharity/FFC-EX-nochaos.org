#!/usr/bin/env python3
"""Add the head tags the FFC post-deploy smoke check expects (idempotent).

The Next layout adds CSP, referrer, theme-color, manifest, Open Graph and
Twitter tags to template pages; the cloned WordPress pages had none, so every
Pages deploy failed its smoke check. The CSP is permissive enough for the
theme's inline scripts (same policy as the My Missions copy).

Also renames the FFC footer's "Cookie settings" link to "Cookie Preferences"
and adds the "Do Not Sell or Share My Personal Information" opt-out link,
which the privacy and cookie policies tell readers to find in the footer
(same change as the My Missions copy).

Run: python3 scripts/nochaos-head-fixes.py public
"""
import html
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'public')
MARK = 'data-ffc-head-meta'
CSP = (
    "default-src 'self' https: data: blob: 'unsafe-inline'; "
    "script-src 'self' https: 'unsafe-inline'; object-src 'none'; base-uri 'self'; "
    "form-action 'self' https:"
)


def tags(rel, title, desc):
    t = html.escape(title, quote=True)
    d = html.escape(desc, quote=True)
    return (
        f'<meta http-equiv="Content-Security-Policy" content="{CSP}" {MARK}>'
        '<meta name="referrer" content="strict-origin-when-cross-origin">'
        '<meta name="theme-color" content="#ffffff">'
        f'<link rel="manifest" href="{rel}manifest.webmanifest">'
        f'<meta property="og:title" content="{t}">'
        '<meta property="og:type" content="website">'
        '<meta property="og:site_name" content="NO CHAOS INC.">'
        + (f'<meta property="og:description" content="{d}">' if d else '')
        + '<meta name="twitter:card" content="summary">'
        f'<meta name="twitter:title" content="{t}">'
    )


LINK_STYLE = 'style="color:inherit;text-decoration:underline"'
OLD_SETTINGS = f'<a href="#" id="ffc-cookie-settings" {LINK_STYLE}>Cookie settings</a>'
NEW_SETTINGS = (
    f'<a href="#" id="ffc-cookie-settings" {LINK_STYLE}>Cookie Preferences</a> | '
    f'<a href="#" id="ffc-do-not-sell" {LINK_STYLE}>Do Not Sell or Share My Personal Information</a>'
)
OLD_JS = 'if(s)s.addEventListener("click",function(e){e.preventDefault();n.hidden=false;});'
NEW_JS = OLD_JS + (
    'var d=document.getElementById("ffc-do-not-sell");'
    'if(d)d.addEventListener("click",function(e){e.preventDefault();set(false);'
    'd.textContent="You have opted out of sale and sharing";});'
)

changed = 0
for p in sorted(root.rglob('*.html')):
    rel_parts = p.relative_to(root).parts
    if rel_parts[0] in ('wp-content', 'wp-includes', 'fonts.googleapis.com', 'fonts.gstatic.com', '_ffc-assets'):
        continue
    s = p.read_text(encoding='utf-8')
    if 'ffc-do-not-sell' not in s and OLD_SETTINGS in s and OLD_JS in s:
        s2 = s.replace(OLD_SETTINGS, NEW_SETTINGS).replace(OLD_JS, NEW_JS)
        p.write_text(s2, encoding='utf-8', newline='')
        changed += 1
        s = s2
    if MARK in s or 'wp-theme-twentytwentythree' not in s:
        continue
    head = s[: s.find('</head>')]
    m = re.search(r'<title>(.*?)</title>', head, re.S)
    title = html.unescape(m.group(1).strip()) if m else 'NO CHAOS INC.'
    m = re.search(r'<meta name="description" content="([^"]*)"', head)
    desc = html.unescape(m.group(1)) if m else ''
    depth = len(rel_parts) - 1
    rel = '../' * depth if depth else './'
    out, n = re.subn(r'(<meta charset=[^>]*>)', lambda mm: mm.group(1) + tags(rel, title, desc), s, count=1)
    if n:
        p.write_text(out, encoding='utf-8', newline='')
        changed += 1
print(f'[nochaos-head-fixes] {changed} file(s) changed')
