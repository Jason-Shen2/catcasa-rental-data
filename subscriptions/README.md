# Follow the housing studies in one language

Copy one link into an Atom reader. Every item opens the original study. You can also [follow the combined publication](https://jason-shen2.github.io/catcasa-rental-data/studies.xml).

[English](https://jason-shen2.github.io/catcasa-rental-data/feeds/en.xml) · [简体中文](https://jason-shen2.github.io/catcasa-rental-data/feeds/zh.xml) · [繁體中文](https://jason-shen2.github.io/catcasa-rental-data/feeds/zh-hant.xml) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/feeds/it.xml) · [Français](https://jason-shen2.github.io/catcasa-rental-data/feeds/fr.xml) · [Español](https://jason-shen2.github.io/catcasa-rental-data/feeds/es.xml) · [Português](https://jason-shen2.github.io/catcasa-rental-data/feeds/pt.xml) · [Deutsch](https://jason-shen2.github.io/catcasa-rental-data/feeds/de.xml) · [日本語](https://jason-shen2.github.io/catcasa-rental-data/feeds/ja.xml) · [Nederlands](https://jason-shen2.github.io/catcasa-rental-data/feeds/nl.xml) · [한국어](https://jason-shen2.github.io/catcasa-rental-data/feeds/ko.xml) · [Bahasa Indonesia](https://jason-shen2.github.io/catcasa-rental-data/feeds/id.xml)

The language feeds preserve article IDs, summaries, links, and both dates from the combined feed. An English reader receives the English edition of each study once. Older Portuguese entries tagged `pt` share the Portuguese feed with `pt-PT`. Two older articles with supplier prices still under review are excluded from these feeds.

After updating `docs/studies.xml` and its article pages, run `python3 -B -m subscriptions.atom` followed by `python3 -B -m subscriptions.verify` from the repository root. Use Python 3.11 or later. No network or API key is needed. These commands neither publish the site nor contact subscribers.
