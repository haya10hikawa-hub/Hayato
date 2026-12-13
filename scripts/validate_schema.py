"""Independent JSON-LD/RDF parsing and Schema.org vocabulary validation."""
import json
from pathlib import Path
from html.parser import HTMLParser
from urllib.request import urlopen, Request
import xml.etree.ElementTree as ET
from rdflib import Graph, URIRef, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'docs'
CFG = json.loads((ROOT / 'src/seo.json').read_text(encoding='utf-8'))
BASE = CFG['base_url']
SCHEMA = 'https://schema.org/'
SITEMAP = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}

class Extract(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.active = False
        self.parts = []
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        if tag == 'script' and dict(attrs).get('type') == 'application/ld+json':
            self.active = True
            self.parts.append('')
    def handle_data(self, data):
        if self.active:
            self.parts[-1] += data
    def handle_endtag(self, tag):
        if tag == 'script':
            self.active = False

def main():
    request = Request('https://schema.org/version/latest/schemaorg-current-https.jsonld', headers={'User-Agent':'PortfolioSchemaAudit/1.0'})
    with urlopen(request, timeout=40) as response:
        vocab = json.load(response)
    # Use official vocabulary to check the terms, not a hard-coded allow-list.
    vocabulary = {n['@id']: n for n in vocab['@graph'] if '@id' in n}
    def known(term, kind):
        node = vocabulary.get(SCHEMA + term) or vocabulary.get('schema:' + term)
        assert node, ('unknown Schema.org term', term)
        types = node.get('@type', [])
        if isinstance(types, str):
            types = [types]
        assert any(t.endswith(kind) for t in types), (term, types)
    def walk(value):
        if isinstance(value, list):
            for child in value:
                walk(child)
        elif isinstance(value, dict):
            for key, child in value.items():
                if key == '@type':
                    for term in child if isinstance(child, list) else [child]:
                        known(term, 'Class')
                elif not key.startswith('@'):
                    known(key, 'Property')
                if key != '@context':
                    walk(child)
    for node in ET.parse(DIST / 'sitemap.xml').findall('s:url/s:loc', SITEMAP):
        url = node.text
        path = DIST / url[len(BASE):]
        parts = Extract(path.read_text(encoding='utf-8')).parts
        assert len(parts) == 1, path
        data = json.loads(parts[0])
        walk(data)
        # The same Schema.org vocabulary is mapped locally to avoid fetching a
        # remote JSON-LD context for each page.
        data['@context'] = {'@vocab': SCHEMA}
        graph = Graph().parse(data=json.dumps(data), format='json-ld', publicID=url)
        assert len(graph) > 0, path
        assert (URIRef(CFG['person']['@id']), RDF.type, URIRef(SCHEMA+'Person')) in graph, path
        print(f'PASS {path.relative_to(DIST)}: {len(graph)} RDF triples; vocabulary terms valid')
    print('Schema.org vocabulary and RDF parse checks passed; rich-result eligibility is not tested.')

if __name__ == '__main__':
    main()
