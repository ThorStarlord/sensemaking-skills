import subprocess
import sys
from pathlib import Path


def run(*answers):
    script = Path(__file__).resolve().parents[1] / "examples/workshop.py"
    return subprocess.run([sys.executable, "-I", str(script)], text=True,
                          input="\n".join(answers) + "\n", capture_output=True,
                          check=True).stdout


def test_reveal_and_dissent():
    output = run("1", "y", "n", "n", "y")
    assert output.index("Same action here") < output.index("observed warning")
    assert output.count("investigate mismatch") == 2
    assert "If changed roadmap" in output.split("Take to an agent")[1]


def test_uncertainty():
    output = run("2", "lost at setup", "prompt", "", "?")
    assert "lost at setup" in output and "Keep uncertainty open" in output


def test_unknown_fact_does_not_become_false():
    output = run("2", "a", "prompt", "b", "", "clear", "?", "n", "", "y", "n")
    assert "distinction is missing" in output.split("Take to an agent")[1]
    assert "Unresolved conditions: clear" in output


def test_new_contrast_changes_explanation():
    output = run("2", "first visit", "ask", "return", "", "new", "y", "n",
                 "lost", "y", "n", "", "y", "n", "y", "?")
    assert "Imagined contrast" in output
    result = output.split("Take to an agent")[1]
    assert "If new" in result and "If lost" not in result


def test_orientation_needs_both_absences():
    output = run("2", "blank handoff", "choose broad orientation",
                 "explicit development goal and concern", "",
                 "no specific concern", "y", "n", "no stated goal", "y", "n", "",
                 "y", "n", "n", "n")
    assert "If no specific concern AND no stated goal" in output
