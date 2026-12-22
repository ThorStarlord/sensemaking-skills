"""Run against the same pinned Auteur checkout with its test dependencies."""
import runpy
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
import auteur
from auteur.beginner.chapter_planning import prepare_chapter_plan
from auteur.host_agent import build_host_agent_response, load_host_agent_request

fixtures = runpy.run_path(str(Path(auteur.__file__).resolve().parents[2] /
                              "tests/test_beginner_chapter_n_planning.py"))


def exercise(root, resume, changed):
    fixtures["_project"](root)
    command = "resume-chapter-two"
    prepared = prepare_chapter_plan(root, 2, command_id=command)
    request = load_host_agent_request(prepared.request_path)
    payload = build_host_agent_response(request, fixtures["_chapter_two_plan"]()).model_dump()
    if changed:
        path = root / "blueprint.yaml"
        data = yaml.safe_load(path.read_text())
        data["theme"]["central_question"] = "How can trust survive a betrayal?"
        path.write_text(yaml.safe_dump(data, sort_keys=False))
    result = resume(root, command, payload)
    print(resume.__module__, changed, result)
    assert result == ("invalid" if changed else "proposed")
    assert not (root / "chapters/02/outline.yaml").exists()


if __name__ == "__main__":
    import plain_native
    import guided_native
    for candidate in (plain_native, guided_native):
        for changed in (False, True):
            with TemporaryDirectory() as folder:
                exercise(Path(folder) / "project", candidate.resume, changed)
