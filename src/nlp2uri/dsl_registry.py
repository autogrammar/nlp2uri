"""Stdlib-only verifier for compiled wellmanifest/registry projections in nlp2uri."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


class RegistryVerificationError(RuntimeError):
    """Fail-closed verification error for compiled registry projections."""


def _ensure_not_symlink(path: Path) -> None:
    if path.is_symlink():
        raise RegistryVerificationError(f"REG-SYMLINK-001: symlink forbidden: {path}")


def verify_projection_sidecar(projection_path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Verify projection bytes, sidecar hashes, schema tags, and non-authority invariant."""
    meta_path = Path(f"{projection_path}.meta.json")
    if not projection_path.is_file() or not meta_path.is_file():
        raise RegistryVerificationError(f"REG-MISSING-001: missing projection or sidecar: {projection_path}")
    _ensure_not_symlink(projection_path)
    _ensure_not_symlink(meta_path)

    raw = projection_path.read_bytes()
    doc = json.loads(raw.decode("utf-8"))
    meta = json.loads(meta_path.read_text(encoding="utf-8"))

    if doc.get("schema") != "wellmanifest.registry/projection/v1":
        raise RegistryVerificationError(f"REG-SCHEMA-001: invalid projection schema: {doc.get('schema')}")
    if meta.get("schema") != "wellmanifest.registry/sidecar/v1":
        raise RegistryVerificationError(f"REG-SCHEMA-002: invalid sidecar schema: {meta.get('schema')}")
    if doc.get("authority") != "catalog_only_no_execution_grant" or doc.get("grants_execution_authority") is not False:
        raise RegistryVerificationError("REG-AUTH-001: projection cannot grant execution authority")

    actual_sha = f"sha256:{hashlib.sha256(raw).hexdigest()}"
    if meta.get("artifactSha256") != actual_sha:
        raise RegistryVerificationError(
            f"REG-DRIFT-001: artifactSha256 mismatch ({meta.get('artifactSha256')} != {actual_sha})"
        )
    if meta.get("specSha256") != doc.get("spec_sha256"):
        raise RegistryVerificationError("REG-DRIFT-002: specSha256 mismatch between projection and sidecar")
    return doc, meta
