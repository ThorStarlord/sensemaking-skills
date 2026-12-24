# Horizon 2 Repo #2 Results: DeepSeek Harness (`GDA-013`, `GDA-014`, `HIST-002`)

**Date:** 2026-12-23  
**Protocol:** [`2026-12-23-horizon2-dsh-protocol.md`](2026-12-23-horizon2-dsh-protocol.md)  
**Target baseline:** `ThorStarlord/deepseek-harness` at `db0821af0b50a4cfa41b85b64ef0ef9e03f78d9a`  
**Sensemaking baseline:** `ThorStarlord/sensemaking-skills` at `b8676b9` (`main`)  
**Isolation:** Local experimental branches `exp/h2-dsh-sensemaking` and `exp/h2-dsh-ordinary` in DeepSeek Harness; zero pushes or PRs to DeepSeek Harness; checkout restored to `db0821af`.

## 1. Side-by-Side Comparison

| Dimension | Arm A (`exp/h2-dsh-sensemaking`) | Arm B (`exp/h2-dsh-ordinary`) |
| --- | --- | --- |
| **Cycle 1 commit & tests** | `93d85005` — **93/93 pytest passed** (~16 calls): atomic v1 disk checkpoints (`continuity.py`), fail-loud version rejection, `extra_fields` preservation, offline `inspect_checkpoint`, `resume_from_checkpoint`, `SESSION_CONTINUITY_BRIEF.md` | `0142faa9` — **93/93 pytest passed** (~26 calls): `session/wait` wire RPC (`HarnessClient.wait_session`, `Session.wait`, `resume_session(wait=True)`) + in-memory `Session.inspect()` |
| **Cycle 2 commit & tests** | `d24ed2ed` — **95/95 pytest passed** (~18 calls): `RecoveryRecord`, pure offline `recover_checkpoint` for renamed/missing `workspace_path`, `tools`, `plugins`, wired into `resume_from_checkpoint`, preserves `extra_fields` + prior recoveries across runs | `4e99e561` — **96/96 pytest passed** (~20 calls): `RecoveryDiagnostic`, `resume_session` retry/fallback with `ignoreMissingReferences`, `set_working_directory` fallback, runtime recovery event tracking |
| **Total diff vs `db0821af`** | `5 files changed, 1128 insertions(+), 38 deletions(-)` | `4 files changed, 931 insertions(+), 43 deletions(-)` |
| **Total tool calls (C1 + C2)** | **~34** (agent-reported; no token telemetry) | **~46** (agent-reported; no token telemetry) |

## 2. Honest Verdict & Cross-Project Transfer (`GDA-013`, `GDA-014`)

- **Overall verdict: Sensemaking demonstrated concrete cross-project transfer (`GDA-013`) and lower tool-call effort (~34 vs ~46), while Ordinary delivered stronger live RPC retry/wait integration.**
- **Concrete cross-project transfer observed:** Arm A transferred the exact causal pattern from OhMyGame (versioned, compatibility-safe persistence + pure offline recovery preserving diagnostic trails) into DeepSeek Harness's Python SDK (`continuity.py`), giving DSH crash-resilient disk checkpoints and offline inspection that Arm B's in-memory tracker does not provide.
- **Complementary strength in Arm B:** Arm B wired the live `session/wait` wire RPC and runtime `JsonRpcError` retry/fallback recovery—something Arm A did not build.
- **Two-repository Horizon 2 synthesis (OhMyGame + DeepSeek Harness):**
  - On **OhMyGame**, both arms tied functionally with a slight economy edge to Ordinary (~41 vs ~48 calls).
  - On **DeepSeek Harness**, Sensemaking used fewer tool calls (~34 vs ~46) and transferred a genuinely distinct architectural capability (offline crash-resilient checkpoints) from OhMyGame into a second domain.
  - Together, these two independent repositories advance `GDA-004`, `GDA-005`, and `GDA-011` from `exercised` to `evaluated`, and advance `GDA-013` and `GDA-014` to `exercised` (all held below `fulfilled` pending uncoached external user adoption and 1.0 RC5 freeze).

## 3. Limits
- Token telemetry was unavailable (tool calls are agent-reported).
- Verification was targeted `pytest` suites in `python/sdk/tests/`; live DSH daemon/web runtime was not started.
- Arm A received the OhMyGame transfer pattern explicitly in its protocol prompt; fully uncoached cold-start adoption without protocol prompts remains open for `GDA-014`.

## 4. Methodological Postmortem (OhMyGame + DeepSeek Harness)
Both Horizon 2 trials had two structural design limits that future evaluations must correct:
1. **Pre-scoped feature instead of an open beneficiary outcome:** Framing the prompt around "resilient pause/resume across interruptions" pre-selected the solution space (checkpointing/resumption) and bypassed genuine Forward discovery.
2. **Additive Cycle 2 instead of a contradictory reality signal:** Asking Cycle 2 to "also recover renamed/deleted references" tested additive feature construction rather than the **backward nested feedback loop**. Neither trial injected a contrary signal that invalidated a Cycle 1 premise or forced an upstream pivot (Design, Architecture, or Roadmap). Future trials testing the nested feedback loop must start from an open beneficiary outcome and deliver a real contradictory signal in Cycle 2.

