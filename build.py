#!/usr/bin/env python3
"""Build the published page from the file in this repo.

The page is one self-contained HTML file: it loads nothing from the network, so
the build writes it out with the version stamped in and checks that it still
loads nothing.

    python3 build.py            # -> dist/index.html
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def version():
    with open(os.path.join(ROOT, 'VERSION'), encoding='utf-8') as f:
        v = f.read().strip()
    if not re.fullmatch(r'\d+\.\d+\.\d+', v):
        sys.exit('VERSION is not x.y.z: %r' % v)
    return v


VERSION = version()

with open(os.path.join(ROOT, 'index.html'), encoding='utf-8') as f:
    page = f.read()

# the version goes in once, in the head, and once as a comment for the guard
if '<meta charset="utf-8">' not in page:
    sys.exit('index.html: no <meta charset> to hang the version on')
page = page.replace(
    '<meta charset="utf-8">',
    '<meta charset="utf-8">\n<meta name="app-version" content="%s">' % VERSION, 1)
page = '<!-- app-version: %s -->\n' % VERSION + page

if page.count('app-version') != 2:
    sys.exit('the version is not in the page exactly twice')
if re.search(r'<script[^>]+src=', page):
    sys.exit('the page loads a script from a file — it must stay self-contained')
for m in re.finditer(r'<link[^>]+href="([^"]+)"', page):
    if not m.group(1).startswith('data:'):
        sys.exit('the page links to an external file: %s' % m.group(1))

out = os.path.join(ROOT, 'dist')
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(page)
print('version %s · %d bytes -> dist/index.html' % (VERSION, len(page.encode('utf-8'))))
