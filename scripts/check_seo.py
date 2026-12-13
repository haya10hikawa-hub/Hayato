"""Check generated metadata, author identity and local navigation without a browser."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import argparse
from datetime import date
import json
import re
import subprocess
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
    records = ET.parse(DIST / 'sitemap.xml').findall('s:url', ns)
    urls = [n.findtext('s:loc', namespaces=ns) for n in records]
    for record, url in zip(records, urls):
        assert url and url.startswith(BASE), url
        expected = CONFIG.get('pages', {}).get(url[len(BASE):], {}).get('lastmod')
        actual = record.findtext('s:lastmod', namespaces=ns)
        assert actual == expected, (url, 'lastmod mismatch')
        if actual:
            assert date.fromisoformat(actual) <= date.today(), (url, 'future lastmod')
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
        assert page.main and len(page.data) == 1, path
        nodes = page.data[0]['@graph']
        assert all('@id' in node for node in nodes), path
        by_id = {node['@id']: node for node in nodes}
        assert len(by_id) == len(nodes), (path, 'duplicate graph IDs')
        assert by_id[PID] == CONFIG['person'], path
        assert by_id[url + '#page']['url'] == url, path
        assert by_id[url + '#page']['description'] == page.meta['description'], path
        assert by_id[BASE + 'index.html#website']['url'] == BASE + 'index.html', path
        if url in (BASE + 'profile/index.html', BASE + CONFIG['english_profile']['path']):
            assert by_id[url + '#page']['mainEntity'] == {'@id': PID}, path
        elif url != BASE + 'index.html':
            article = by_id[url + '#article']
            assert 'Article' in article['@type'], path
            assert article['author']['@id'] == PID, path
            assert article['mainEntityOfPage'] == {'@id': url + '#page'}, path
            assert set(article.get('citation', [])) <= set(page.links), (path, 'citation not present on page')
            crumbs = by_id[url + '#breadcrumb']['itemListElement']
            assert [x['position'] for x in crumbs] == list(range(1, len(crumbs) + 1)), path
            assert crumbs[-1]['item'] == url, path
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
    for relative in ('index.html', 'profile/index.html', CONFIG['english_profile']['path']):
        soup = BeautifulSoup((DIST / relative).read_text(encoding='utf-8'), 'html.parser')
        for node in soup.select('script, style, footer, [hidden], [aria-hidden=true]'):
            node.decompose()
        if relative == 'profile/index.html':
            assert '樋川颯人' in soup.main.get_text(' ', strip=True), relative
        assert 'Hayato Hikawa' in soup.main.get_text(' ', strip=True), relative
    for relative in ('profile/index.html', CONFIG['english_profile']['path']):
        soup = BeautifulSoup((DIST / relative).read_text(encoding='utf-8'), 'html.parser')
        actual = {tag['hreflang']: tag['href'] for tag in soup.select('link[rel=alternate][hreflang]')}
        assert actual == {'ja': BASE + 'profile/index.html', 'en': BASE + CONFIG['english_profile']['path'], 'x-default': BASE + 'profile/index.html'}, relative
    assert 'Hikawa Hayato' in CONFIG['person']['alternateName']
    for path in DIST.rglob('*.html'):
        source = path.read_text(encoding='utf-8')
        # Google ownership verification files are not indexable content pages.
        if path.parent == DIST and path.name.startswith('google') and source.strip() == 'google-site-verification: ' + path.name:
            continue
        page = Page(source)
        if BASE + path.relative_to(DIST).as_posix() not in urls:
            assert 'noindex' in (page.meta.get('robots') or '') or page.canon and page.canon[0] in urls, path
    print(f'{len(urls)} canonical pages; {checked} local links checked.')


def check_unchanged_ui(baseline):
    """For SEO-only changes, compare every published HTML file with a Git baseline."""
    ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    urls = [n.text for n in ET.parse(DIST / 'sitemap.xml').findall('s:url/s:loc', ns)]
    for url in urls:
        relative = url[len(BASE):]
        result = subprocess.run(['git', 'show', baseline + ':docs/' + relative], cwd=ROOT, capture_output=True)
        if result.returncode != 0:
            assert relative == CONFIG['english_profile']['path'], (relative, 'unexpected missing baseline')
            continue
        previous = result.stdout
        current = (DIST / relative).read_bytes()
        # All content from the first style element onward must remain identical,
        # including all CSS, body markup, visible text and executable JavaScript.
        assert b'<style' in previous and b'<style' in current, relative
        assert previous[previous.index(b'<style'):] == current[current.index(b'<style'):], (relative, 'UI changed')
    print(f'Existing pages: CSS/body/JavaScript byte-identical to {baseline}.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--unchanged-ui-from', metavar='GIT_REF')
    args = cli.parse_args()
    main()
    if args.unchanged_ui_from:
        check_unchanged_ui(args.unchanged_ui_from)
