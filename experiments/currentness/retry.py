"""Find newly composable retry identity surfaces in the Python SDK."""

import ast

from discover import git


def members(source):
    for cls in ast.parse(source).body:
        if isinstance(cls, ast.ClassDef):
            for item in cls.body:
                if isinstance(item, ast.AnnAssign) and isinstance(
                    item.target, ast.Name
                ):
                    yield cls.name, item.target.id
                if isinstance(item, ast.FunctionDef):
                    for arg in item.args.args + item.args.kwonlyargs:
                        yield cls.name, item.name, arg.arg


def retry_draft(report, tests):
    folder = report["workflow"].rsplit("/", 1)[0]
    requirements = {
        "api": ("Session", "run", "action_id"),
        "client": ("HarnessClient", "session_prompt", "idempotency_key"),
        "continuity": ("SessionCheckpoint", "action_id"),
    }

    def read(rev, path):
        return git("cat-file", "blob", report[rev] + ":" + path)

    if b"load_checkpoint" not in read("head", tests):
        return
    added = []
    for module, feature in requirements.items():
        path = f"{folder}/{module}.py"
        if feature not in set(members(read("head", path))):
            return
        if feature not in set(members(read("base", path))):
            added.append(".".join(feature))
    if added:
        yield "# Newly available: " + ", ".join(added) + PROBE


PROBE = """
# Offline prompt-only experiment. No claim of server deduplication.
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock
from deepseek_harness import HarnessClient, SessionCheckpoint, save_checkpoint, load_checkpoint


def replay_prompt(client, snapshot, original_blocks):
    if snapshot.receipt_kind != "prompt" or not (snapshot.action_id or "").strip():
        raise ValueError("Need a prompt with a stable action ID")
    return client.session_prompt(snapshot.session_id, original_blocks,
                                 idempotency_key=snapshot.action_id)


def test_retry_identity():
    client = HarnessClient()
    client.request = Mock(return_value=SimpleNamespace(messageId="receipt"))
    blocks = [{"type": "text", "text": "example"}]
    client.session_prompt("demo", blocks)
    assert "_meta" not in client.request.call_args.args[1]
    with TemporaryDirectory() as directory:
        file = Path(directory) / "sample.json"
        for key in ("one", "two"):
            snapshot = SessionCheckpoint("demo", "completed", receipt_kind="prompt",
                                         receipt_id="receipt", action_id=key)
            save_checkpoint(snapshot, file)
            for _ in range(2):
                replay_prompt(client, load_checkpoint(file), blocks)
                route, payload = client.request.call_args.args
                assert route == "session/prompt" and payload["sessionId"] == "demo"
                assert payload["_meta"]["idempotencyKey"] == key
                assert payload["contentBlocks"] == blocks
        for kind, key in (("prompt", None), ("prompt", " "), ("command", "one")):
            snapshot = SessionCheckpoint("demo", "completed", receipt_kind=kind, action_id=key)
            try:
                replay_prompt(client, snapshot, blocks)
            except ValueError:
                continue
            raise AssertionError("unsafe replay accepted")
    assert client.request.call_count == 5


if __name__ == "__main__":
    test_retry_identity()
    print("Stable keys reached the SDK request boundary")
"""
