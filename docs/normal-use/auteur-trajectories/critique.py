"""Use Auteur's disposable project fixture. Requires src and tests on PYTHONPATH."""
import hashlib
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright
from auteur.beginner.server import BeginnerWorkspaceServer
from auteur.host_agent import HostAgentRequest, build_host_agent_response
from test_beginner_post_draft_server import _review_project


def second_chapter(folder):
    from test_beginner_chapter_n_planning import _chapter_two_plan, _project
    from auteur.beginner.chapter_planning import (
        accept_chapter_plan, complete_chapter_plan, prepare_chapter_plan,
    )
    from auteur.host_agent import load_host_agent_request
    from auteur.project import Project

    root = folder / "project"
    _project(root)
    plan = prepare_chapter_plan(root, 2, command_id="paired-plan")
    response = build_host_agent_response(load_host_agent_request(plan.request_path), _chapter_two_plan())
    proposed = complete_chapter_plan(root, 2, command_id="paired-plan",
                                     response_payload=response.model_dump())
    accept_chapter_plan(root, 2, candidate_id=proposed.candidate_id, command_id="paired-accept")
    project = Project.load(root)
    from auteur.beginner.post_draft import chapter_review_upstream_fingerprint

    draft = project.write_draft(2, 1, "Mara recorded the clue.")
    draft.with_name("draft_v1.meta.json").write_text(json.dumps({
        "candidate_sha256": hashlib.sha256(draft.read_bytes()).hexdigest(),
        "upstream_fingerprint": chapter_review_upstream_fingerprint(project.path, 2),
        "status": "working",
    }), encoding="utf-8")
    return project, draft


def exercise(root, chapter):
    project, draft = second_chapter(root) if chapter == 2 else _review_project(root)
    original = draft.read_bytes()
    server = BeginnerWorkspaceServer(project.path, port=0)
    thread = server.start_in_thread()
    try:
        with sync_playwright() as runtime:
            browser = runtime.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            page = browser.new_page()
            page.set_default_timeout(60000)
            page.goto(f"http://127.0.0.1:{server.port}/beginner.html?chapter={chapter}")
            if not page.locator("#critic-prepare").count():
                print("No Beginner critic preparation control")
                return
            page.locator("#critic-prepare").click()
            answer = page.locator("#critic-response")
            expect(answer).to_be_visible(timeout=60000)
            request = HostAgentRequest(**json.loads(page.locator("#critic-request").input_value()))
            change = "Give Mara a second interpretation of the clue."
            finding = dict(severity="warning", rule="premature_certainty",
                           evidence="Mara recorded the clue", requested_change=change)
            rows = [dict(critic=name, text=json.dumps({
                "findings": [finding] if name == "tension" else []
            })) for name in ("contract", "arc", "tension", "slop", "theme")]
            response = build_host_agent_response(request, json.dumps({"responses": rows}))
            answer.fill(json.dumps(response.model_dump()))
            page.locator("#critic-submit").click()
            for phase in ("submitted", "reopened"):
                expect(page.locator("#post-draft-evidence")).to_contain_text(
                    "Review complete", timeout=60000
                )
                page.locator("#post-draft-evidence details").evaluate_all(
                    "rows => rows.forEach(row => row.open = true)"
                )
                print(phase, "in report", change in draft.with_name("validation_v1.json").read_text(),
                      "in page text", change in page.locator("body").inner_text(),
                      "in DOM", change in page.locator("body").text_content())
                assert draft.read_bytes() == original and not draft.with_name("final.md").exists()
                if chapter == 2 and phase == "reopened":
                    option = page.locator("#revision-feedback button")
                    print("editable choices", option.count())
                    if option.count():
                        option.first.click()
                        print("warning in aim", change in page.locator("#artistic-revision-goal").input_value())
                if phase == "submitted":
                    page.reload()
            browser.close()
    finally:
        server.stop()
        thread.join(timeout=5)


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        exercise(Path(folder), 2 if "--second" in sys.argv else 1)
