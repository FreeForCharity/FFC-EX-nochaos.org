#!/usr/bin/env python3
"""Put the contact form back on the No Chaos copy.

The WordPress form needed its server, so the copy showed an email line instead.
This is the same form with the same styles; it sends through the visitor's own
email app (public/ffc-mail-forms.js). Also takes the link to the WordPress
dashboard off the sample page. Idempotent.

Usage: python3 scripts/nc-restore-contact-form.py
"""
import pathlib
import re

EMAIL = 'adwebb@nochaos.org'
STAR = ' <span class="wpforms-required-label">*</span>'


def text(fid, name, label, css, extra='type="text"'):
    return f'<input {extra} id="wpforms-89-{fid}" class="{css}" name="{name}" data-ffc-label="{label}">'


FORM = f'''<div class="wpforms-container wpforms-container-full" id="wpforms-89"><form id="wpforms-form-89" class="wpforms-validate wpforms-form" method="post" action="mailto:{EMAIL}" enctype="text/plain" data-ffc-to="{EMAIL}" data-ffc-subject="Message from the website" data-ffc-thing="message">
<div class="wpforms-field-container">
<div class="wpforms-field wpforms-field-name"><span class="wpforms-field-label">Name{STAR}</span><div class="wpforms-field-row wpforms-field-large">
<div class="wpforms-field-row-block wpforms-first wpforms-one-half">{text('field_0', 'First name', 'First name', 'wpforms-field-name-first', 'type="text" required autocomplete="given-name"')}<label for="wpforms-89-field_0" class="wpforms-field-sublabel after">First</label></div>
<div class="wpforms-field-row-block wpforms-one-half">{text('field_0-last', 'Last name', 'Last name', 'wpforms-field-name-last', 'type="text" required autocomplete="family-name"')}<label for="wpforms-89-field_0-last" class="wpforms-field-sublabel after">Last</label></div>
</div></div>
<div class="wpforms-field wpforms-field-layout"><div class="wpforms-field-layout-columns wpforms-field-layout-preset-50-50">
<div class="wpforms-layout-column wpforms-layout-column-50"><div class="wpforms-field wpforms-field-email"><label class="wpforms-field-label" for="wpforms-89-field_1">Email{STAR}</label>{text('field_1', 'Email', 'Email', 'wpforms-field-medium', 'type="email" required autocomplete="email"')}</div></div>
<div class="wpforms-layout-column wpforms-layout-column-50"><div class="wpforms-field wpforms-field-text"><label class="wpforms-field-label" for="wpforms-89-field_4">Address</label>{text('field_4', 'Address', 'Address', 'wpforms-field-medium', 'type="text" autocomplete="street-address"')}</div></div>
</div></div>
<div class="wpforms-field wpforms-field-textarea"><label class="wpforms-field-label" for="wpforms-89-field_2">Comment or Message</label><textarea id="wpforms-89-field_2" class="wpforms-field-medium" name="Message" data-ffc-label="Message"></textarea></div>
</div>
<div class="wpforms-submit-container"><button type="submit" class="wpforms-submit">Submit</button></div>
</form></div>'''

page = pathlib.Path('public/contact-us/index.html')
s = page.read_bytes().decode('utf-8', 'surrogateescape')
if 'id="wpforms-form-89"' not in s:
    s, n = re.subn(r'<div class="ffc-contact-instead".*?</div>', lambda _: FORM, s, count=1, flags=re.S)
    assert n == 1, 'contact block not found'
    s = s.replace('</body>', '<script defer src="../ffc-mail-forms.js"></script></body>', 1)
    page.write_bytes(s.encode('utf-8', 'surrogateescape'))

sample = pathlib.Path('public/sample-page/index.html')
s = sample.read_bytes().decode('utf-8', 'surrogateescape')
sample.write_bytes(s.replace('<a href="../wp-admin/index.html">your dashboard</a>', 'your dashboard').encode('utf-8', 'surrogateescape'))
