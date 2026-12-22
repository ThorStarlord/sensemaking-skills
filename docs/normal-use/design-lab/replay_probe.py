"""Use real decision replays to challenge rival explanations of a warning."""
import subprocess
import sys
from pathlib import Path

from sensemaking_skills.design_lab import infer_operation
from sensemaking_skills.semantic_architecture.decision_replay import replay


def observe(index_dir, before, after):
    def ref(name):
        return subprocess.check_output(["git", "rev-parse", name], text=True).strip()

    data = replay(Path.cwd(), "ThorStarlord/sensemaking-skills",
                  index_dir / (before + ".db"), ref(before),
                  index_dir / (after + ".db"), ref(after), handoff_only=True)["handoff"]
    move, = data["moves"]
    facts = []
    if data["status"] == "roadmap_changed":
        facts.append("changed roadmap")
    if move["related_warnings"].get("rests_on_replaced"):
        facts.append("replaced input")
    return sorted(facts), move["status"] == "reassess_before_reuse"


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    a, b, c = "313c1c8", "3d47419", "b4c6262"
    positive, fired = observe(folder, a, b)
    negative, quiet = observe(folder, c, c)
    assert fired and not quiet
    examples = dict(effect="flag", success=[positive], failure=[negative])
    first = infer_operation(examples)
    print("Rivals", first["operations"], "probe", first["probe"])
    trial, fired = observe(folder, b, b)
    assert first["probe"]["trial"] == trial
    examples["success" if fired else "failure"].append(trial)
    print("Survivors", infer_operation(examples)["operations"])
    contrary, fired = observe(folder, a, c)
    assert contrary == ["changed roadmap"] and not fired
