"""Read-only inspection helpers for verified Campaign bundles."""

from __future__ import annotations

import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from .bundle import CampaignBundleService, _checked_bundle


class CampaignBundleInspectionError(ValueError):
    pass


def inspect_bundle(bundle: str | Path) -> dict[str, object]:
    with _checked_bundle(bundle) as (verification, files, _):
        return {
            "valid": verification.valid,
            "file_count": verification.file_count,
            "format_version": verification.format_version,
            "diagnostics": [
                {"code": item.code, "detail": item.detail, "path": item.path}
                for item in verification.diagnostics
            ],
            "files": files if verification.valid else [],
            "semantic_truth_established": False,
            "explicit_limit": "Bundle inspection establishes transport/integrity facts only; it does not authorize import or Campaign execution.",
        }


@contextmanager
def verified_bundle_workspace(bundle: str | Path) -> Iterator[Path]:
    with tempfile.TemporaryDirectory(prefix="sensemaking-bundle-") as temp_root:
        workspace = Path(temp_root) / "campaign"
        try:
            CampaignBundleService.import_bundle(bundle, workspace)
        except (OSError, ValueError) as exc:
            raise CampaignBundleInspectionError(str(exc)) from exc
        yield workspace
