"""Contract tests for the refactored development-strategy-review Skill."""
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DSR_DIR = REPO_ROOT / "skills" / "development-strategy-review"
SKILL_MD = DSR_DIR / "SKILL.md"
DEEP_GUIDANCE = DSR_DIR / "references" / "deep-review-guidance.md"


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
    assert "Dialectical & Generative Mode" in content
    assert "Steelman" in content
    assert "Refute your own objection" in content
    assert "Generative unlock" in content
    assert "Memory-Aware Review" in content
    assert "docs/developmental-knowledge.md" in content
    assert "docs/subsystems/README.md" in content
    assert "standalone" in content.lower()
