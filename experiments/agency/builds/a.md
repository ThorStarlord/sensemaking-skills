# Offline revision ledger

Run with Python 3; no dependencies. From this folder:

```
python tool.py --ledger my-ledger.json init book_v001.md
python tool.py --ledger my-ledger.json note chapter_05 'Check the bird distinction' --quote 'The following afternoon, Tomas brought the uncut folded bird back to the common room.'
python tool.py --ledger my-ledger.json add-version book_v002.md
python tool.py --ledger my-ledger.json status
python tool.py --ledger my-ledger.json diff chapter_05
python tool.py --ledger my-ledger.json resolve 1
```

The ledger snapshots chapter text, remembers open intentions, and reports whether exact quote anchors survive in the latest version. Quote matches are literal, not semantic; a missing quote calls for human review. Diff defaults to the last two versions; use `--from-version 1 --to-version 2` for explicit versions. Chapter markers must use the supplied auteur format. Manuscripts are read only; keep ledger files separately and back them up.

Exercise: `exercise.json` records both supplied versions and one open note. Status reports chapters 01–04 unchanged and chapter 05 changed, with the note's quote found. The diff shows the added distinction between the earlier notched bird and the uncut bird.
