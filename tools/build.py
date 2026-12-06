#!/usr/bin/env python3
"""Build The Elements 3D.

  python3 tools/build.py            -> docs/  (installable web app for GitHub Pages)
                                       dist/The Elements 3D.html  (offline single file)
                                       dist/artifact/original.html  (second page for the claude.ai artifact)

src/app.html is the showcase page and src/original.html the original version, which the
showcase page opens on top of itself (sharing its audio) when you press ORIGINAL. Both
load Three.js from a CDN and fonts from Google Fonts, as the claude.ai artifact needs;
this script swaps both for local copies and adds the app manifest, icons and service worker.
"""
import base64, hashlib, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, VENDOR, ICONS = ROOT / 'src', ROOT / 'vendor', ROOT / 'icons'
DOCS, DIST = ROOT / 'docs', ROOT / 'dist'

NAME, SHORT = 'The Elements 3D', 'Elements'
DESC = ("Tom Lehrer's The Elements as a 3D periodic table: each element lights up, "
        "builds its atom and shows its real light as it is sung.")
BG = '#04060b'
WEIGHTS = (400, 500, 600, 700, 800)
CDN = re.compile(r'<script src="https://cdn\.jsdelivr\.net/npm/three@0\.147\.0/([^"]+)"></script>')
FONT_LINKS = re.compile(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\s*<link rel="stylesheet" href="https://fonts\.googleapis\.com/[^"]+">\s*')


def split_page(html):
    title = re.search(r'<title>(.*?)</title>', html).group(0)
    body = html.replace(title, '', 1)
    body = re.sub(r'<meta name="claude:viewport-fit-sides"[^>]*>\s*', '', body)
    return title, body


MONO = (400, 500, 700)


def font_css(url_for):
    faces = [('Figtree', w, f'figtree-latin-{w}-normal.woff2') for w in WEIGHTS]
    faces += [('JetBrains Mono', w, f'jetbrains-mono-latin-{w}-normal.woff2') for w in MONO]
    return '<style>' + ''.join(
        f'@font-face{{font-family:"{fam}";font-style:normal;font-weight:{w};font-display:swap;'
        f'src:url({url_for(f)}) format("woff2")}}' for fam, w, f in faces) + '</style>\n'


PAGES = ('app.html', 'original.html')


def build_pwa():
    if DOCS.exists():
        shutil.rmtree(DOCS)
    (DOCS / 'lib').mkdir(parents=True)
    for page in PAGES:
        for m in CDN.finditer((SRC / page).read_text(encoding='utf-8')):
            dst = DOCS / 'lib' / 'three' / m.group(1)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(VENDOR / 'three' / m.group(1), dst)
    shutil.copy(VENDOR / 'three' / 'LICENSE', DOCS / 'lib' / 'three' / 'LICENSE')
    shutil.copytree(VENDOR / 'fonts', DOCS / 'fonts')
    shutil.copytree(ICONS, DOCS / 'icons', ignore=shutil.ignore_patterns('*.svg'))
    shutil.copy(ICONS / 'icon.svg', DOCS / 'icons' / 'icon.svg')
    for f in ('elements.json', 'cues.json', 'the-elements.mp3'):
        shutil.copy(SRC / f, DOCS / f)
    if (ROOT / 'screenshots').exists():
        shutil.copytree(ROOT / 'screenshots', DOCS / 'screenshots')

    for page, out, manifest in (('app.html', 'index.html', True), ('original.html', 'original.html', False)):
        title, body = split_page((SRC / page).read_text(encoding='utf-8'))
        body = FONT_LINKS.sub('', body)
        body = CDN.sub(lambda m: f'<script src="lib/three/{m.group(1)}"></script>', body)
        (DOCS / out).write_text(pwa_head(title, manifest) + body.strip() + '\n</body>\n</html>\n', encoding='utf-8')
    write_manifest_and_sw()


def pwa_head(title, manifest):
    link = '<link rel="manifest" href="manifest.webmanifest">\n' if manifest else ''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{title}
<meta name="description" content="{DESC}">
<meta name="theme-color" content="{BG}">
<meta name="color-scheme" content="dark">
{link}<link rel="icon" href="icons/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="icons/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="{SHORT}">
<link rel="preload" href="fonts/figtree-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/jetbrains-mono-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
{font_css(lambda f: "fonts/" + f)}<style>html,body{{margin:0;height:100%;background:{BG}}}</style>
</head>
<body>
'''


def write_manifest_and_sw():
    shots = []
    if (DOCS / 'screenshots' / 'wide.jpg').exists():
        shots.append({'src': 'screenshots/wide.jpg', 'sizes': '1600x900', 'type': 'image/jpeg', 'form_factor': 'wide',
                      'label': 'Praseodymium mid-song: its atom, glowing tile and real emission lines'})
    if (DOCS / 'screenshots' / 'narrow.jpg').exists():
        shots.append({'src': 'screenshots/narrow.jpg', 'sizes': '780x1688', 'type': 'image/jpeg', 'form_factor': 'narrow',
                      'label': 'The song on a phone'})
    manifest = {
        'id': './', 'name': NAME, 'short_name': SHORT, 'description': DESC,
        'start_url': './', 'scope': './', 'display': 'standalone', 'orientation': 'any',
        'background_color': BG, 'theme_color': BG, 'lang': 'en', 'dir': 'ltr',
        'categories': ['education', 'music', 'entertainment'],
        'icons': [
            {'src': 'icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
            {'src': 'icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
            {'src': 'icons/maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
            {'src': 'icons/icon.svg', 'sizes': 'any', 'type': 'image/svg+xml', 'purpose': 'any'},
        ],
        'shortcuts': [{'name': 'Explore the table', 'short_name': 'Explore', 'url': './#explore',
                       'icons': [{'src': 'icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}]}],
        'screenshots': shots,
    }
    (DOCS / 'manifest.webmanifest').write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding='utf-8')

    files = sorted(p.relative_to(DOCS).as_posix() for p in DOCS.rglob('*')
                   if p.is_file() and p.name not in ('LICENSE',) and not p.name.endswith('.txt'))
    digest = hashlib.sha256()
    for f in files:
        digest.update(f.encode()); digest.update((DOCS / f).read_bytes())
    version = digest.hexdigest()[:10]
    precache = ['./'] + [f for f in files if f != 'index.html'] + ['index.html']
    sw = f'''/* The Elements 3D service worker. Generated by tools/build.py: do not edit by hand. */
