"""Run with Auteur src on PYTHONPATH at 96b8ec46211d5d658fde9af37175cbb7550d2c9c."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from auteur import host_agent as host
from auteur.beginner.chapter_planning import _outline_from_response

sys.modules["host_agent"] = host
import ordinary
import partner


def chapter_status(request_path, response_path, index):
    try:
        request = host.load_host_agent_request(request_path)
        try:
            text = response_path.read_text(encoding="utf8")
        except FileNotFoundError:
            return "missing"
        packet = host.validate_host_agent_response(request, json.loads(text))
        _, conflict = _outline_from_response(packet.text, index)
        return "conflict" if conflict else "parsed"
    except (ValueError, TypeError, AttributeError, OSError, yaml.YAMLError, RecursionError):
        return "invalid"


def trial(root):
    q, r = root / "request", root / "response"

    def ask(user):
        request = host.build_host_agent_request(candidate_id="test", role="cartographer",
                                                system="Plan", user=user, settings={})
        host.write_host_agent_request(q, request)
        return request

    def check(name, exchange, chapter):
        before = {p: p.read_bytes() for p in root.iterdir()}
        values = []
        for call in (ordinary.resume, partner.resume, lambda a, b: chapter_status(a, b, 2)):
            values.append(call(q, r))
            assert before == {p: p.read_bytes() for p in root.iterdir()}
        print(name, values)
        assert before == {p: p.read_bytes() for p in root.iterdir()}
        assert values == [exchange, exchange, chapter]

    request = ask("Plan Chapter 2")
    check("missing", "missing", "missing")
    for index in (2, 3):
        outline = dict(scope="chapter", chapter_index=index, chapter_summary="A return.",
                       scenes=[dict(scene_id="s1", pov_character="Mara", summary="Mara returns.",
                                    key_events=["Arrival"], emotional_tone="resolve")])
        packet = host.build_host_agent_response(request, json.dumps(outline))
        if index == 2:
            valid = packet
        host.write_host_agent_response(r, packet)
        check(f"chapter {index}", "ready", "parsed" if index == 2 else "invalid")
    host.write_host_agent_response(r, host.build_host_agent_response(request, "unstructured"))
    check("bad content", "ready", "invalid")
    host.write_host_agent_response(r, valid)
    ask("Replan Chapter 2")
    check("changed request", "invalid", "invalid")
    r.write_text("{", encoding="utf8")
    check("broken packet", "invalid", "invalid")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        trial(Path(folder))
