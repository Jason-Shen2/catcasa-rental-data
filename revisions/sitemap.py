"""Sitemap dates are tied to reviewed, deployed content. A rebuild alone changes no dates."""
from datetime import date
from html.parser import HTMLParser
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET
from library.model import SITE, DOCS
from subscriptions.atom import HOLD

HERE = Path(__file__).resolve().parent
LEDGER = HERE / 'deployed.json'
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
LOC = re.compile(r'<url><loc>([^<]+)</loc>(?:<lastmod>[^<]+</lastmod>)?</url>')
CODE = re.compile('[a-f0-9]{40}')
HASH = re.compile('[a-f0-9]{64}')

class Resources(HTMLParser):
    def __init__(self, url):
        super().__init__()
        self.url = url
        self.related = set()
    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == 'script':
            link = attributes.get('src')
        elif tag == 'a':
            link = attributes.get('href')
        else:
            return
        if not link:
            return
        full = urljoin(self.url, link)
        path = urlsplit(full)
        if full.startswith(SITE) and path.path.endswith(('.js', '.mjs', '.csv', '.json', '.ics')):
            part = unquote(path.path[len(urlsplit(SITE).path):])
            if part and not part.startswith('/') and '..' not in part.split('/'):
                self.related.add(part)

def fingerprint(part, root=DOCS):
    """Check the full HTML and local scripts and data linked from it."""
    if part and (part.startswith('/') or '..' in part.split('/') or not re.fullmatch(r'[a-z0-9.-]+(?:/[a-z0-9.-]+)*/?', part)):
        raise ValueError('Not a project article URL')
    name = part + 'index.html' if not part or part.endswith('/') else part
    if not name.endswith('.html'):
        raise ValueError('Expected a document')
    paths = Resources(SITE+part)
    paths.feed((root/name).read_text(encoding='utf8'))
    paths.close()
    keys = [name, *sorted(paths.related)]
    digest = hashlib.sha256()
    for key in keys:
        path = root/key
        if not path.resolve(strict=True).is_relative_to(root.resolve(strict=True)):
            raise ValueError('File outside the generated website')
        digest.update(key.encode()+b'\0'+hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest(), keys

def update(data, reviewed, root=DOCS, today=None):
    """Leave out the optional element on unreviewed or changed pages."""
    today = today or date.today()
    tree = ET.fromstring(data)
    if tree.tag != NS+'urlset':
        raise ValueError('Expected a sitemap')
    urls = [item.findtext(NS+'loc') for item in tree]
    if len(set(urls)) != len(urls) or not all(k and k.startswith(SITE) for k in urls):
        raise ValueError('Unrecognized or repeated URL')
    seen = []
    def row(match):
        url = match.group(1)
        seen.append(url)
        part = url.removeprefix(SITE)
        record = reviewed.get(part)
        when = ''
        if record and part not in HOLD:
            if not HASH.fullmatch(record['sha256']) or not CODE.fullmatch(record['revision']):
                raise ValueError('Invalid publication record')
            day = date.fromisoformat(record['date'])
            if day > today or day.isoformat()!=record['date']:
                raise ValueError('Invalid date for a published page')
            if fingerprint(part,root)[0] == record['sha256']:
                when = f'<lastmod>{day.isoformat()}</lastmod>'
        return f'<url><loc>{url}</loc>{when}</url>'
    output = LOC.sub(row, data)
    if seen != urls:
        raise ValueError('Sitemap layout changed. Review the fields before editing.')
    return output

def apply():
    f=DOCS/'sitemap.xml'
    before=f.read_text(encoding='utf8')
    after=update(before,json.loads(LEDGER.read_bytes()))
    if after!=before:
        f.write_text(after,encoding='utf8')

if __name__=='__main__':
    apply()
