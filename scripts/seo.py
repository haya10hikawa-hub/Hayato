"""Generate SEO/AIO metadata as part of the existing static site build."""
import html
import json
import re


def apply_seo(dist, src, active_projects, question):
    config = json.loads((src / 'seo.json').read_text(encoding='utf-8'))
    root = config['base_url']
    person = config['person']
    pid = person['@id']
    sid = root + 'index.html#website'
    desc = config['description']
    entries = [
        ('index.html', '樋川颯人 | Hayato Hikawa - AI Systems', desc, 'home', ''),
        ('profile/index.html', 'プロフィール・技術活動 | 樋川颯人 (Hayato Hikawa)', config['profile_description'], 'profile', ''),
    ]
    entries.extend((path, name + ' | 樋川颯人 (Hayato Hikawa)', question(key), 'project', name)
                   for key, (name, path, _) in active_projects.items())

    def esc(value):
        return html.escape(str(value), quote=True)

    def meta(name, value, prop=False):
        attr = 'property' if prop else 'name'
        return f'<meta {attr}="{name}" content="{esc(value)}">'

    def json_ld(value):
        return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')

    for path, title, description, kind, headline in entries:
        url = root + path
        common = {'@context': 'https://schema.org'}
        if kind == 'profile':
            data = {**common, '@type': 'ProfilePage', '@id': url + '#page', 'url': url,
                    'name': title, 'description': description, 'mainEntity': person, 'inLanguage': 'ja'}
        elif kind == 'home':
            data = {**common, '@graph': [
                {'@type': 'WebSite', '@id': sid, 'url': url, 'name': 'Hayato Hikawa',
                 'alternateName': '樋川颯人', 'publisher': {'@id': pid}},
                {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title,
                 'description': description, 'isPartOf': {'@id': sid},
                 'about': {'@id': pid}, 'inLanguage': 'ja'}, person]}
        else:
            data = {**common, '@type': 'TechArticle', '@id': url + '#article', 'url': url,
                    'headline': headline, 'description': description,
                    'author': {'@type': 'Person', '@id': pid, 'name': person['name'], 'url': person['url']},
                    'mainEntityOfPage': {'@type': 'WebPage', '@id': url}, 'inLanguage': 'ja'}
        tags = [
            meta('description', description), meta('robots', 'index, follow, max-image-preview:large'),
            f'<link rel="canonical" href="{esc(url)}">',
            meta('og:title', title, True), meta('og:description', description, True),
            meta('og:url', url, True), meta('og:type', {'project':'article','profile':'profile','home':'website'}[kind], True),
            meta('og:locale', 'ja_JP', True), meta('og:site_name', 'Hayato Hikawa', True),
            meta('twitter:card', 'summary'), meta('twitter:title', title),
            meta('twitter:description', description),
            '<script type="application/ld+json">' + json_ld(data) + '</script>',
        ]
        target = dist / path
        content = target.read_text(encoding='utf-8')
        replacement = '<title>' + esc(title) + '</title>\n' + '\n'.join(tags) + '\n'
        content, count = re.subn(r'<title>.*?</title>', lambda _: replacement, content, count=1)
        assert count == 1, path
        name = '樋川颯人 (Hayato Hikawa)' if kind == 'project' else '樋川颯人 / Hayato Hikawa / HikawaHayato'
        content, count = re.subn(r'(© \d{4} )Hayato Hikawa', lambda m: m.group(1) + name, content, count=1)
        assert count == 1, path
        if kind == 'project':
            content = content.replace('プロジェクトを横断して、設計の考え方を読む ↗',
                                      '著者：樋川颯人 (Hayato Hikawa) · Profile ↗', 1)
        target.write_text(content, encoding='utf-8')

    legacy = dist / 'work/atra/gpu-llm-kernel-tuning/index.html'
    if legacy.exists():
        content = legacy.read_text(encoding='utf-8')
        target = root + 'work/hardware-aware-llm-inference/index.html'
        legacy.write_text(content.replace('<title>', f'<link rel="canonical" href="{target}"><title>', 1), encoding='utf-8')

    for path in ('assets/atra-now.html', 'assets/gpu-benchmark.html'):
        target = dist / path
        content = target.read_text(encoding='utf-8')
        target.write_text('<!doctype html>\n<html lang="ja"><head><meta charset="utf-8">'
                          '<meta name="robots" content="noindex, follow"><title>Portfolio visual asset</title>'
                          '</head><body>\n' + content + '\n</body></html>\n', encoding='utf-8')

    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += ''.join(f'  <url><loc>{esc(root + path)}</loc></url>\n' for path, *_ in entries)
    (dist / 'sitemap.xml').write_text(xml + '</urlset>\n', encoding='utf-8')