const CACHE = 'elements3d-{version}';
const ASSETS = {json.dumps(precache, indent=0)};
self.addEventListener('install', e => {{
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting()));
}});
self.addEventListener('activate', e => {{
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith('elements3d-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
}});
self.addEventListener('fetch', e => {{
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  if (req.headers.has('range')) {{
    e.respondWith(caches.match(req.url, {{ ignoreSearch: true }}).then(async hit => {{
      if (!hit) return fetch(req);
      const buf = await hit.arrayBuffer();
      const m = /bytes=(\\d*)-(\\d*)/.exec(req.headers.get('range')) || [];
      let start = m[1] ? +m[1] : 0, end = m[2] ? +m[2] : buf.byteLength - 1;
      if (!m[1] && m[2]) {{ start = Math.max(0, buf.byteLength - +m[2]); end = buf.byteLength - 1; }}
      end = Math.min(end, buf.byteLength - 1);
      return new Response(buf.slice(start, end + 1), {{ status: 206, headers: {{
        'Content-Type': hit.headers.get('Content-Type') || 'audio/mpeg', 'Accept-Ranges': 'bytes',
        'Content-Range': `bytes ${{start}}-${{end}}/${{buf.byteLength}}`, 'Content-Length': String(end - start + 1) }} }});
    }}));
    return;
  }}
  if (req.mode === 'navigate') {{
    e.respondWith(caches.match(req, {{ ignoreSearch: true }})
      .then(hit => hit || (url.pathname.endsWith('.html') ? null : caches.match('index.html')))
      .then(hit => hit || fetch(req)));
    return;
  }}
  e.respondWith(caches.match(req, {{ ignoreSearch: true }}).then(hit => hit || fetch(req).then(res => {{
    if (res.ok && res.type === 'basic') {{ const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }}
    return res;
  }})));
}});
'''
    (DOCS / 'sw.js').write_text(sw, encoding='utf-8')
    (DOCS / '.nojekyll').write_text('')
    size = sum((DOCS / f).stat().st_size for f in files)
    print(f'docs/: {len(files)} files, {size/1e6:.2f} MB, cache {version}')


def inline_page(page):
    """A page with Three.js and the fonts inlined, so it needs no network."""
    title, body = split_page((SRC / page).read_text(encoding='utf-8'))
    fonts = font_css(lambda f: 'data:font/woff2;base64,' + base64.b64encode((VENDOR / 'fonts' / f).read_bytes()).decode())
    body = FONT_LINKS.sub(fonts, body)
    body = CDN.sub(lambda m: '<script>\n' + (VENDOR / 'three' / m.group(1)).read_text(encoding='utf-8')
                   .replace('</script', '<\\/script') + '\n</script>', body)
    return title, body


def full_doc(title, body):
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            f'{title}\n</head>\n<body>\n{body.strip()}\n</body>\n</html>\n')


def build_artifact_extra():
    """original.html as its own full page, for publishing next to src/app.html in the artifact."""
    out = DIST / 'artifact' / 'original.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    title, body = split_page((SRC / 'original.html').read_text(encoding='utf-8'))
    out.write_text(full_doc(title, body), encoding='utf-8')


def build_single():
    DIST.mkdir(exist_ok=True)
    title, body = inline_page('app.html')
    data = {'elements': json.loads((SRC / 'elements.json').read_text()), 'cues': json.loads((SRC / 'cues.json').read_text())}
    audio = 'data:audio/mpeg;base64,' + base64.b64encode((SRC / 'the-elements.mp3').read_bytes()).decode()
    orig = base64.b64encode(full_doc(*inline_page('original.html')).encode('utf-8')).decode()
    inject = ('<script>window.__DATA__=' + json.dumps(data, ensure_ascii=False, separators=(',', ':'))
              + ';window.__AUDIO__="' + audio + '";window.__ORIG__="' + orig + '";</script>\n')
    i = body.rfind('<script>\n{')
    body = body[:i] + inject + body[i:]
    out = DIST / 'The Elements 3D.html'
    out.write_text(full_doc(title, body), encoding='utf-8')
    print(f'dist/{out.name}: {out.stat().st_size/1e6:.2f} MB')


if __name__ == '__main__':
    build_pwa()
    build_single()
    build_artifact_extra()
