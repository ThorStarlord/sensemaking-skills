A chapter 01 note asked whether the later bird carries the notch. The original board said “same chapter text” on v002. Searching both books for notch or uncut found the relevant change. I kept that simple search and saved its terms and matching lines with the question so the first draft needn’t be open next session.

Run `python3 tool.py board book_v002.md --state birds.json --evidence`. The included v001 note shows five matching lines becoming six. Chapter 03 ends with the notch facing outward. Chapter 05 now distinguishes the earlier bird and closes with “uncut.” Minus shows captured lines, plus shows current lines. Numbers count from each chapter body.

For a fresh notebook run `python3 tool.py note book_v001.md chapter_01 "Which bird returns?" --watch notch --watch uncut`, then `python3 tool.py board book_v002.md --evidence`.

In memory, changing “it rose halfway” to “its cut wing rose halfway” escaped both terms. Would reviewing neighboring lines catch enough such contradictions to justify extra reading?
