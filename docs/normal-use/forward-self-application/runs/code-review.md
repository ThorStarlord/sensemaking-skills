# Code review

Read only; nothing was executed. **Sure** means it follows directly from the code or files.

## evidence_recheck.py (line numbers refer to this file)

1. **False `anchor_intact`, deleted line (:255). Sure.** An identical line anywhere in the file counts as the cited one. Trigger: cite `return None` in `f()`, then delete it while `g()` still has one. The default CLI does not list this status.

2. **False `anchor_intact`, changed quote (:258). Sure.** Substring test: quote `limit = 40`, source becomes `limit = 400`.

3. **False `unchanged` after a pack was broken or deleted (:146, :159). Sure.** An unparsable historical pack counts as holding no records. Trigger: write a record; commit conflict markers in the pack; change the source; restore the pack. The baseline becomes the restore commit, hiding the source change.

4. **Pinned revision ignored (:101, :107). Sure.** Pins drop `revision`, and their `git:` reference is skipped. Trigger: pin at commit A, change other text in that file at B, commit the record at C. Reported `unchanged` although bytes differ from A.

5. **One malformed claim aborts everything (:83, :258). Sure.** `"attributes": ["x"]` or a numeric pin `quote` raises `AttributeError`, which the CLI does not catch. Healthy packs are lost too.

6. **One odd cited path aborts everything (:50).** A lone surrogate (`"\ud800"`) fails UTF-8 encoding: **sure**. `file:../x.md` becomes `SHA:../x.md`, which Git should treat as fatal: **likely**.

7. **Silent omissions. Sure.** None of these appears in `unreadable`:
   - packs in subdirectories (:183), which the index builder reads (`knowledge_sources.py:178`);
   - pack names containing a newline (:185);
   - all but the last claim with a duplicate ID (:77).

8. **Mistyped `--path` looks like clearance (:204). Sure.** `./app.py` or `src\app.py` prints "0 current records citing …" without saying the path matched nothing.

9. **Non-files (:222). Sure.** A cited directory is `source_missing` though it exists. A symlink is `unchanged` when its target's content changed.

10. **Nonexistent line `unchanged` (:246). Sure.** `file:app.py:line:9999` in a 10-line file is not range-checked while bytes match.

11. **Merge baseline depends on parent order (:159). Sure.** Only the first matching parent is followed, despite "every parent" (:127). Trigger: two branches independently add the same record beside different source versions.

12. **Git use (:49, :132). Likely.** In a partial clone, `cat-file` can fetch blobs over the network. `log.showSignature` can run the configured GPG program and corrupt the parsed log.

13. **Shallow clones (:262). Sure.** A surviving quote with unknown history is `anchor_intact`, defined as "files changed", which was not established.

## README.md

1. **"No arm met the preregistered bar" (:27) is false. Sure.** The protocol's rule compares any two arms. B beats C for both reviewers: lowest B 26 against highest C 25, and 27 against 24. "Did not visibly help" (:28) understates this result against accumulated records.

2. **"Every output is in `runs/`" (:7) is false. Sure.** The commissioned `PROCESS.md` files are absent, so specialist loading (:33), costs and tool calls cannot be checked there.

3. **"Seven of eight" named Markdown notes with `git log` (:103) is overstated. Sure.** Seven named a store-free document rival; only A1, B1, C1 and D1 include Git history.

4. **"Unprompted" (:80) is overstated. Sure.** The commission starts agents in `using-sensemaking`, whose changed text recommends the command.

5. **"Same answer" (:81) omits a caveat. Sure.** NEW1 calls its check of nine intact records "shallower".

6. **"The other ten looked reworded" (:62) may be wrong. Unsure.** `review-1.md:92` says one lost passage changed because the selector was built; the eleven are not listed.
