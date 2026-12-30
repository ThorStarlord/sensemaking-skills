"""Draft a paired rematch experiment for a changed playtest SDK."""

import re
from discover import git


def rematch(base, workflow, tests):
    old, head = [
        git("rev-parse", "--verify", "--end-of-options", rev + "^{commit}")
        .decode()
        .strip()
        for rev in (base, "HEAD")
    ]

    def read(rev, path):
        return git("cat-file", "blob", rev + ":" + path).decode()

    before, after = [read(rev, workflow) for rev in (old, head)]
    # Narrow lead, not a proof of runtime behavior.
    guard = r"if\s*\((\w+)\)\s*return;\s*\1\s*=\s*true;"

    def guarded(source):
        return re.search(
            guard, source.partition("export function offerPlaytestSnapshot(")[2]
        )

    if guarded(before) or not guarded(after):
        return
    if "__OHMYGAME_PLAYTEST__" not in read(head, tests):
        return
    yield f"// Inspect {old} vs {head}, {workflow} and {tests}\n" + TRIAL


TRIAL = """
// In a disposable SDK source folder save as rematch.mjs beside playtest.ts
import {offerPlaytestSnapshot as offer, PLAYTEST_PARAMETER as key} from './playtest.ts'
import assert from 'node:assert/strict'

function rematch(lateCleanup, enabled=true) {
  const page = {location:{search: enabled ? '?' + key + '=1' : ''}}
  // Keep the game controls mounted across rounds.
  let round = 1, points = 0
  const hit = () => ++points
  const bridge = page.__OHMYGAME_PLAYTEST__ = {hit}
  const score = () => ({round, points})
  const leave = offer(score, page)
  hit()
  if (enabled) assert.deepEqual(bridge.snapshot(), {round:1, points:1})
  leave()
  assert.equal(bridge.snapshot, undefined)
  round++
  points = 0
  const finish = offer(score, page)
  if (lateCleanup) leave()
  bridge.hit()
  bridge.hit()
  const seen = page.__OHMYGAME_PLAYTEST__.snapshot?.()
  finish()
  assert.equal(bridge.snapshot, undefined)
  return seen
}
assert.equal(rematch(true, false), undefined)
const normal = rematch(false), delayed = rematch(true)
console.log({normal, delayed})
assert.deepEqual(normal, {round:2, points:2})
assert.deepEqual(delayed, normal)
"""
