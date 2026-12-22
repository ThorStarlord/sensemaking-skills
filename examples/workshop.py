"""Offline decision workshop. Run with python examples/workshop.py from source."""
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sensemaking_skills.design_lab import infer_operation


def ask(prompt, choices=None):
    while True:
        answer = input(prompt + " ").strip()
        if answer and (choices is None or len(answer) == 1 and answer in choices):
            return answer
        print("Choose " + "/".join(choices) if choices else "Enter a description.")


def describe(facts, present):
    return ", ".join(f"{f}={'yes' if f in present else 'no'}" for f in facts)


def workshop():
    print("What would you change? • Local rehearsal • Nothing saved or applied")
    unresolved = []
    demo = ask("1 Sensemaking handoff   2 Your own moment", "12") == "1"
    if demo:
        concern = "A successor could follow obsolete advice or interrupt useful work."
        action = "Warn before reusing the recommendation"
        facts = ["changed roadmap", "replaced input"]
        print(concern, "\nA replaced input means this recommendation relies on superseded evidence.")
        print("Historical handoffs • 313c1c8 → 3d47419 and b4c6262 → itself")
        rows = [("A", facts, "y"), ("B", [], "n")]
    else:
        concern = ask("Where did you hesitate?")
        action = ask("What action are you considering changing?")
        rows = [(concern, [], None)]
        while len(rows) < 10:
            name = input("Another real or imagined moment (Enter to finish): ").strip()
            if not name:
                break
            rows.append((name, [], None))
        facts = []
        while len(rows) > 1 and len(facts) < 10:
            fact = input("A yes/no condition (Enter to finish): ").strip()
            if not fact:
                break
            if fact in facts or len(fact) > 120:
                print("Use a distinct condition up to 120 characters.")
                continue
            answers = [ask(f"{label} • {fact}? y/n/?", "yn?") for label, _, _ in rows]
            if "?" in answers:
                unresolved.append(fact)
                print("Unknown. Leaving this condition out of the comparison.")
                continue
            facts.append(fact)
            for (_, present, _), answer in zip(rows, answers):
                if answer == "y":
                    present.append(fact)

    print("Should we:", action + "?")
    data = {"effect": "act" + "_" * len(facts), "success": [], "failure": []}
    while data["effect"] in facts:
        data["effect"] += "_"
    judgments = []
    brief = [concern, "Proposed action: " + action]
    for label, present, observed in rows:
        case = label + " • " + describe(facts, present)
        print(case)
        answer = ask("Your judgment y/n/?", "yn?")
        judgments.append(answer)
        brief.append(case + " → " + answer)
        if answer != "?":
            data["success" if answer == "y" else "failure"].append(present)

    def report():
        if not data["success"] or not data["failure"]:
            print("Find a moment where your answer could differ. Keep uncertainty open.")
            return {}
        result = infer_operation(data)
        if result["status"] == "indistinguishable_outcomes":
            print("Opposite judgments look identical. What distinction is missing?")
        elif not result["operations"]:
            print("No single conjunction fits. Try separate routes to the same action.")
        else:
            print("Minimal conditions fitting your judgments • hypotheses only")
            for rule in result["operations"]:
                print("  If", " AND ".join(rule["needs"] + ["without " + x for x in rule["excludes"]]))
        return result

    result = report()
    if demo:
        # Fixed observations reproduced by docs/normal-use/design-lab/replay_probe.py.
        trials = [("3d47419 → itself", ["replaced input"], "y"),
                  ("313c1c8 → b4c6262", ["changed roadmap"], "n")]
    else:
        trials = []
    # Each answer can expose another omitted prerequisite. Keep the rehearsal short.
    for step in range(2):
        if demo:
            label, trial, _ = trials[step]
        elif "probe" in result:
            label, trial = "Imagined contrast", result["probe"]["trial"]
        elif result.get("operations"):
            rule = result["operations"][0]
            unused = sorted(set(facts) - set(rule["needs"] + rule["excludes"]))
            seen = [set(row) for row in data["success"]]
            trial = next((sorted(seen[0] ^ {f}) for f in unused
                          if seen[0] ^ {f} not in seen), None)
            if trial is None:
                break
            label = "Challenge the rule"
        else:
            break
        case = label + " • " + describe(facts, trial)
        print(case)
        answer = ask("Same action here? y/n/?", "yn?")
        judgments.append(answer)
        brief.append(case + " → " + answer)
        if answer != "?":
            data["success" if answer == "y" else "failure"].append(trial)
            if not demo:
                result = infer_operation(data)
        elif not demo:
            break
    print("\nTake to an agent • provisional preferences, no authority to change anything")
    print(*brief, sep="\n")
    if unresolved:
        print("Unresolved conditions:", ", ".join(unresolved))
    report()
    if demo:
        for (label, _, observed), answer in zip(rows + trials, judgments):
            print(label, "observed warning:", observed,
                  "• unresolved" if answer == "?" else "• investigate mismatch" if answer != observed else "• agrees")
    print("Replay a fresh case. Show the consequence of acting and of staying quiet before choosing.")


if __name__ == "__main__":
    try:
        workshop()
    except (EOFError, KeyboardInterrupt):
        print("\nStopped without saving.")
