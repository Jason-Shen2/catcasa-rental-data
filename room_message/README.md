# How to write to someone renting out a room

[Open the message builder](https://jason-shen2.github.io/catcasa-rental-data/room-message/) · [Choose a city and language](https://jason-shen2.github.io/catcasa-rental-data/#studies)

A listing might describe a 64 m² flat and leave you guessing about the bedroom. Try a direct question like “How many square metres does the bedroom alone measure, excluding all shared areas?” In the drawing the bedroom is 3 by 4 metres, within an 8 by 8 metre flat. The plan is illustrative and ignores wall thickness.

## In your own words

1. Use the page language menu to pick the language you read most easily. Choose the recipient’s language separately. An area from the directory suggests a starting language and links back to a rental guide. You can change the suggestion.
2. Pick up to four questions and optionally enter the two dates, including the day you will hand back the keys. Read the meaning before copying. The copied text includes the dates if you supplied them.
3. Add your introduction and the correct room reference directly in your conversation. Ask for an itemised reply. The example on each page illustrates one local phrase or question. It stays labelled with its own city, regardless of which area you selected.

The tool uses 12 sets of prewritten questions. It does not send messages, verify recipients or translate arbitrary replies. It runs on your device without any account, analytics, saved form or translation service. The dates are kept out of links. Your device manages its own clipboard. Without scripting you can still read and copy the initial example and all 12 pairs for the default language.

## Try a question

| Read in | Example | Public reference |
| --- | --- | --- |
| [English](https://jason-shen2.github.io/catcasa-rental-data/room-message/) | Bologna · Is €480 the monthly total? | [Università di Bologna](https://www.unibo.it/en/study/life-at-university-and-in-the-city/living-in-the-city/living-costs-in-bologna) |
| [简体中文](https://jason-shen2.github.io/catcasa-rental-data/room-message/zh/) | 柏林 · 暖租 620 欧元，还要加钱吗？ | [Freie Universität Berlin](https://www.fu-berlin.de/en/studium/international/degree_seeking/housing/index.html) |
| [繁體中文](https://jason-shen2.github.io/catcasa-rental-data/room-message/zh-hant/) | 東京 · 房間 12 平方公尺，衛浴怎麼算？ | [早稲田大学](https://www.waseda.jp/inst/rlc/en/student_dormitory/exchange/) |
| [Italiano](https://jason-shen2.github.io/catcasa-rental-data/room-message/it/) | Parigi · Cosa significa «CC» nell’annuncio? | [Campus France](https://www.campusfrance.org/fr/logement-etudiant-en-France) |
| [Français](https://jason-shen2.github.io/catcasa-rental-data/room-message/fr/) | Vienne · L’électricité est-elle comprise sans limite ? | [OeAD student housing · Sonnenallee](https://www.oeadstudenthousing.at/en/accommodation/vienna/sonnenallee/) |
| [Español](https://jason-shen2.github.io/catcasa-rental-data/room-message/es/) | Lisboa · ¿Se puede usar toda la vivienda? | [Faculdade de Ciências da Universidade de Lisboa](https://ciencias.ulisboa.pt/estudante-internacional/ciencias-incoming/alojamento) |
| [Português](https://jason-shen2.github.io/catcasa-rental-data/room-message/pt/) | Valência · Três quartos, quantas pessoas? | [Universitat Politècnica de València](https://www.upv.es/entidades/sint/prepara-tu-estancia-upv/) |
| [Deutsch](https://jason-shen2.github.io/catcasa-rental-data/room-message/de/) | Mailand · Welches Zimmer steht im Vertrag? | [StudMIHome · Politecnico di Milano](https://www.studentslivinginmilan.polimi.it/) |
| [日本語](https://jason-shen2.github.io/catcasa-rental-data/room-message/ja/) | ベルリン · WG-Zimmer はどこまで借りられる？ | [Freie Universität Berlin](https://www.fu-berlin.de/en/sites/principles-cultural-dynamics/FAQs/index.html) |
| [Nederlands](https://jason-shen2.github.io/catcasa-rental-data/room-message/nl/) | Brussel · Krijg je het juiste kot te zien? | [Université libre de Bruxelles](https://www.ulb.be/fr/vie-sur-les-campus/logement) |
| [한국어](https://jason-shen2.github.io/catcasa-rental-data/room-message/ko/) | 도쿄 · 입주 비용 중 돌려받을 수 있는 돈은? | [東京大学](https://www.u-tokyo.ac.jp/adm/housing-office/en/useful_tips/1-04.html) |
| [Bahasa Indonesia](https://jason-shen2.github.io/catcasa-rental-data/room-message/id/) | Wina · Arti fasilitas bersama di iklan kamar | [OeAD student housing · Sechshauser Straße](https://www.oeadstudenthousing.at/de/unterkuenfte/wien/oead-gaestehaus-sechshauser-strasse/) |

CatCasa wrote the dialogues. Numbers, replies and the drawing are fictional. References provide context for the questions. Check the actual terms with the person offering the room.

## Reproduce locally

Run `python3 -B render.py` from the project root, then `python3 -B -m room_message.verify` for the static editions, images, citations, directory links, sitemap entries and Atom feeds. Run `node room_message/test.cjs` with jsdom installed to check the questions, dates, language changes, city links and clipboard behaviour. The separate directory tests run with `node research_index/test.cjs`.

The 1200 × 630 previews are included. Their source uses the shared Core Text layout in `term_budget/chart.swift`. On macOS `python3 -B -m room_message.cards --check` compares a fresh draw against those files. Running without the flag regenerates them.
