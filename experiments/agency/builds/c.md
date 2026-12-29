# Reading across drafts

Run in one directory. Keep threads.sqlite between sessions.

```
python3 tool.py book_v001.md add "Can a reader distinguish the two birds?" notch uncut
python3 tool.py book_v001.md decide 1 000837f9cd53 "Does back imply the same cutout?"
python3 tool.py book_v002.md
```

Use the displayed token if IDs differ. Repeat decide after reading. The journal retains previous judgments.

I expected a chapter diff to suffice for new wording but miss earlier evidence. It showed only chapter 5. The journal brought back lines 32, 294, 306 and 312 beside the revised opening and ending. Five matches became six. It rejected the old token and reported unchanged matches after a fresh decision.

Keep a full diff alongside this. In a disposable copy I inserted “Inez recognized the very same cutout” on line 396. A diff caught it. Both search terms missed it. Would adding one neighboring paragraph catch enough consequential changes to justify more interruptions?
