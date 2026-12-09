"""Portable, self-verifying Campaign workspace bundles.

Bundles preserve exact durable bytes and a SHA-256 manifest. They do not assert
that Campaign conclusions are semantically true or that an imported workspace
is appropriate for a new target repository.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import stat
import zipfile
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Iterator

# Byte-exact MIT resource from astrofinancial-sensemaking at
# ac64b1e0669e732388c2e9be099eaca896e9ab16; keep Campaign semantics here.
from ._portable_archive import write_verified_zip

BUNDLE_FORMAT = "sensemaking_campaign_bundle"
BUNDLE_VERSION = 1
MANIFEST_NAME = "bundle-manifest.json"


@dataclass(frozen=True)
class CampaignBundleDiagnostic:
    code: str
    detail: str
    path: str = ""


@dataclass(frozen=True)
class CampaignBundleVerification:
    valid: bool
    diagnostics: tuple[CampaignBundleDiagnostic, ...]
    file_count: int
    format_version: int | None
    semantic_truth_established: bool = False


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _safe_member(name: str) -> bool:
    # Check literal components, not PurePosixPath's normalized projection.
    return bool(name) and not (
        "\\" in name or ":" in name
        or any(part in {"", ".", ".."} for part in name.split("/"))
        or any(ord(ch) < 32 or ord(ch) == 127 for ch in name)
    )


def _conflicting_members(names: list[str]) -> list[str]:
    """Reject case-folded file aliases and file/directory conflicts."""
    seen: set[str] = set()
    directories: set[str] = set()
    conflicts = []
    for name in dict.fromkeys(names):
        if not _safe_member(name):
            continue
        parts = name.split("/")
        key = name.casefold()
        parents = {"/".join(parts[:i]).casefold() for i in range(1, len(parts))}
        if key in seen or key in directories or seen.intersection(parents):
            conflicts.append(name)
        seen.add(key)
        directories.update(parents)
    return conflicts


def _is_zip_symlink(info: zipfile.ZipInfo) -> bool:
    mode = (info.external_attr >> 16) & 0xFFFF
    return stat.S_ISLNK(mode)


def _verify_archive(archive: zipfile.ZipFile) -> tuple[CampaignBundleVerification, list[dict[str, Any]]]:
    """Validate an opened archive and retain only its checked manifest rows."""
    diagnostics: list[CampaignBundleDiagnostic] = []
    infos = archive.infolist()
    names = [info.filename for info in infos]
    if len(names) != len(set(names)):
        diagnostics.append(CampaignBundleDiagnostic("BUNDLE_DUPLICATE_MEMBER", "bundle contains duplicate member names"))
    for name in _conflicting_members(names):
        diagnostics.append(CampaignBundleDiagnostic("BUNDLE_MEMBER_CONFLICT", "case-folded member alias or file/directory conflict", name))
    for info in infos:
        if not _safe_member(info.orig_filename) or info.orig_filename != info.filename:
            diagnostics.append(CampaignBundleDiagnostic("BUNDLE_UNSAFE_MEMBER", "unsafe archive member path", info.filename))
        if _is_zip_symlink(info):
            diagnostics.append(CampaignBundleDiagnostic("BUNDLE_SYMLINK_MEMBER", "symlink members are prohibited", info.filename))
    if MANIFEST_NAME not in names:
        diagnostics.append(CampaignBundleDiagnostic("BUNDLE_MANIFEST_MISSING", f"missing {MANIFEST_NAME}"))
        return CampaignBundleVerification(False, tuple(diagnostics), 0, None), []
    try:
        manifest = json.loads(archive.read(MANIFEST_NAME).decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError, KeyError) as exc:
        diagnostics.append(CampaignBundleDiagnostic("BUNDLE_MANIFEST_INVALID", str(exc), MANIFEST_NAME))
        return CampaignBundleVerification(False, tuple(diagnostics), 0, None), []

    if not isinstance(manifest, dict):
        diagnostics.append(CampaignBundleDiagnostic("BUNDLE_MANIFEST_INVALID", "manifest must be a mapping", MANIFEST_NAME))
        return CampaignBundleVerification(False, tuple(diagnostics), 0, None), []
    if manifest.get("format") != BUNDLE_FORMAT:
        diagnostics.append(CampaignBundleDiagnostic("BUNDLE_FORMAT_INVALID", f"format must be {BUNDLE_FORMAT!r}", MANIFEST_NAME))
    version = manifest.get("format_version")
    if version != BUNDLE_VERSION:
        diagnostics.append(CampaignBundleDiagnostic("BUNDLE_VERSION_INVALID", f"format_version must be {BUNDLE_VERSION}", MANIFEST_NAME))
    entries = manifest.get("files")
    if not isinstance(entries, list):
        diagnostics.append(CampaignBundleDiagnostic("BUNDLE_FILES_INVALID", "manifest files must be a list", MANIFEST_NAME))
        return CampaignBundleVerification(False, tuple(diagnostics), 0, version if isinstance(version, int) else None), []

    declared: set[str] = set()
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            diagnostics.append(CampaignBundleDiagnostic("BUNDLE_FILE_ENTRY_INVALID", f"file entry {index} must be a mapping", MANIFEST_NAME))
            continue
        name = entry.get("path")
        expected_sha = entry.get("sha256")
        expected_size = entry.get("size")
        if not isinstance(name, str) or not _safe_member(name) or name == MANIFEST_NAME:
            diagnostics.append(CampaignBundleDiagnostic("BUNDLE_FILE_PATH_INVALID", f"invalid file entry path at index {index}", str(name)))
            continue
        if name in declared:
            diagnostics.append(CampaignBundleDiagnostic("BUNDLE_FILE_DECLARATION_DUPLICATE", "manifest declares a file more than once", name))
            continue
        declared.add(name)
        if name not in names:
            diagnostics.append(CampaignBundleDiagnostic("BUNDLE_FILE_MISSING", "declared file is missing from archive", name))
            continue
        data = archive.read(name)
        if expected_sha != _sha256(data):
            diagnostics.append(CampaignBundleDiagnostic("BUNDLE_DIGEST_MISMATCH", "file SHA-256 mismatch", name))
        if expected_size != len(data):
            diagnostics.append(CampaignBundleDiagnostic("BUNDLE_SIZE_MISMATCH", "file size mismatch", name))

    undeclared = sorted(set(names) - declared - {MANIFEST_NAME})
    for name in undeclared:
        diagnostics.append(CampaignBundleDiagnostic("BUNDLE_UNDECLARED_FILE", "archive member is not declared by manifest", name))
    return CampaignBundleVerification(
        valid=not diagnostics,
        diagnostics=tuple(diagnostics),
        file_count=len(declared),
        format_version=version if isinstance(version, int) else None,
    ), entries if not diagnostics else []


@contextmanager
def _checked_bundle(
    bundle_path: str | Path,
) -> Iterator[tuple[CampaignBundleVerification, list[dict[str, Any]], zipfile.ZipFile | None]]:
    """Keep the validated archive open for its receiving operation."""
    path = Path(bundle_path)
    with ExitStack() as stack:
        archive = None
        entries: list[dict[str, Any]] = []
        try:
            if not path.is_file():
                verification = CampaignBundleVerification(
                    False, (CampaignBundleDiagnostic("BUNDLE_NOT_FOUND", f"bundle not found: {path}"),),
                    0, None,
                )
            else:
                archive = stack.enter_context(zipfile.ZipFile(path, "r"))
                verification, entries = _verify_archive(archive)
        except (OSError, zipfile.BadZipFile) as exc:
            verification = CampaignBundleVerification(
                False, (CampaignBundleDiagnostic("BUNDLE_READ_FAILED", str(exc), str(path)),),
                0, None,
            )
        yield verification, entries, archive


class CampaignBundleService:
    def __init__(self, workspace: str | Path) -> None:
        self.workspace = Path(workspace).resolve()

    def export(self, destination: str | Path) -> Path:
        if not self.workspace.is_dir():
            raise ValueError(f"campaign workspace does not exist: {self.workspace}")

        output = Path(destination).resolve()
        if output == self.workspace or self.workspace in output.parents:
            raise ValueError("campaign bundle destination must be outside the workspace")

        files: list[tuple[str, bytes]] = []
        for path in sorted(self.workspace.rglob("*"), key=lambda value: value.as_posix()):
            if path.is_symlink():
                raise ValueError(f"campaign bundle refuses symlink: {path}")
            if not path.is_file():
                continue
            relative = path.relative_to(self.workspace).as_posix()
            if relative == MANIFEST_NAME:
                raise ValueError(f"campaign workspace may not contain reserved {MANIFEST_NAME}")
            files.append((relative, path.read_bytes()))

        manifest: dict[str, Any] = {
            "format": BUNDLE_FORMAT,
            "format_version": BUNDLE_VERSION,
            "files": [
                {"path": name, "sha256": _sha256(data), "size": len(data)}
                for name, data in files
            ],
            "semantic_truth_established": False,
        }
        manifest_bytes = (
            json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
        ).encode("utf-8")

        # The manifest binds the selected workspace bytes. Publish the complete
        # archive only after its staged members have been checked byte-for-byte.
        write_verified_zip(output, [(MANIFEST_NAME, manifest_bytes), *files],
                           compression=zipfile.ZIP_DEFLATED)
        return output

    @staticmethod
    def verify(bundle_path: str | Path) -> CampaignBundleVerification:
        with _checked_bundle(bundle_path) as (verification, _, _):
            return verification

    @staticmethod
    def import_bundle(bundle_path: str | Path, destination: str | Path) -> Path:
        target = Path(destination).resolve()
        created = False
        try:
            with _checked_bundle(bundle_path) as (verification, entries, archive):
                if not verification.valid:
                    raise ValueError(
                        "campaign bundle verification failed: "
                        + ", ".join(item.code for item in verification.diagnostics)
                    )
                assert archive is not None
                if target.exists():
                    raise ValueError(f"bundle import destination already exists: {target}")
                target.mkdir(parents=True, exist_ok=False)
                created = True
                for entry in entries:
                    name = entry["path"]
                    # Bind the actual materialized bytes, even if the opened
                    # file changes in place after the initial verification.
                    try:
                        data = archive.read(name)
                    except (OSError, zipfile.BadZipFile) as exc:
                        raise ValueError(f"campaign bundle verification failed: BUNDLE_READ_FAILED ({name}): {exc}") from exc
                    if _sha256(data) != entry["sha256"]:
                        raise ValueError(f"campaign bundle verification failed: BUNDLE_DIGEST_MISMATCH ({name})")
                    if len(data) != entry["size"]:
                        raise ValueError(f"campaign bundle verification failed: BUNDLE_SIZE_MISMATCH ({name})")
                    output = target.joinpath(*PurePosixPath(name).parts)
                    output.parent.mkdir(parents=True, exist_ok=True)
                    output.write_bytes(data)
        except Exception:
            if created:
                shutil.rmtree(target, ignore_errors=True)
            raise
        return target
