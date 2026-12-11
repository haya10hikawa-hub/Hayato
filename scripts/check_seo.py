"""Check generated metadata, author identity and local navigation without a browser."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'docs'
CONFIG = json.loads((ROOT / 'src/seo.json').read_text(encoding='utf-8'))
BASE = CONFIG['base_url']
PID = CONFIG['person']['@id']


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.meta, self.canon, self.links, self.ids, self.data = {}, [], [], set(), []
        self.capture = self.in_title = self.main = False
        self.buf = self.title = ''
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.add(a['id'])
        if tag == 'meta':
            self.meta[a.get('name', a.get('property'))] = a.get('content')
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canon.append(a.get('href'))
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        if tag == 'img':
            assert 'alt' in a, 'image missing alt'
        if tag == 'main':
            self.main = True
        if tag == 'title':
            self.in_title = True
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self.capture = True
            self.buf = ''

    def handle_data(self, data):
        if self.capture:
            self.buf += data
        if self.in_title:
            self.title += data

    def handle_endtag(self, tag):
        if tag == 'script' and self.capture:
            self.data.append(json.loads(self.buf))
            self.capture = False
        if tag == 'title':
            self.in_title = False


def main():
    ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    urls = [n.text for n in ET.parse(DIST / 'sitemap.xml').findall('s:url/s:loc', ns)]
    assert len(urls) == len(set(urls)) and urls, 'duplicate/empty sitemap'
    titles = set()
    descriptions = set()
    checked = 0
    for url in urls:
        assert url.startswith(BASE), url
        path = DIST / url[len(BASE):]
        page = Page(path.read_text(encoding='utf-8'))
        assert page.canon == [url], path
        assert page.title and page.title not in titles, path
        titles.add(page.title)
        for field in ('description', 'robots', 'og:title', 'og:description', 'og:url', 'og:type'):
            assert page.meta.get(field), (path, field)
        assert page.meta['description'] not in descriptions, (path, 'duplicate description')
        descriptions.add(page.meta['description'])
        assert 'noindex' not in page.meta['robots'], path
        assert page.meta['og:url'] == url, path
        assert page.main and len(page.data) == 1 and PID in json.dumps(page.data, ensure_ascii=False), path
        for href in page.links:
            parsed = urlsplit(href)
            if parsed.scheme or parsed.netloc:
                if not href.startswith(BASE):
                    continue
                local = urlsplit(href[len(BASE):])
                target = DIST / unquote(local.path)
            else:
                target = path.parent / unquote(parsed.path) if parsed.path else path
            target = target.resolve()
            assert target.is_relative_to(DIST.resolve()), (path, href)
            if target.is_dir():
                target /= 'index.html'
            assert target.is_file(), (path, href)
            if parsed.fragment and target.suffix == '.html':
                other = Page(target.read_text(encoding='utf-8'))
                assert unquote(parsed.fragment) in other.ids, (path, href)
            checked += 1
    # The identity must appear in ordinary visible page content, not just metadata/footer.
    from bs4 import BeautifulSoup
    for relative in ('index.html', 'profile/index.html'):
        soup = BeautifulSoup((DIST / relative).read_text(encoding='utf-8'), 'html.parser')
        for node in soup.select('script, style, footer, [hidden], [aria-hidden=true]'):
            node.decompose()
        if relative == 'profile/index.html':
            assert '樋川颯人' in soup.main.get_text(' ', strip=True), relative
        assert 'Hayato Hikawa' in soup.main.get_text(' ', strip=True), relative
    for path in DIST.rglob('*.html'):
        source = path.read_text(encoding='utf-8')
        # Google ownership verification files are not indexable content pages.
        if path.parent == DIST and path.name.startswith('google') and source.strip() == 'google-site-verification: ' + path.name:
            continue
        page = Page(source)
        if BASE + path.relative_to(DIST).as_posix() not in urls:
            assert 'noindex' in (page.meta.get('robots') or '') or page.canon and page.canon[0] in urls, path
    print(f'{len(urls)} canonical pages; {checked} local links checked.')


if __name__ == '__main__':
    main()
