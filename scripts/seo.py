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
    site_name = config['site_name']
    entries = [
        ('index.html', site_name + '｜技術ポートフォリオ', desc, 'home', ''),
        ('profile/index.html', 'プロフィール・技術活動｜' + site_name, config['profile_description'], 'profile', ''),
    ]
    entries.extend((path, name + '｜' + site_name, question(key), 'project', name)
                   for key, (name, path, _) in active_projects.items())

    english = config['english_profile']
    entries.append((english['path'], english['title'], english['description'], 'profile_en', ''))
    en_url = root + english['path']
    ja_url = root + 'profile/index.html'

    def esc(value):
        return html.escape(str(value), quote=True)

    def meta(name, value, prop=False):
        attr = 'property' if prop else 'name'
        return f'<meta {attr}="{name}" content="{esc(value)}">'

    def json_ld(value):
        return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')

    for path, title, description, kind, headline in entries:
        url = root + path
        lang = 'en' if kind == 'profile_en' else 'ja'
        spec = config.get('pages', {}).get(path, {})
        description = spec.get('description', description)
        page_id = url + '#page'
        article_id = url + '#article'
        crumb_id = url + '#breadcrumb'
        website = {'@type': 'WebSite', '@id': sid, 'url': root + 'index.html',
                   'name': site_name, 'alternateName': ['樋川颯人', 'ひかわ はやと', 'Hayato Hikawa', 'HikawaHayato', 'Hikawa Hayato'],
                   'publisher': {'@id': pid}, 'inLanguage': 'ja'}
        page = {'@type': 'ProfilePage' if kind in ('profile', 'profile_en') else 'WebPage',
                '@id': page_id, 'url': url, 'name': title, 'description': description,
                'isPartOf': {'@id': sid}, 'inLanguage': lang}
        nodes = [website, page, person]
        project_urls = [root + entry[0] for entry in entries if entry[3] == 'project']
        if kind == 'home':
            page['about'] = {'@id': pid}
            page['relatedLink'] = [root + 'profile/index.html'] + project_urls
        elif kind in ('profile', 'profile_en'):
            page['mainEntity'] = {'@id': pid}
            page['relatedLink'] = project_urls
        else:
            page['mainEntity'] = {'@id': article_id}
            page['breadcrumb'] = {'@id': crumb_id}
            article = {'@type': ['Article', 'TechArticle'], '@id': article_id, 'url': url,
                       'headline': headline, 'description': description,
                       'author': {'@type': 'Person', '@id': pid, 'name': person['name'], 'url': person['url']},
                       'mainEntityOfPage': {'@id': page_id}, 'isPartOf': {'@id': sid}, 'inLanguage': 'ja'}
            if spec.get('topics'):
                article['about'] = [{'@type': 'Thing', 'name': topic} for topic in spec['topics']]
            if spec.get('citations'):
                article['citation'] = spec['citations']
            nodes.extend([article, {'@type': 'BreadcrumbList', '@id': crumb_id,
                           'itemListElement': [
                               {'@type': 'ListItem', 'position': 1, 'name': 'Projects', 'item': root + 'index.html'},
                               {'@type': 'ListItem', 'position': 2, 'name': headline, 'item': url}]}])
        data = {'@context': 'https://schema.org', '@graph': nodes}
        alternates = [f'<link rel="alternate" hreflang="{code}" href="{esc(address)}">'
                      for code, address in [('ja', ja_url), ('en', en_url), ('x-default', ja_url)]] if kind in ('profile', 'profile_en') else []
        tags = [
            meta('description', description), meta('robots', 'index, follow, max-image-preview:large'),
            f'<link rel="canonical" href="{esc(url)}">',
            f'<link rel="icon" type="image/svg+xml" sizes="any" href="{esc(root + "assets/favicon.svg")}">',
            *alternates,
            meta('og:title', title, True), meta('og:description', description, True),
            meta('og:url', url, True), meta('og:type', {'project':'article','profile':'profile','profile_en':'profile','home':'website'}[kind], True),
            meta('og:locale', 'en_US' if lang == 'en' else 'ja_JP', True), meta('og:site_name', 'Hayato Hikawa' if lang == 'en' else site_name, True),
            meta('twitter:card', 'summary'), meta('twitter:title', title),
            meta('twitter:description', description),
            '<script type="application/ld+json">' + json_ld(data) + '</script>',
        ]
        target = dist / path
        if kind == 'profile_en':
            target.parent.mkdir(parents=True, exist_ok=True)
            content = (src / 'templates/profile-en.html').read_text(encoding='utf-8')
        else:
            content = target.read_text(encoding='utf-8')
        replacement = '<title>' + esc(title) + '</title>\n' + '\n'.join(tags) + '\n'
        content, count = re.subn(r'<title>.*?</title>', lambda _: replacement, content, count=1)
        assert count == 1, path
        if kind == 'profile_en':
            target.write_text(content, encoding='utf-8')
            continue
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
    for path, *_ in entries:
        lastmod = config.get('pages', {}).get(path, {}).get('lastmod')
        date_tag = f'<lastmod>{esc(lastmod)}</lastmod>' if lastmod else ''
        xml += f'  <url><loc>{esc(root + path)}</loc>{date_tag}</url>\n'
    (dist / 'sitemap.xml').write_text(xml + '</urlset>\n', encoding='utf-8')
