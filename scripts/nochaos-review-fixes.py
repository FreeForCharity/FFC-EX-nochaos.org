#!/usr/bin/env python3
"""No Chaos copy fixes (review 2026-12-14). Idempotent. Usage: ncfix.py <public-dir>"""
import pathlib, re, sys
DOMAIN = 'https://nochaos.org'
root = pathlib.Path(sys.argv[1]).resolve()
counts = {}
def bump(k, n=1): counts[k] = counts.get(k, 0) + n
for p in root.rglob('*.html'):
    rel = p.relative_to(root)
    if rel.parts[0] in ('_next', '_ffc-assets'):
        continue
    s = p.read_text(encoding='utf-8', errors='surrogateescape'); o = s
    depth = len(rel.parts) - 1
    prefix = '../' * depth or './'
    # 1. 702 apiFetch stub mangled by the mirror
    n = s.count('new URL(p%2cwindow.location.html)')
    s = s.replace('new URL(p%2cwindow.location.html)', 'new URL(p,window.location.href)'); bump('stub', n)
    # 2. importmap root paths -> page-relative (preview base path)
    def im(m):
        body = re.sub(r'"/(wp-content|wp-includes)/', lambda x: '"' + prefix + x.group(1) + '/', m.group(2))
        return m.group(1) + body + m.group(3)
    s2 = re.sub(r'(<script[^>]*type="importmap"[^>]*>)(.*?)(</script>)', im, s, flags=re.S)
    if s2 != s: bump('importmap'); s = s2
    # 3. footer email: readable on the dark footer
    s2 = s.replace('<a href="mailto:adwebb@nochaos.org">', '<a href="mailto:adwebb@nochaos.org" style="color:inherit">')
    if s2 != s: bump('email'); s = s2
    # 4. FFC footer matches the site's black footer
    s2 = re.sub(r'<footer id="ffc-standard-footer" style="(?![^"]*background:#000)', '<footer id="ffc-standard-footer" style="background:#000;color:#fff;', s)
    if s2 != s: bump('ffcfooter'); s = s2
    css = '<style id="ffc-nc-footer">#ffc-standard-footer{background:#000!important;color:#fff!important}</style>'
    if 'id="ffc-nc-footer"' not in s and '</head>' in s:
        s = s.replace('</head>', css + '</head>', 1); bump('footercss')
    bad = 'url(%26apos%3bhttps_/nochaos.org/wp-content/uploads/2023/11/school-children-dressed-uniform-have-fun-play-schoolyard.html)'
    if bad in s:
        s = s.replace(bad, "url('" + prefix + "wp-content/uploads/2023/11/school-children-dressed-uniform-have-fun-play-schoolyard.png')"); bump('statsbg')
    # 5. phone link (broken on live too)
    s2 = re.sub(r'href="http://tel;716-800-1541/?"', 'href="tel:+18666626247"', s)
    if s2 != s: bump('tel'); s = s2
    # 6. canonical + JSON-LD absolute on the real domain
    page = '/' + '/'.join(rel.parts[:-1]) + ('/' if depth else '')
    if rel.name != 'index.html':
        page = '/' + str(rel)
    s2 = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="%s%s"' % (DOMAIN, page), s)
    if s2 != s: bump('canonical'); s = s2
    def ld(m):
        b = m.group(2)
        b = re.sub(r'"(url|@id)":"(\\/|/)', lambda x: '"%s":"%s/' % (x.group(1), DOMAIN.replace('/', '\\/')), b)
        return m.group(1) + b + m.group(3)
    s2 = re.sub(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)', ld, s, flags=re.S)
    if s2 != s: bump('jsonld'); s = s2
    if s != o:
        p.write_text(s, encoding='utf-8', errors='surrogateescape'); bump('files')
print(counts)
