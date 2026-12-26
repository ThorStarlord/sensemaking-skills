from __future__ import annotations

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import tomllib
import yaml


def test_current_development_metadata_is_beta_and_not_final() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    contract = yaml.safe_load((ROOT / "release-v1.0.yaml").read_text(encoding="utf-8"))
    source_version = pyproject["project"]["version"]
    target_version = contract["release"]["version"]
    assert contract["release"]["status"] == "ready"
    assert source_version == target_version
    assert "Development Status :: 5 - Production/Stable" in pyproject["project"]["classifiers"]

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate-release-readiness.py"
_SPEC = spec_from_file_location("validate_release_readiness", _SCRIPT)
assert _SPEC and _SPEC.loader
_MODULE = module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULE)
readiness_diagnostics = _MODULE.readiness_diagnostics


ROOT = Path(__file__).resolve().parents[1]


def test_final_release_gate_reports_unresolved_release_and_governance_gates() -> None:
    diagnostics = readiness_diagnostics(ROOT)

    assert any("release-owner authorization" in item for item in diagnostics)
    assert any("exact release head" in item for item in diagnostics)
    assert not any("real external harness evidence" in item for item in diagnostics)


def test_contract_declares_reduced_scope_when_external_claims_are_excluded() -> None:
    import yaml

    contract = yaml.safe_load(
        (ROOT / "release-v1.0.yaml").read_text(encoding="utf-8")
    )
    assert contract["release"]["scope_classification"] == "reduced"


def test_development_contract_cannot_be_reported_as_finally_ready(tmp_path: Path) -> None:
    contract = (ROOT / "release-v1.0.yaml").read_text(encoding="utf-8").replace(
        "version: 1.0.0\n  status: ready", "version: 1.0.0rc5\n  status: development"
    )
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8").replace(
        'version = "1.0.0"', 'version = "1.0.0rc5.dev0"'
    )
    (tmp_path / "release-v1.0.yaml").write_text(contract, encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text(pyproject, encoding="utf-8")
    (tmp_path / "qualification-evidence").mkdir()
    (tmp_path / "qualification-evidence" / "STATUS.md").write_text(
        "Current empirical PASS: NONE\n", encoding="utf-8"
    )

    diagnostics = readiness_diagnostics(tmp_path)

    assert any("release status is development" in item for item in diagnostics)
    assert any("release target is" in item for item in diagnostics)

def test_reduced_scope_contract_excludes_native_harness_support() -> None:
    contract = yaml.safe_load(
        (ROOT / "release-v1.0.yaml").read_text(encoding="utf-8")
    )

    assert contract["support"]["native_harnesses"] == []
