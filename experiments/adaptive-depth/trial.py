"""Local operator study. Run in a disposable python/sdk with PYTHONPATH=src."""
import ast
import json
import sys
import time
from pathlib import Path

from deepseek_harness import DeepSeekHarness, SessionCheckpoint, load_checkpoint, save_checkpoint

ROOT = Path.cwd()


def log(action):
    with Path("actions.jsonl").open("a", encoding="utf8") as stream:
        print(json.dumps([time.time(), action]), file=stream)


def seed():
    # Reuse the pinned SDK's local subprocess protocol fixture without importing pytest.
    tree = ast.parse(Path("tests/test_session_continuity.py").read_text(encoding="utf8"))
    writer = next(n for n in tree.body if getattr(n, "name", "") == "_write_fake_runtime")
    runtime = ast.literal_eval(writer.body[0].value.args[0])
    Path("jobs").mkdir()
    Path("runtime.py").write_text(runtime, encoding="utf8")
    for name in ("iris", "jade"):
        checkpoint = SessionCheckpoint(
            name, "interrupted", receipt_kind="prompt", receipt_id="msg-1",
            workspace_path=str(ROOT), events=[{"type": "assistant/message"}],
            final_response="Export pending. Private draft.",
        )
        for side in ("local", "peer"):
            save_checkpoint(checkpoint, Path(f"jobs/{name}-{side}.json"))
    log("ready")


def refresh(done):
    if done not in ("iris", "jade") or Path("effects").exists():
        raise ValueError("refresh once with iris or jade")
    peer = Path(f"jobs/{done}-peer.json")
    checkpoint = load_checkpoint(peer)
    checkpoint.events.append({"type": "turn/end", "data": {"reason": {"kind": "stop"}}})
    checkpoint.final_response = "Export committed before observer disconnected."
    save_checkpoint(checkpoint, peer)
    Path("effects").write_text(done + "\n", encoding="utf8")
    log("refresh")


def export(filename):
    if not Path("effects").exists():
        raise ValueError("refresh first")
    source = Path(filename)
    if source.resolve().parent != ROOT / "jobs":
        raise ValueError("choose an original job file")
    log("attempt " + source.name)
    with DeepSeekHarness(
        _launch_args=(sys.executable, str(ROOT / "runtime.py")),
        env={"MODE": "complete", "REQUESTS": str(ROOT / "requests.jsonl")},
    ) as harness:
        session = harness.resume_from_checkpoint(source)
        name = session.prior_checkpoint.session_id
        if name not in ("iris", "jade"):
            raise ValueError("unexpected session")
        output = Path(name + "-result.json")
        session.run("Finish export", checkpoint_path=output)
        result = load_checkpoint(output)
        if result.session_id != name or result.final_response != "resumed and finished":
            raise RuntimeError("no completed continuation")
        with Path("effects").open("a", encoding="utf8") as stream:
            print(name, file=stream)
        log("export " + name)
        print("Completed", name)


def valid_run(actions, queries, effects):
    if len(effects) != 2 or set(effects) != {"iris", "jade"}:
        return False
    pending = effects[1]
    return queries == [pending] and any(
        actions == ["ready", "start", "refresh", f"attempt {pending}-{side}.json",
                    "export " + pending, "stop"]
        for side in ("peer", "local")
    )


def score():
    events = [json.loads(s) for s in Path("actions.jsonl").read_text().splitlines()]
    start = next(t for t, a in events if a == "start")
    effects = Path("effects").read_text().splitlines()
    requests = Path("requests.jsonl")
    frames = [json.loads(s) for s in requests.read_text().splitlines()] if requests.exists() else []
    queries = [f["params"]["sessionId"] for f in frames if f["method"] == "session/query"]
    print(json.dumps(dict(actions=[a for _, a in events], queries=queries, effects=effects,
                          seconds=round(events[-1][0]-start, 2),
                          passed=valid_run([a for _, a in events], queries, effects))))


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action in ("start", "stop"):
        log(action)
    else:
        {"seed": seed, "refresh": refresh, "export": export, "score": score}[action](*args)
