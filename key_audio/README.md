# Collecting your keys

[Open the 63-second listening lesson](https://jason-shen2.github.io/catcasa-rental-data/keys-at-eight/) or print the [two-page handout](../docs/keys-at-eight/collecting-your-keys.pdf). Linden Court, Jo and the check-in procedure are fictional. CatCasa wrote this independent exercise with AI assistance and a synthetic voice. It uses note completion in order, with a single speaker. It is shorter than a full IELTS Listening part. No test score is predicted.

## In class

1. Give students page one. Play the MP3 once without showing the transcript. Ask learners to write one word or one number in each gap.
2. Compare answers in pairs. Listen again where the speaker rules out an option. Keep the plural endings. Both **8** and **eight** are accepted in question 8. The end of key collection and the late arrival time are different.
3. Use the second page to review exact wording. Try the message about arriving at 21:15. Ask what the speaker actually said about luggage and which charges still need to be confirmed.

The ten answer checks run in the page without sending responses anywhere. Audio, captions, transcript, questions and explanations remain accessible without running JavaScript. Short replay buttons, language selection and automatic scoring require JavaScript.

## Rebuild and check

From the repository root with Python 3.10 or newer, run `python3 -B -m key_audio.build` for the lesson or `python3 -B render.py` for the full site. Run `python3 -B -m key_audio.verify` to check the result. The published MP3 and PDF are pinned inputs. The optional print layout can be checked separately on macOS with ReportLab using `python3 -B -m key_audio.handout /tmp/listening-proof.pdf`.

`lines.json` holds times in milliseconds. `items.json` refers to inclusive, zero-based cue numbers. `recording.json` describes the mastered audio. The file and its transcript are part of the activity. No housing inventory or market data is inferred from the recording.

With jsdom installed, `node key_audio/test.cjs` simulates answers, navigation, print options and audio events. With axe-core available, add `LISTEN_AXE=1`. Test actual audio playback on the target device as well.
