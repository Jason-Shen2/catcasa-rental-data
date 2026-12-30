# Site map publication dates

The date next to a page is the UTC day when a significant update to that document was available in a successful public Pages build. A study's observation date and an article's original publication date can both be earlier. A date in the site map makes no statement about when search engines last visited the site.

[Google's sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap) and the [Sitemaps protocol](https://www.sitemaps.org/protocol.html) describe the optional lastmod element. This project omits the element for a page that does not yet have a matching reviewed record.

## When publishing a change

1. Build with `python3 -B render.py`. Each reviewed record contains the last accepted deployment's commit, UTC date and a SHA-256 digest covering the generated HTML, local scripts and linked project data files. New pages and changed content lose the optional date until reviewed. Pages excluded from syndication have no date.
2. Confirm the public URL, its canonical link and the production build outcome. Review the content difference. A batch rebuild or a cosmetic tweak alone does not justify a later date. Use the last significant content change for the date. For an unchanged article with a different file hash, retain the previous content revision and date and renew only the digest after checking the difference.
3. In `deployed.json` use the path relative to the project URL, including a trailing slash for a directory and an empty key for the root. Compute the digest with `fingerprint(path)[0]` from `revisions.sitemap`. Never infer these dates from a filesystem modification time.
4. Run `python3 -B -m revisions.sitemap` then `python3 -B -m unittest revisions.test_sitemap`. Confirm every URL and its order are unchanged in a dates-only release. Keep other sitemap copies synchronized for the pages they include.

The initial ledger covers 157 pages reviewed against 71 successful builds through [the language feed release](https://github.com/Jason-Shen2/catcasa-rental-data/commit/87a918bd8c1fc6b85bb68f766a43f6b5deca7b03). The date on each page is independent of the time the ledger itself was published.
