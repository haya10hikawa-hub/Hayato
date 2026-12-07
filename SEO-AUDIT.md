# SEO / AIO audit

Base commit: `03daa5343abb5883de211ba89a3880e18775a2a6`. GitHub Actions [deployment log](https://github.com/haya10hikawa-hub/Hayato/actions/runs/47372971348) reports upload of `./docs` from `main`. The Pages settings API is not exposed to this connector.

## Before / after (repository HTML, not production HTTP)

| Page | Before | After |
| --- | --- | --- |
| Home | English title; no description/canonical/robots/JSON-LD/OGP | Bilingual title and all five |
| Profile | English title; no description/canonical/robots/JSON-LD/OGP | ProfilePage, Person, alternate names |
| Hardware-aware LLM Inference | No description/canonical/robots/JSON-LD/OGP | TechArticle, author, metadata |
| Atra | Same omissions | TechArticle, author, metadata |
| LLM Training & Evaluation | Same omissions | TechArticle, author, metadata |

- Five indexable pages have explicit index.html self-canonical URLs, unique titles and JSON-LD; all three technical pages use a shared Person ID.
- Sitemap contains exactly five repository HTML pages. Old redirect has the destination canonical; two standalone asset fragments have noindex. Neither appears in sitemap.
- Existing personal GitHub profile used in sameAs. Existing Hugging Face link remains visible but account control was not independently confirmed, so no sameAs assertion is made. No organization is asserted to be the person.
- Static comparison of prepared changes: executable script blocks and CSS blocks unchanged in 5/5 pages; each has main, visible name text, and no img without alt. No JS rendering is needed to extract those HTML elements. 76 relative anchor links checked against repository files and fragment IDs; zero unresolved. JSON-LD parses as JSON and contains shared Person ID. External schema validator not run.
- OGP text fields and Twitter summary implemented. No social image is claimed because a suitable verified raster image is not available in the deployment. No fabricated images or measurements.
- Visible footer attribution and project author link change; CSS and animation code untouched. Pixel-level visual regression, responsive testing, Lighthouse, field Core Web Vitals, production HTTP status/headers, live crawler access and indexing remain unverified: network DNS/browser access to live site unavailable in this session. Static checks are not runtime measurements.
- No robots.txt is added under /Hayato/ because robots.txt applies only at host root. Verify https://haya10hikawa-hub.github.io/robots.txt separately; if restrictive, correct the host's user-site repository/settings, not this project. Do not change GPTBot training policy implicitly.
- The source build and Python check script are supplied but have not been executed against a full checkout in this session. The published files were updated directly with equivalent metadata; rebuild and check parity before merge.

## Before merge

Run:
```sh
python -m pip install -r requirements.txt
python scripts/build.py
python scripts/check_seo.py
git diff --exit-code -- docs
```

Serve the docs directory under /Hayato/ and compare desktop/mobile screenshots with base commit using identical viewport and deterministic animation timing. Run Lighthouse mobile/desktop at least three times per baseline and candidate, compare medians for LCP/CLS/TBT and investigate regressions. For field INP/LCP/CLS use Search Console/CrUX where data exists; TBT is not INP. Inspect each canonical, redirect, asset and host-root robots response using curl and browser JS disabled. Validate JSON-LD with Schema Markup Validator and Google's Rich Results Test; eligibility does not guarantee results. Fix failures before merge.

## After deployment

1. Add URL-prefix property `https://haya10hikawa-hub.github.io/Hayato/` to [Google Search Console](https://search.google.com/search-console/). Choose HTML file verification, place the issued file under docs, deploy, verify. Never fabricate verification tokens. Submit `sitemap.xml`, inspect five URLs and request indexing for home/profile first.
2. Add same site to [Bing Webmaster Tools](https://www.bing.com/webmasters/) (import verified Search Console property or follow site verification). Submit sitemap and inspect URLs.
3. Track index coverage, canonical selection, impressions and average position for three name variants. For AI search, record cited URL and accuracy using repeatable prompts. Ranking and citations are not guaranteed.
4. Check crawler permissions at host root. Do not add private personal information.

References: [Google SEO developer guide](https://developers.google.com/search/docs/fundamentals/get-started-developers), [ProfilePage](https://developers.google.com/search/docs/appearance/structured-data/profile-page), [sitemap](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), [Google generative AI optimization](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide), [robots.txt](https://developers.google.com/search/docs/crawling-indexing/robots/intro), [OpenAI crawlers](https://platform.openai.com/docs/bots). Structured data is not a prerequisite for Google AI search; useful indexable content is the priority.
