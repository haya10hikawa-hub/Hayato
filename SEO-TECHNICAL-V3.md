# SEO-only v3 audit — 2026-12-11

Baseline: 7f7321dae137ad1091300c304a386953b4d99154

The Search Console live test reported successful fetch and indexing eligibility at 16:39 JST on 2026-12-11. It did not establish normal Googlebot crawl or index inclusion. Preserve the same canonical URLs and submitted sitemap URL.

## Changes
- Consistent WebSite, WebPage/ProfilePage and Person IDs on all five canonical pages.
- Article/TechArticle graph with author, mainEntityOfPage, existing technical topics, and 15 existing visible research/reference links. BreadcrumbList reflects the existing Projects navigation on three project pages.
- Unique metadata-only descriptions, based on existing project content. No additional visible text.
- Sitemap lastmod values reflect this significant structured-data update. Maintain dates in src/seo.json only for significant page updates; never stamp dates on every build.
- Existing GitHub identity remains; no unverified account links, invented credentials, article dates or social images.

## Static checks performed on candidate HTML
- All five pages: everything from first style tag through end of file is byte-identical to baseline. Canonical unchanged. JSON-LD parses; stable page and Person IDs present.
- All 15 citations are existing hrefs in published HTML.
- Sitemap contains the same five canonical URLs.
- No templates, Markdown body, CSS, JavaScript, verification file, host-root robots.txt or crawler training settings modified.

## Follow-up checks
Run:
```sh
python -m pip install -r requirements.txt
python scripts/build.py
python scripts/check_seo.py --unchanged-ui-from 7f7321dae137ad1091300c304a386953b4d99154
git diff --exit-code -- docs
```
Full local build, Python validation and external Schema Markup Validator / Rich Results Test not executed by this session. Use Google Search Console to verify live fetch, sitemap status and eventual regular indexing. Do not submit again repeatedly. Site-name rich result availability is limited on subdirectory sites. Breadcrumb/Article structured data and sitemap lastmod are hints, not ranking or citation guarantees.

Sources:
- https://developers.google.com/search/docs/appearance/structured-data/article
- https://developers.google.com/search/docs/appearance/structured-data/profile-page
- https://developers.google.com/search/docs/appearance/structured-data/breadcrumb
- https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
