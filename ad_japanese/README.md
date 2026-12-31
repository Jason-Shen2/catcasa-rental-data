# Reading two Japanese rental notices

One exercise has instructions in English, simplified Chinese, traditional Chinese, Japanese, Korean and Indonesian. Read the same two fictional ads and a reply about room 305. Ruby annotations can be hidden. Three questions, translations, a table of monthly costs and two reusable sentences are present in the HTML. Checking answers, selecting a plain Japanese sentence and changing the utility bill are optional enhancements. The script makes no network request. Inputs are kept in the open page.

## Arithmetic

Room A starts at ¥58,000 plus ¥4,000 for common areas. Room 305 costs ¥61,000 plus that fee. Room B costs ¥71,000 including the fee and up to ¥8,000 in monthly utilities. For the same whole-yen bill U in both rooms, the monthly totals are 65,000 + U and 71,000 + max(0, U − 8,000). They meet at U = ¥6,000. For a bill of ¥10,500 they give ¥75,500 and ¥73,500. The changing field accepts 0–100,000 without grouping punctuation. No personal or property records were used.

## Sources and checks

Follow the links on each page for the terminology in section 6 of the housing ministry’s guide, a real search control at UR and the usage-based exception at Science Tokyo. The usage threshold in the residence rules does not supply the monetary cap in this exercise. All prices, terms and rooms here are fictional.

Run from the project root with Python 3.11 or newer. The checked-in PNGs are rendered from both formulae. Redraw them only when changing the example or chart text.

```bash
python3 -B -m ad_japanese.cards --check
python3 -B render.py
python3 -B -m subscriptions.verify
node ad_japanese/test.cjs
node research_index/test.cjs
```

The first command uses Swift on macOS. Omit `--check` to write new images. The HTML build uses the existing images. The JavaScript tests use jsdom and axe-core on NODE_PATH. The DOM checks cover exercise choices, yen amounts, selected text, internal targets and programmatically testable semantics. They do not certify visual layout or screen-reader behaviour.
