"""Contract tests for the refactored development-strategy-review Skill."""
import re
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DSR_DIR = REPO_ROOT / "skills" / "development-strategy-review"
SKILL_MD = DSR_DIR / "SKILL.md"
DEEP_GUIDANCE = DSR_DIR / "references" / "deep-review-guidance.md"
STAGE5_REF = REPO_ROOT / "skills" / "using-sensemaking" / "references" / "forward-stage5-roadmap-authoring.md"
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def test_dsr_skill_is_lean_fast_path_core():
    """SKILL.md must stay a lean Fast-Path Core (< 8 KB) with deep guidance extracted."""
    content = SKILL_MD.read_text(encoding="utf-8")
    assert len(content.encode("utf-8")) < 8192
    assert DEEP_GUIDANCE.exists()
    assert "deep-review-guidance.md" in content


def test_dsr_skill_includes_evidence_sweep_dialectical_and_memory_hooks():
    """SKILL.md must include Directions B, D, and E while staying standalone-safe."""
    content = SKILL_MD.read_text(encoding="utf-8")
    assert "Pre-Review Evidence Sweep" in content
    assert "continuity-status" in content
    assert "note skipped probes" in content
    assert "Dialectical & Generative Mode" in content
    assert "Steelman" in content
    assert "Refute your own objection" in content
    assert "Generative unlock" in content
    assert "Memory-Aware Review" in content
    assert "Developmental Frontier Check" in content
    assert "docs/developmental-knowledge.md" in content
    assert "docs/subsystems/README.md" in content
    assert "standalone" in content.lower()


def test_dsr_skill_clean_role_separation():
    """Direction C: DSR is 100% pure review; Forward Stage 5 authoring lives under using-sensemaking."""
    content = SKILL_MD.read_text(encoding="utf-8")
    assert STAGE5_REF.exists()
    assert "forward-stage5-roadmap-authoring.md" in content
    assert "As the Forward Stage 5 owner" not in content


def test_dsr_skill_relative_links_resolve():
    """Every relative markdown link across DSR core, deep guidance, and Stage 5 ref must resolve."""
    for doc in (SKILL_MD, DEEP_GUIDANCE, STAGE5_REF):
        text = doc.read_text(encoding="utf-8")
        for target in LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "#")):
                continue
            rel_path = target.split("#", 1)[0]
            if not rel_path:
                continue
            resolved = (doc.parent / rel_path).resolve()
            assert resolved.exists(), f"Broken link in {doc.name}: {target} -> {resolved}"

