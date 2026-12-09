# Discovery audit v2

Previous Pages deployment [47723601818](https://github.com/haya10hikawa-hub/Hayato/actions/runs/47723601818) completed successfully. The web fetcher and local environment could not retrieve the Pages host (local DNS failure), so production HTTP, robots and actual Google index selection remain unknown. A missing result in a web search is not proof that Google has not indexed the page.

## Falsification

- Sitemap and JSON-LD are discovery/interpretation aids, not ranking guarantees. Home/Profile previously shared one description, while Japanese identity was largely in metadata and copyright text. The root repository had no README.
- This revision adds a compact visible identity and technical scope on Home, a visible name and aliases in Profile's existing introduction, distinct page titles/descriptions, and a source-repository README linking to the existing canonical site. No new personal data or claims, no generated keyword pages, no artificial link network.
- Existing CSS and executable scripts are byte-for-byte unchanged in both modified published pages; JSON-LD parses and canonical URLs are unchanged. The visible text addition changes layout slightly; visual comparison remains unrun.
- Build sources and generated HTML are both updated. Full build and Python checks remain unrun in the current tool environment.

## Actual indexing gate

1. Verify ownership of https://haya10hikawa-hub.github.io/Hayato/ in Google Search Console using an issued HTML file; deploy it under docs. Do not invent a verification token. Submit sitemap.xml. Inspect canonical home and profile, and distinguish discovered/not crawled, crawled/not indexed, indexed and alternate canonical. Check host-root robots.txt and live status; request indexing once if eligible.
2. Import the property in Bing Webmaster Tools or verify separately; submit sitemap. Use URL Inspection to diagnose actual status.
3. Track indexed canonical URL, impressions and average position for the three requested name variants. Rank only after indexing; do not repeatedly submit URLs or claim ranking improvements without data.

Official guidance: https://developers.google.com/search/help/crawling-index-faq ; https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls ; https://developers.google.com/search/docs/fundamentals/seo-starter-guide .
