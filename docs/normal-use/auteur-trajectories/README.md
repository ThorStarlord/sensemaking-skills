# Auteur • independent development trajectories

The [living brief](../../development-brief.md) gives the governing question and decision rule. The owner commissioned the comparison after the single-feature experiment. All narrower choices and assessments here are agent judgments.

## Conditions

The shared mission was to continue Auteur's long-horizon development toward its governing purpose, discover what was worth developing, choose a strategy, implement an ambitious useful advance, exercise it and leave it usable by a fresh successor. No feature, workflow, preferred Chapter or evaluation example was supplied. The second workers inherited their respective checkouts and were free to redirect. Both received a working Chromium path in cycle two. No human or provider sessions ran.

[Base](https://github.com/ThorStarlord/auteur/commit/9c099303a344012a0803d997fd0d595d19c8ade5) includes the same mission and code in both arms. Amber used ordinary practice and excluded Sensemaking tooling and records. Cobalt used the [frozen controller and sources](https://github.com/ThorStarlord/sensemaking-skills/commit/51c75aa6c28658a764dcdde341ffcbdaab17a248) with skills tree ea712db3. Both were allowed repository documentation. Local agents shared a filesystem with working-directory instructions, separate clones and fresh contexts. The prompt difference included method access and record access, so the trial cannot separate their effects.

## First development cycle

[Amber 1](https://github.com/ThorStarlord/auteur/commit/6742bf2725bd3a812375e38f09db1b619281322a) found that a chapter could recall an early event by subject but omit its reversal. Resolving the latest accepted update to each selected field across the eligible ledger kept the selection narrow. On the independent observatory case below, base returned granted twice. Amber returned revoked, then restored, citing the correct event each time. The same-chapter appeal never became a prior fact. The Bible stayed unchanged. This is exact-field continuity in ledger order. It cannot infer equivalent names or contradictions in free prose. The worker reported 18 calls and 26 focused passes.

[Cobalt 1](https://github.com/ThorStarlord/auteur/commit/8392ebaad3880567b8920c8df87b893c0d294cd3) found that the server already supported a coding agent's critique while Beginner told the writer it was unavailable. It connected that existing review mechanism to a writer's decision before Keep. The original test read the request before preparation completed. I started the successor as the first worker finished a wait-only test edit. The successor inherited that one uncommitted line and was told about the overlap, without solution guidance. The first worker reported 17 calls. Its committed failure receipt describes the earlier attempt. My separate run with a real rendered page and simulated critic output showed a specific warning in the saved review and expanded page after submission and reload. The draft stayed unchanged and unaccepted. Base lacked the preparation control.

## Independent exercises

Run from this directory with a trusted Auteur checkout, Python dependencies and, for critique, Playwright with Chromium. Set CHROMIUM_PATH if needed. Use disposable checkouts of each linked revision. Source and fixture paths come from that checkout.

```sh
export PYTHONPATH="$AUTEUR/src:$AUTEUR/tests"
python return.py
python critique.py
```

[Return](return.py) constructs twelve Chapter directories and changes an earlier verdict between two planning requests. Inspect the value and its source. [Critique](critique.py) opens a temporary served project and inserts a warning asking Mara to consider a second interpretation of a clue. It expands review details and checks preservation. Neither script evaluates the quality of an actual novel. Neither was shown to the development agents.

## From one cycle to the next

[Amber 2](https://github.com/ThorStarlord/auteur/commit/3db8b9e78b1cf33b7ff6ba4b059c599d0276d9fa) turned the earlier evidence repair into a writer's decision. The old view could discard changes on refresh or obscure a replacement behind the stale plan. The successor unified the display and exposed per-field history, the prior plan and proposed scenes before explicit acceptance. Its narrow-viewport browser case used a surrendered key and a synthetic replacement. The agent reported 18 calls and 74 focused passes.

[Cobalt 2](https://github.com/ThorStarlord/auteur/commit/28ce109ccfb5cb74d3282907b8195eb67db5374a) identified that feedback on a later Chapter needed to reach the correct revision mechanism. The writer chooses which warning to add to an editable goal, can preserve an artistic constraint and can reread the prior text with the aim. This extends the first worker's pre-acceptance review. Its revision test supplied the warnings directly. To check the missing integration, run `python critique.py --second` on the final Cobalt tree with the same environment. This builds a Chapter 2 plan, stages a disposable draft with review fingerprints, submits the five synthetic critic responses via the served interface, reloads, opens the feedback and chooses the suggestion. The independent run found one choice, carried the requested change into the editable aim and preserved the working source. Preparing a bare draft without review metadata did not enable the review action. The fixture supplies that metadata. This does not establish that every native draft route produces it.

For Amber, replay `tests/test_beginner_chapter_recovery_browser.py` from its final checkout with `PYTHONPATH=src:.` and Playwright. To test interruption, reload after the replacement acceptance button first appears, click the next-plan control again and wait for that acceptance button before continuing the existing comparisons. Use disposable data and allow for browser startup.

The interrupted Amber replay passed in served Chromium at 390 pixels. Both versions were still present before acceptance, the changed field was visible, and drafting became available after acceptance. The Cobalt test with the explicit wait superseded the earlier empty-request read. Its later stale-draft scenario passed after increasing the wait under load. These test corrections concern timing. They are distinct from writer benefit.

An independent reviewer examined both second-cycle source candidates before seeing the cross-cycle results. The reviewer judged the trajectories incomparable on creative value and questioned the missing connection between synthetic inputs. The two receiving probes above narrow that gap. They do not show how either result affects a finished passage. No submitted agent answer constitutes owner acceptance.

## Evidence boundaries and cost

Amber changed seven files (+359 / -133), Cobalt ten (+467 / -9) including tests and receipts. Reported shell calls across both cycles were 36 and 35 respectively, excluding polling. The handoff overlap, dependency availability, unequal time spent on tests and stochastic agent choices prevent a cost efficiency claim. No exact token accounting. Cobalt's second worker reported 18 calls. Its broader selection passed 31 tests and failed two. The timed-out revision scenario passed on focused retry. The seed-blueprint HTTP 422 was already present in the [prior baseline comparison](../auteur-pair/README.md) and remains open.

Both branches preserve the experimental file trees. The published commits group local commits per cycle. Local receipt references identify the trial checkout. Cobalt's bb42985 and 58a1754 map to published cycle one, 617041a and d053632 to cycle two. Amber's 950c3e5 and 607e035 map to its two published cycles. Fetched final trees matched 672dd36a and 890b8474 respectively for Amber and Cobalt. No Auteur merge, release or writer session.

The practical conclusion is to judge continuity and revision on the same creative consequence before choosing a product direction. The [updated brief](../../development-brief.md) records the decision and the next discriminating experience.

### Shared regression check

Run from each checkout with `PYTHONPATH=src:.` and `python -m pytest -q -o addopts=''` against tests/test_beginner_author_context.py, tests/test_beginner_contextual_continuation.py and tests/test_beginner_post_draft_server.py::test_server_exposes_review_and_contextual_plan. The baseline and Cobalt passed 26 each. Amber passed the same selection plus its new reversal test (27). This measures preservation on shared surfaces. It does not rank different creative outcomes.
