"""Remove WordPress scripts that are dead on the static NO CHAOS copy.

Pre-cutover script review (what each did on WordPress -> decision):
- GiveWP (give.js, entitiesPublic, donationFormEmbed, donor dashboard,
  donation summary, sequoia template, give_global_vars ...): donation forms
  posting to admin-ajax. On the live site GiveWP is in TEST MODE with only
  the manual/offline gateways, so no real gift ever went through it. The
  copy's Donate page already says to email/call. -> remove scripts; the
  GiveWP-only pages redirect to /donate/.
- The ~48 classic wp.* Gutenberg packages (react, data, block-editor,
  components, api-fetch, moment ...) and their inline settings were loaded
  only for GiveWP's blocks. -> remove.
- WPForms settings: contact form posted to admin-ajax; already replaced by
  phone + email on Contact. -> remove.
Kept: jQuery, the navigation block's view module + import map (phone menu),
comment-reply, FFC footer/cookie scripts, JSON-LD, speculation rules.
Also deletes a WP Defender lockout page httrack saved as content.
"""
import pathlib, re, sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'public')
SRC_DEAD = re.compile(r'plugins/give/|plugins/gutenberg/build/scripts/|wp-includes/js/dist/|/js/dist/vendor/')
INLINE_DEAD = re.compile(r'wp\.i18n\.setLocaleData|wp\.apiFetch|WP_DATA_USER_|moment\.updateLocale|wp\.date\.setSettings|persistenceLayer|give_global_vars|giveDonorDashboardData|wpforms_settings|GiveDonationSummaryData|sequoiaTemplateOptions|giveApiSettings|give_scripts')
SCRIPT = re.compile(r'<script\b([^>]*)>(.*?)</script[^>]*>\s*', re.S | re.I)
GIVE_ONLY = ['donations/donation-form', 'donation-confirmation', 'donation-failed', 'donor-dashboard', 'give']

def keep(m):
    attrs, body = m.group(1), m.group(2)
    src = re.search(r'\bsrc=["\']([^"\']+)', attrs)
    if src:
        return '' if SRC_DEAD.search(src.group(1)) else m.group(0)
    if 'type="importmap"' in attrs or "type='importmap'" in attrs:
        return m.group(0)
    return '' if INLINE_DEAD.search(body) else m.group(0)

def redirect(rel):
    depth = rel.count('/')
    up = '../' * depth
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Donate | NO CHAOS INC.</title>'
            '<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=%sdonate/">'
            '<link rel="canonical" href="%sdonate/"></head><body><p>Moved to <a href="%sdonate/">Donate</a>.</p></body></html>\n' % (up, up, up))

n = 0
for f in root.rglob('*.html'):
    rel = f.relative_to(root).as_posix()
    s = f.read_text(encoding='utf-8', errors='surrogateescape')
    if 'wp-defender/assets/css/styles.css' in s and 'locked out' in s.lower():
        f.unlink(); n += 1; continue
    if rel.startswith('wp-content/'):
        continue
    if any(rel.startswith(p + '/') or rel.startswith(p + '.') or (p == 'give' and rel.startswith('give/')) for p in GIVE_ONLY):
        f.write_text(redirect(rel), encoding='utf-8'); n += 1; continue
    o = SCRIPT.sub(keep, s)
    if o != s:
        f.write_text(o, encoding='utf-8', errors='surrogateescape'); n += 1
print('changed', n)
