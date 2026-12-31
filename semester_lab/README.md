# A semester of rent in eight exercises

[English](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/) · [简体中文](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/zh/) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/it/) · [Français](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/fr/) · [Deutsch](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/de/) · [Español](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/es/) · [Português](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/pt/) · [日本語](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/ja/)

## Try it in class

Start at [Tokyo](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/#tokyo). Ask which room looks cheaper on a short stay. Let students write down both totals after six months. Which one costs less? Repeat at seven months. Then change room B’s move-out fee and decide what to ask the landlord before committing to a longer stay.

Each case starts from a practice scenario. The numbers in the exercises are illustrative. The five-minute film contains separate examples and uses an English synthetic voice. Each chapter links to a CatCasa page with its own date, assumptions and sources. An ad does not establish availability, a final price or an individual applicant’s contract terms.

| Exercise | Decision |
| --- | --- |
| Milan | Count only the extra ads a second route adds. |
| Berlin | Check the cash needed at move-in. |
| Tokyo | Find the first month a lower monthly rent pays off. |
| Madrid and Barcelona | Find the break-even price for extra nights. |
| Porto | Compare two quotes after including the fees. |
| Brussels | Count the hotel nights after checkout and add one booking fee. |
| Vienna | Compare nightly and weekly rates for the same dates. |
| Paris | Pair rent with its own deposit before calculating a median. |

A class can use the [16-page PDF](https://jason-shen2.github.io/catcasa-rental-data/semester-lab/semester-rent.pdf). Odd pages hold the questions and even pages hold the matching answers. The order is English, Chinese, Italian, French, German, Spanish, Portuguese and Japanese. Each QR code opens the matching language. Each page of exercises also works without a video or JavaScript. Answer checks and quote variations run in the browser. The worksheet does not send answers or record them in storage.

## Reproduce and check

From the repository root, use Python 3.9 or later with assertions enabled. The static build reuses the published film, captions, cover and handout. The build checks the media hashes against [program.json](program.json) and the handout digest in [model.py](model.py).

```sh
python3 -B render.py
python3 -B -m unittest semester_lab.verify
```

[arithmetic.py](arithmetic.py) independently checks each answer and three changes per quote against [cases.json](cases.json). Language files supply the questions, explanations and the labels for those changes. The tests compare amounts across all eight languages. Small counts sometimes appear as words and need editorial review.

The optional Node tests use jsdom 26 and axe-core 4.10 installed outside the output directory. They simulate media events and check the choice, change, chapter, language, print and copy controls. They do not run a video decoder.

```sh
LAB_AXE=1 node semester_lab/test.cjs
node research_index/test.cjs
```

To typeset a comparison handout on a Mac with Avenir Next, STHeiti and ReportLab, run `python3 -B -m semester_lab.handout /tmp/semester-rent.pdf`. Check line breaks, embedded glyphs, QR destinations and the order of the questions and answers before replacing any published copy. Font and library versions can affect the PDF bytes.
