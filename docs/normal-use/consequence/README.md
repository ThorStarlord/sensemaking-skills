# What did the earlier choice make possible?

Read [Eight o'clock](story.md) first. The porter has one defensible fact. Someone has made a larger claim on his behalf. A later scene now depends on exactly how much of the night he can vouch for.

## Try it with your own work

Give a reader two or more earlier choices and their later consequences without telling them how you paired them. Ask what changed, what it cost and what the evidence still leaves open. This works for stories, product decisions or incident explanations. Use [work.json](work.json) as a shape example. Each path includes an earlier passage, a later passage and the private intent. Use distinct texts. Keep the same question across paths.

From the repository root with the package installed, run

```sh
D=docs/normal-use/consequence
sensemaking-skills semantic consequence --work "$D/work.json" > packet.json
```

Share only the packet with a fresh reader. Have them fill in the return object and save that object alone as answer.json. They may reuse letters or enter ? for ambiguity. Keep the full works private until the reading is back. The session identifies a version and ordering. It does not authenticate a reviewer, remove hints in the text or prevent a reader with access to the source from discovering intended matches.

```sh
sensemaking-skills semantic consequence --work "$D/work.json" --review answer.json
```

Read the reasons even when every pairing matches. Reproduce the two recorded readings using work.json with reading.json and revision.json with second.json. Applying reading.json to revision.json must fail. Neither comparison changes any file or authorizes adoption.

## What changed through use

1. I constructed two routes to preserving uncertainty about a theft. Mara could admit a lapse while protecting the lodgers or demonstrate why an apparently intact seal proves too little.
2. A fresh agent [matched both](reading.json) but observed that either beginning could explain Mara disputing an assertion of impossible entry. It proposed a relocked door. A simple match score would have hidden the problem.
3. I [changed the evidence](revision.json). The porter locked the door at eight. Mara now defends his work while owning her lapse. In the competing version she physically demonstrates the seal's weakness.
4. A second agent [identified both](second.json), questioned an unstated obligation to the board and wrote a [continuation](continuation.md) without the intended answers. The newspaper silently extends a point observation into a claim about the whole night.
5. I chose the porter route for this rehearsal because it turns a limit of knowledge into a new conflict. The finished version gives Mara two explicit promises and keeps the successor's scene. The seal route remains useful if the central experience should be public demonstration instead of divided loyalty.

The final edit has not received a third reading. These are agent readings of short original texts, outside Auteur, with one reader per version. No human preference, comparative improvement, author acceptance or transfer into a subsequent native Chapter request is established.
