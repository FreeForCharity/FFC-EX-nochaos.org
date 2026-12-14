#!/usr/bin/env python3
"""Second-round fixes from the 2026-12-14 live side-by-side review (idempotent).

- GiveWP cannot run on GitHub Pages (its forms call wp-admin/admin-ajax.php,
  which answers 405), and on the live site it was in test mode anyway. Replace
  the GiveWP iframes and the donor receipt with the site's real contact route,
  the same way the dead contact form was replaced.
- The "Donate through PayPal" button pointed at "#" (also on the live site).
- Images hotlinked from hosts that no longer serve them (also broken on the
  live site): About Us icons from fk10.ejuwork.top, a Become Volunteers photo
  and an Our Volunteers pattern from *.oitemplates.org.

Run from the repo root: python3 scripts/nochaos-donate-fixes.py
"""
import re
import sys
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent.parent / 'public'
EMAIL = 'adwebb@nochaos.org'
TEL = 'tel:+18666626247'
PHONE = '866-662-6247'
SUBJECT = 'Donating%20to%20NO%20CHAOS%20INC.'


def note(text):
    return (
        '<div class="ffc-contact-instead" style="padding:16px;border:1px solid #ccc;'
        'border-radius:6px;margin:12px auto;max-width:640px">'
        f'<p style="margin:6px 0">{text}</p></div>'
    )


DONATE_NOTE = note(
    f'To give to NO CHAOS INC., email <a href="mailto:{EMAIL}?subject={SUBJECT}">{EMAIL}</a>'
    f' or call <a href="{TEL}">{PHONE}</a> and we will tell you how to donate.'
)
DASHBOARD_NOTE = note(
    f'For a record of your donations, email <a href="mailto:{EMAIL}">{EMAIL}</a>'
    f' or call <a href="{TEL}">{PHONE}</a>.'
)
RECEIPT_NOTE = note(
    f'Thank you for supporting NO CHAOS INC. For a receipt, email <a href="mailto:{EMAIL}">{EMAIL}</a>'
    f' or call <a href="{TEL}">{PHONE}</a>.'
)


def element_end(s, start):
    """Index just past the </div> that closes the <div> opening at `start`."""
    depth = 0
    for m in re.compile(r'<(/?)div\b[^>]*>', re.I).finditer(s, start):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    raise ValueError('unbalanced div')


def replace_div(s, opener_re, replacement):
    m = re.search(opener_re, s)
    if not m:
        return s, False
    end = element_end(s, m.start())
    return s[: m.start()] + replacement + s[end:], True


def svg_icon(kind):
    if kind == 'achievement':
        body = (
            "<path d='M20 8h24v14a12 12 0 0 1-24 0z' fill='%232da5ff'/>"
            "<path d='M20 12h-8a8 8 0 0 0 8 10M44 12h8a8 8 0 0 1-8 10' fill='none' stroke='%232da5ff' stroke-width='3'/>"
            "<rect x='29' y='34' width='6' height='10' fill='%232da5ff'/><rect x='20' y='44' width='24' height='6' rx='2' fill='%232da5ff'/>"
        )
    else:
        body = (
            "<circle cx='32' cy='32' r='24' fill='none' stroke='%232da5ff' stroke-width='5'/>"
            "<circle cx='32' cy='32' r='14' fill='none' stroke='%232da5ff' stroke-width='5'/>"
            "<circle cx='32' cy='32' r='5' fill='%232da5ff'/>"
        )
    return "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>" + body + '</svg>'


def fix(rel, fn):
    p = PUBLIC / rel
    s = p.read_text(encoding='utf-8')
    out = fn(s)
    if out != s:
        p.write_text(out, encoding='utf-8')
        print('fixed', rel)


def donate(s):
    s, _ = replace_div(s, r'<div class="give-embed-form-wrapper"', DONATE_NOTE)
    s = s.replace(
        'href="#" style="border-radius:50px;padding-top:16px;padding-right:0;padding-bottom:16px;padding-left:0">Donate through PayPal</a>',
        f'href="mailto:{EMAIL}?subject={SUBJECT}" style="border-radius:50px;padding-top:16px;padding-right:0;padding-bottom:16px;padding-left:0">Email us to donate</a>',
    )
    return s


def dashboard(s):
    s, _ = replace_div(s, r'<div style="position: relative; max-width: 100%;"><iframe\s+name="give-embed-donor-profile"', DASHBOARD_NOTE)
    return s


def receipt(s):
    s, _ = replace_div(s, r'<div id="give-receipt"', RECEIPT_NOTE)
    return s


def about(s):
    s = s.replace('https://fk10.ejuwork.top/wp-content/uploads/2023/08/achievement-2.png', svg_icon('achievement'))
    return s.replace('https://fk10.ejuwork.top/wp-content/uploads/2023/08/goal-1.png', svg_icon('goal'))


def become(s):
    return s.replace(
        'https://block22.oitemplates.org/wp-content/uploads/2023/06/cause24.jpg',
        '../wp-content/uploads/2023/10/group-people-volunteering-foodbank.jpg',
    )


def ours(s):
    return re.sub(r'<img\b[^>]*src="https://block20\.oitemplates\.org/[^"]*pattern-13\.png"[^>]*/?>', '', s)


fix('donate/index.html', donate)
fix('donations/donation-form/index.html', donate)
fix('donor-dashboard/index.html', dashboard)
fix('donation-confirmation/index.html', receipt)
fix('about-us/index.html', about)
fix('become-volunteers/index.html', become)
fix('our-volunteers/index.html', ours)

left = [
    str(f.relative_to(PUBLIC))
    for f in PUBLIC.rglob('index.html')
    if re.search(r'giveDonationFormInIframe|give-embed-donor-profile|id="give-receipt"|ejuwork|oitemplates', f.read_text(encoding='utf-8'))
]
if left:
    print('still present in:', left)
    sys.exit(1)
