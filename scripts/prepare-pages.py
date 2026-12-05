"""Stage the reader and optionally serve manga images from a separate origin."""
import argparse
import html
from pathlib import Path
import shutil
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base-path', default='', help='e.g. /suiko_manga; empty for a root/custom domain')
parser.add_argument('--image-origin', help='HTTPS origin hosting the manga assets')
args = parser.parse_args()
base = '/' + args.base_path.strip('/') if args.base_path.strip('/') else ''
if any(part in ('.', '..') for part in base.split('/')) or any(c in base for c in '?#\\'):
    parser.error('base-path must be a URL path without query, fragment or dot segments')
if args.image_origin:
    origin = urlsplit(args.image_origin)
    if (origin.scheme != 'https' or not origin.hostname or origin.username or
            origin.password or origin.path not in ('', '/') or origin.query or origin.fragment):
        parser.error('image-origin must be an HTTPS origin')

source = ROOT / 'public'
destination = ROOT / '_site'
if destination.exists():
    shutil.rmtree(destination)
def exclude_external_assets(directory, _names):
    return {'assets'} if args.image_origin and Path(directory) == source else set()


shutil.copytree(source, destination, ignore=exclude_external_assets)
if args.image_origin:
    index = destination / 'index.html'
    markup = index.read_text(encoding='utf-8')
    script = '<script src="./app.js" defer>'
    if markup.count(script) != 1:
        raise SystemExit('Reader script marker missing or duplicated')
    image_base = html.escape(args.image_origin.rstrip('/') + '/', quote=True)
    index.write_text(markup.replace(script, f'<script src="./app.js" data-image-base="{image_base}" defer>'),
                     encoding='utf-8')
page = destination / '404.html'
content = page.read_text(encoding='utf-8')
marker = 'id="home-link" href="./"'
if content.count(marker) != 1:
    raise SystemExit('404 home link marker missing or duplicated')
page.write_text(content.replace(marker, f'id="home-link" href="{html.escape(base + "/", quote=True)}"'), encoding='utf-8')
(destination / '.nojekyll').touch()
print(f'Staged public/ at {destination}, home URL: {base}/')
